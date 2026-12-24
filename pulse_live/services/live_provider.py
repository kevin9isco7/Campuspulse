from dataclasses import dataclass, field
import base64
import hashlib
import hmac
import json
import re
import time
from urllib import error, request
from urllib.parse import urlparse

from django.conf import settings


class LiveProviderError(Exception):
    """Raised when a configured media provider cannot complete an action."""


@dataclass(frozen=True)
class LiveParticipantAccess:
    room_identifier: str
    participant_name: str
    role: str
    token: str = ""
    server_url: str = ""
    provider: str = "none"
    ice_servers: list = field(default_factory=list)


class BaseLiveProvider:
    """Interface for WebRTC room providers.

    Django owns scheduling, permissions, attendance, notes, chat records, and
    ministry workflow. Implementations of this class own media-room transport
    details such as WebRTC access tokens, room creation, and moderation calls.
    """

    provider_name = "base"

    def create_room(self, meeting):
        raise NotImplementedError

    def generate_access_token(self, meeting, participant_name, role="participant"):
        raise NotImplementedError

    def close_room(self, meeting):
        raise NotImplementedError

    def remove_participant(self, meeting, participant_identity):
        raise NotImplementedError

    def mute_participant(self, meeting, participant_identity):
        raise NotImplementedError


class NullLiveProvider(BaseLiveProvider):
    """Safe provider used until a real WebRTC service is configured."""

    provider_name = "none"

    def create_room(self, meeting):
        return {
            "provider": self.provider_name,
            "room_identifier": meeting.room_identifier,
            "created": False,
            "message": "No Pulse Live media provider is configured yet.",
        }

    def generate_access_token(self, meeting, participant_name, role="participant"):
        return LiveParticipantAccess(
            room_identifier=meeting.room_identifier,
            participant_name=participant_name,
            role=role,
            provider=self.provider_name,
        )

    def close_room(self, meeting):
        return {"provider": self.provider_name, "closed": False}

    def remove_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "removed": False}

    def mute_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "muted": False}


class DirectLiveProvider(BaseLiveProvider):
    """Browser-to-browser WebRTC fallback using Django only for signaling."""

    provider_name = "direct"

    @staticmethod
    def _ice_servers():
        """Return browser ICE servers for direct WebRTC rooms.

        STUN helps browsers discover routes. TURN is required for reliable
        audio/video when users are behind strict mobile, campus, or carrier NATs.
        """
        ice_servers = [{"urls": "stun:stun.l.google.com:19302"}]
        turn_server = (getattr(settings, "TURN_SERVER", "") or "").strip()
        if not turn_server:
            return ice_servers

        urls = [item.strip() for item in turn_server.split(",") if item.strip()]
        turn_config = {"urls": urls if len(urls) > 1 else urls[0]}
        turn_username = (getattr(settings, "TURN_USERNAME", "") or "").strip()
        turn_password = (getattr(settings, "TURN_PASSWORD", "") or "").strip()
        if turn_username:
            turn_config["username"] = turn_username
        if turn_password:
            turn_config["credential"] = turn_password
        ice_servers.append(turn_config)
        return ice_servers

    def create_room(self, meeting):
        return {
            "provider": self.provider_name,
            "room_identifier": meeting.room_identifier,
            "created": True,
            "message": "Campus Pulse direct room is ready.",
        }

    def generate_access_token(self, meeting, participant_name, role="participant"):
        return LiveParticipantAccess(
            room_identifier=meeting.room_identifier,
            participant_name=participant_name,
            role=role,
            provider=self.provider_name,
            ice_servers=self._ice_servers(),
        )

    def close_room(self, meeting):
        return {"provider": self.provider_name, "closed": True}

    def remove_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "removed": False}

    def mute_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "muted": False}


