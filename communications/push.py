import json

from django.conf import settings

from .models import PushDevice


def _firebase_app():
    service_account_json = getattr(settings, "FIREBASE_SERVICE_ACCOUNT_JSON", "")
    project_id = getattr(settings, "FIREBASE_PROJECT_ID", "")
    if not service_account_json or not project_id:
        return None

    try:
        import firebase_admin
        from firebase_admin import credentials
    except ImportError:
        return None

    try:
        return firebase_admin.get_app("campus-pulse-push")
    except ValueError:
        pass

    try:
        credentials_data = json.loads(service_account_json)
        credential = credentials.Certificate(credentials_data)
        return firebase_admin.initialize_app(
            credential,
            {"projectId": project_id},
            name="campus-pulse-push",
        )
    except (ValueError, TypeError, json.JSONDecodeError):
        return None


def firebase_push_setup_issue():
    """Return a safe, non-secret explanation when Firebase Admin cannot start."""
    service_account_json = getattr(settings, "FIREBASE_SERVICE_ACCOUNT_JSON", "")
    project_id = getattr(settings, "FIREBASE_PROJECT_ID", "")
    if not project_id:
        return "FIREBASE_PROJECT_ID is missing from this Vercel deployment."
    if not service_account_json:
        return "FIREBASE_SERVICE_ACCOUNT_JSON is not available to this Vercel deployment."

    try:
        from firebase_admin import credentials
    except ImportError:
        return "The Firebase Admin SDK is missing from the deployed Python dependencies."

    try:
        account = json.loads(service_account_json)
        if not isinstance(account, dict) or account.get("project_id") != project_id:
            return "The service-account JSON is invalid or belongs to a different Firebase project."
        credentials.Certificate(account)
    except (ValueError, TypeError, json.JSONDecodeError):
        return "The service-account JSON could not be read. Re-save the complete JSON downloaded from Firebase."
    return "Firebase Admin could not initialize from the saved service-account settings."


def send_push_to_members(member_ids, title, body, link):
    """Send one FCM notification per enrolled device. Returns configured, sent, failed."""
    app = _firebase_app()
    if not app:
        return False, 0, 0

    devices = list(PushDevice.objects.filter(member_id__in=set(member_ids)).only("id", "token"))
    if not devices:
        return True, 0, 0

    try:
        from firebase_admin import messaging
    except ImportError:
        return False, 0, 0

    sent_count = 0
    failed_count = 0
    for start in range(0, len(devices), 500):
        batch = devices[start:start + 500]
        message = messaging.MulticastMessage(
            tokens=[device.token for device in batch],
            notification=messaging.Notification(title=title, body=body[:240]),
            data={"url": link},
            android=messaging.AndroidConfig(
                priority="high",
                notification=messaging.AndroidNotification(
                    channel_id="campus_pulse_updates",
                    click_action="org.campuspulse.app.OPEN_ANNOUNCEMENT",
                ),
            ),
            webpush=messaging.WebpushConfig(
                fcm_options=messaging.WebpushFCMOptions(link=link),
            ),
        )
        try:
            result = messaging.send_each_for_multicast(message, app=app)
            sent_count += result.success_count
            failed_count += result.failure_count
        except Exception:
            failed_count += len(batch)
    return True, sent_count, failed_count


def send_push_to_all_members(title, body, path):
    """Send to every signed-in member device that opted in to push alerts."""
    if not _firebase_app():
        return False, 0, 0
    from members.models import JoinRequest

    member_ids = JoinRequest.objects.filter(
        status__in=("new", "contacted", "approved", "joined")
    ).values_list("pk", flat=True)
    base_url = getattr(settings, "PUBLIC_SITE_URL", "https://campus-pulse-lac.vercel.app").rstrip("/")
    link = path if path.startswith("https://") else base_url + (path if path.startswith("/") else "/" + path)
    return send_push_to_members(member_ids, title, body, link)