class LiveKitProvider(BaseLiveProvider):
    """LiveKit media provider.

    Django signs short-lived access tokens. The browser uses those tokens with
    LiveKit's JavaScript SDK so audio/video traffic goes through LiveKit, not
    through ordinary Django/Vercel HTTP requests.
    """

    provider_name = "livekit"

    def __init__(self):
        self.server_url = (
            getattr(settings, "LIVE_SERVER_URL", "")
            or getattr(settings, "LIVEKIT_URL", "")
            or ""
        ).strip()
        self.api_key = (
            getattr(settings, "LIVE_API_KEY", "")
            or getattr(settings, "LIVEKIT_API_KEY", "")
            or ""
        ).strip()
        self.api_secret = (
            getattr(settings, "LIVE_API_SECRET", "")
            or getattr(settings, "LIVEKIT_API_SECRET", "")
            or ""
        ).strip()
        if not self.server_url or not self.api_key or not self.api_secret:
            raise LiveProviderError("LiveKit needs LIVE_SERVER_URL, LIVE_API_KEY, and LIVE_API_SECRET.")

    @staticmethod
    def _base64url(data):
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

    def _sign_jwt(self, payload):
        header = {"alg": "HS256", "typ": "JWT"}
        encoded_header = self._base64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        encoded_payload = self._base64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
        signature = hmac.new(self.api_secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
        return f"{encoded_header}.{encoded_payload}.{self._base64url(signature)}"

    def create_room(self, meeting):
        return {
            "provider": self.provider_name,
            "room_identifier": meeting.room_identifier,
            "created": True,
            "message": "LiveKit creates the room when the first authorized participant joins.",
        }

    def generate_access_token(self, meeting, participant_name, role="participant"):
        now = int(time.time())
        identity = f"{role}-{meeting.pk}-{participant_name}".lower().replace(" ", "-")[:96]
        can_publish_sources = []
        if meeting.allow_microphone:
            can_publish_sources.append("microphone")
        if meeting.allow_camera:
            can_publish_sources.append("camera")
        if meeting.allow_screen_share and role == "host":
            can_publish_sources.append("screen_share")

        payload = {
            "iss": self.api_key,
            "sub": identity,
            "name": participant_name,
            "nbf": now - 10,
            "exp": now + 60 * 60 * 4,
            "video": {
                "roomJoin": True,
                "room": meeting.room_identifier,
                "canPublish": bool(can_publish_sources),
                "canPublishData": True,
                "canSubscribe": True,
                "canPublishSources": can_publish_sources,
                "roomAdmin": role == "host",
            },
            "metadata": json.dumps({"role": role, "meeting_id": meeting.pk}),
        }
        return LiveParticipantAccess(
            room_identifier=meeting.room_identifier,
            participant_name=participant_name,
            role=role,
            token=self._sign_jwt(payload),
            server_url=self.server_url,
            provider=self.provider_name,
        )

    def close_room(self, meeting):
        return {"provider": self.provider_name, "closed": True}

    def remove_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "removed": False, "message": "Moderation API wiring can be added after provider credentials are active."}

    def mute_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "muted": False, "message": "Moderation API wiring can be added after provider credentials are active."}


class JitsiProvider(BaseLiveProvider):
    """Embedded Jitsi Meet provider.

    This keeps the meeting inside the Campus Pulse room while borrowing a
    proven Meet-style media layer for microphone, camera, and screen sharing.
    """

    provider_name = "jitsi"

    def __init__(self):
        self.server_url = (getattr(settings, "LIVE_SERVER_URL", "") or "meet.jit.si").strip()
        self.server_url = self.server_url.replace("https://", "").replace("http://", "").rstrip("/")

    def create_room(self, meeting):
        return {
            "provider": self.provider_name,
            "room_identifier": meeting.room_identifier,
            "created": True,
            "message": "Jitsi creates the room when the first participant joins.",
        }

    def generate_access_token(self, meeting, participant_name, role="participant"):
        return LiveParticipantAccess(
            room_identifier=meeting.room_identifier,
            participant_name=participant_name,
            role=role,
            token="",
            server_url=self.server_url,
            provider=self.provider_name,
        )

    def close_room(self, meeting):
        return {"provider": self.provider_name, "closed": True}

    def remove_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "removed": False}

    def mute_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "muted": False}


class DailyProvider(BaseLiveProvider):
    """Daily media provider.

    Django keeps Campus Pulse permissions and ministry workflow. Daily carries
    the live microphone, camera, screen share, and moderator-capable meeting UI
    through a private room and short-lived meeting tokens.
    """

    provider_name = "daily"

    def __init__(self):
        self.api_key = (getattr(settings, "DAILY_API_KEY", "") or "").strip()
        raw_domain = (
            getattr(settings, "DAILY_DOMAIN", "")
            or getattr(settings, "LIVE_SERVER_URL", "")
            or ""
        ).strip()
        if raw_domain and "://" not in raw_domain:
            raw_domain = f"https://{raw_domain}"
        parsed_domain = urlparse(raw_domain)
        self.domain = (parsed_domain.netloc or parsed_domain.path).split("/")[0].strip().rstrip("/")
        if self.domain and "." not in self.domain:
            self.domain = f"{self.domain}.daily.co"
        if not self.api_key or not self.domain:
            raise LiveProviderError("Daily needs DAILY_API_KEY and DAILY_DOMAIN.")

    @staticmethod
    def _room_name(meeting):
        base = meeting.provider_room_id or meeting.room_identifier or meeting.slug or f"pulse-{meeting.pk}"
        name = re.sub(r"[^a-z0-9-]+", "-", base.lower()).strip("-")
        return name[:80] or f"pulse-{meeting.pk}"

    def _api_post(self, path, payload):
        body = json.dumps(payload).encode("utf-8")
        api_request = request.Request(
            f"https://api.daily.co/v1/{path.lstrip('/')}",
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with request.urlopen(api_request, timeout=12) as response:
                return json.loads(response.read().decode("utf-8") or "{}")
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise LiveProviderError(f"Daily API error {exc.code}: {detail[:240]}") from exc
        except error.URLError as exc:
            raise LiveProviderError(f"Daily API could not be reached: {exc.reason}") from exc

    def create_room(self, meeting):
        room_name = self._room_name(meeting)
        if meeting.provider_room_id:
            return {
                "provider": self.provider_name,
                "room_identifier": room_name,
                "created": False,
                "message": "Daily room already connected.",
            }

        properties = {
            "enable_prejoin_ui": True,
            "enable_people_ui": True,
            "enable_network_ui": True,
            "enable_pip_ui": True,
            "enable_hand_raising": meeting.allow_raise_hand,
            "enable_emoji_reactions": meeting.allow_reactions,
            "enable_screenshare": meeting.allow_screen_share,
            "enable_chat": meeting.allow_chat,
            "enable_shared_chat_history": meeting.chat_history_enabled,
            "start_video_off": True,
            "start_audio_off": True,
            "eject_at_room_exp": True,
            "exp": int(meeting.end_datetime.timestamp()) + 60 * 60,
            "lang": "en",
        }
        if meeting.maximum_participants:
            properties["max_participants"] = meeting.maximum_participants

        try:
            self._api_post(
                "rooms",
                {
                    "name": room_name,
                    "privacy": "private",
                    "properties": properties,
                },
            )
        except LiveProviderError as exc:
            message = str(exc).lower()
            if "already" not in message and "exist" not in message and "taken" not in message:
                raise
        meeting.provider_room_id = room_name
        meeting.save(update_fields=["provider_room_id", "visibility", "requires_authentication", "updated_at"])
        return {
            "provider": self.provider_name,
            "room_identifier": room_name,
            "created": True,
            "message": "Daily room created.",
        }

    def generate_access_token(self, meeting, participant_name, role="participant"):
        if not meeting.provider_room_id:
            self.create_room(meeting)
        room_name = self._room_name(meeting)
        participant_identity = re.sub(r"[^a-z0-9_-]+", "-", f"{role}-{meeting.pk}-{participant_name}".lower()).strip("-")[:120]
        token_response = self._api_post(
            "meeting-tokens",
            {
                "properties": {
                    "room_name": room_name,
                    "is_owner": role == "host",
                    "user_name": participant_name,
                    "user_id": participant_identity or f"{role}-{meeting.pk}",
                    "enable_screenshare": meeting.allow_screen_share and role == "host",
                    "start_video_off": True,
                    "start_audio_off": role != "host",
                    "eject_at_token_exp": False,
                    "exp": int(meeting.end_datetime.timestamp()) + 60 * 60,
                }
            },
        )
        return LiveParticipantAccess(
            room_identifier=room_name,
            participant_name=participant_name,
            role=role,
            token=token_response.get("token", ""),
            server_url=f"https://{self.domain}/{room_name}",
            provider=self.provider_name,
        )

    def close_room(self, meeting):
        return {"provider": self.provider_name, "closed": True}

    def remove_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "removed": False, "message": "Use the embedded Daily host controls for participant moderation."}

    def mute_participant(self, meeting, participant_identity):
        return {"provider": self.provider_name, "muted": False, "message": "Use the embedded Daily host controls for participant moderation."}


def get_live_provider():
    provider = (getattr(settings, "LIVE_PROVIDER", "") or "").strip().lower()
    if provider in {"none", "disabled"}:
        return NullLiveProvider()
    if provider in {"", "direct"}:
        return DirectLiveProvider()
    if provider == "jitsi":
        return JitsiProvider()
    if provider == "livekit":
        return LiveKitProvider()
    if provider == "daily":
        return DailyProvider()
    raise LiveProviderError(f"Pulse Live provider '{provider}' is not implemented yet.")
