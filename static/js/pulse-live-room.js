(function () {
  const room = document.querySelector("[data-pulse-live-room]");
  if (!room) return;

  const video = room.querySelector("[data-local-video]");
  const logo = room.querySelector("[data-speaker-logo]");
  const notes = room.querySelector("[data-live-notes]");
  const remoteMedia = room.querySelector("[data-remote-media]");
  const mediaCount = room.querySelector("[data-media-count]");
  const connectionStatus = room.querySelector("[data-connection-status]");
  const mediaConfigScript = document.getElementById("pulse-live-media-config");
  const mediaConfig = mediaConfigScript ? JSON.parse(mediaConfigScript.textContent) : {};
  const meetingId = room.dataset.meetingId || "room";
  const presenceUrl = room.dataset.presenceUrl || "";
  const signalUrl = room.dataset.signalUrl || "";
  const participantName = room.dataset.participantName || "Guest";
  const participantRole = room.dataset.participantRole || "participant";
  const streams = { user: null, screen: null };
  const livekit = { room: null, audioTrack: null, videoTrack: null, screenEnabled: false, listening: false };
  const remoteCards = new Map();
  const direct = {
    started: false,
    clientId: sessionStorage.getItem(`pulse-live-client-${meetingId}`) || (crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`),
    peers: new Map(),
    localStream: null,
    lastSignalId: 0,
    presenceTimer: null,
    signalTimer: null,
  };
  sessionStorage.setItem(`pulse-live-client-${meetingId}`, direct.clientId);

  function hasLiveKit() {
    return mediaConfig.provider === "livekit" && mediaConfig.token && mediaConfig.server_url;
  }

  function hasJitsi() {
    return mediaConfig.provider === "jitsi" && mediaConfig.room_identifier && mediaConfig.server_url;
  }

  function hasDaily() {
    return mediaConfig.provider === "daily" && mediaConfig.server_url && mediaConfig.token;
  }

  function setButton(button, active, label, iconClass) {
    button.classList.toggle("active", active);
    const icon = button.querySelector("i");
    const text = button.querySelector("span");
    if (icon) icon.className = `bi ${iconClass}`;
    if (text) text.textContent = label;
  }

  function setConnectionStatus(message, state) {
    if (!connectionStatus) return;
    connectionStatus.textContent = message;
    connectionStatus.classList.toggle("success", state === "success");
    connectionStatus.classList.toggle("error", state === "error");
  }

  function directIceServers() {
    const configuredServers = Array.isArray(mediaConfig.ice_servers) ? mediaConfig.ice_servers.filter(Boolean) : [];
    if (configuredServers.length) return configuredServers;
    return [{ urls: "stun:stun.l.google.com:19302" }];
  }

  function hasTurnRelay() {
    return directIceServers().some((server) => {
      const urls = Array.isArray(server.urls) ? server.urls : [server.urls];
      return urls.some((url) => String(url || "").toLowerCase().startsWith("turn"));
    });
  }

  function csrfToken() {
    const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function initJitsiMeeting() {
    const container = room.querySelector("[data-jitsi-meet]");
    if (!container || !hasJitsi()) return;
    if (!window.JitsiMeetExternalAPI) {
      setConnectionStatus("The embedded meeting engine is still loading. Refresh and try again.", "error");
      return;
    }

    const jitsiRoomName = `CampusPulse-${String(mediaConfig.room_identifier).replace(/[^A-Za-z0-9-]/g, "-")}`;
    const api = new window.JitsiMeetExternalAPI(mediaConfig.server_url, {
      roomName: jitsiRoomName,
      parentNode: container,
      width: "100%",
      height: "100%",
      userInfo: {
        displayName: participantName,
      },
      configOverwrite: {
        prejoinPageEnabled: false,
        startWithAudioMuted: participantRole !== "host",
        startWithVideoMuted: true,
        disableDeepLinking: true,
        enableWelcomePage: false,
        defaultLanguage: "en",
      },
      interfaceConfigOverwrite: {
        SHOW_JITSI_WATERMARK: false,
        SHOW_WATERMARK_FOR_GUESTS: false,
        MOBILE_APP_PROMO: false,
        DEFAULT_BACKGROUND: "#050505",
      },
    });

    api.addEventListener("videoConferenceJoined", () => {
      setConnectionStatus("You are inside Pulse Live. Use the meeting controls to speak or switch camera.", "success");
    });
    api.addEventListener("audioMuteStatusChanged", (event) => {
      setConnectionStatus(event.muted ? "Your microphone is muted." : "Your microphone is live. Others can hear you.", "success");
    });
    api.addEventListener("videoMuteStatusChanged", (event) => {
      setConnectionStatus(event.muted ? "Your camera is off." : "Your camera is live. Others can see you.", "success");
    });
    window.addEventListener("beforeunload", () => api.dispose());
  }

  initJitsiMeeting();

  function initDailyMeeting() {
    const container = room.querySelector("[data-daily-meet]");
    if (!container || !hasDaily()) return;
    if (!window.DailyIframe) {
      setConnectionStatus("The Daily meeting engine is still loading. Refresh and try again.", "error");
      return;
    }

    const frame = window.DailyIframe.createFrame(container, {
      iframeStyle: {
        width: "100%",
        height: "100%",
        border: "0",
        borderRadius: "0",
        backgroundColor: "#050505",
      },
      showLeaveButton: true,
      showFullscreenButton: true,
      dailyConfig: {
        userName: participantName,
      },
    });

    frame.on("joining-meeting", () => {
      setConnectionStatus("Joining the Pulse Live media room...", "");
    });
    frame.on("joined-meeting", () => {
      const hostMessage = participantRole === "host"
        ? "You are in as host. Use the Daily controls to manage audio, camera, screen share, and participants."
        : "You are in Pulse Live. Use the Daily controls to listen, speak, or switch camera.";
      setConnectionStatus(hostMessage, "success");
    });
    frame.on("left-meeting", () => {
      setConnectionStatus("You left the Daily media room. The Campus Pulse room is still open.", "");
    });
    frame.on("error", (event) => {
      const message = event?.errorMsg || event?.error?.msg || "Daily could not connect this meeting.";
      setConnectionStatus(message, "error");
    });

    frame.join({
      url: mediaConfig.server_url,
      token: mediaConfig.token,
      userName: participantName,
    }).catch((error) => {
      setConnectionStatus(error?.message || "Daily could not join this meeting.", "error");
    });

    window.addEventListener("beforeunload", () => frame.destroy());
  }

  initDailyMeeting();

  function liveKitClient() {
    return window.LivekitClient || window.LiveKit || null;
  }

  function showLocalVideoTrack(track) {
    if (!video || !track) return;
    const mediaStreamTrack = track.mediaStreamTrack || track;
    video.srcObject = new MediaStream([mediaStreamTrack]);
    video.hidden = false;
    if (logo) logo.hidden = true;
  }

  function participantLabel(participant) {
    return participant.name || participant.identity || "Participant";
  }

  function updateRemoteCount() {
    if (!mediaCount) return;
    const count = remoteCards.size;
    mediaCount.textContent = count ? `${count} live participant${count === 1 ? "" : "s"}` : "Waiting for other speakers";
  }

  function getRemoteCard(participant) {
    if (!remoteMedia) return null;
    remoteMedia.querySelector(".remote-participant-empty")?.remove();
    const identity = participant.identity || `participant-${remoteCards.size + 1}`;
    if (remoteCards.has(identity)) return remoteCards.get(identity);

    const card = document.createElement("article");
    card.className = "remote-participant-card";
    card.dataset.participantIdentity = identity;
    card.innerHTML = `
      <div class="remote-video-slot" data-video-slot>
        <i class="bi bi-person-video3"></i>
      </div>
      <div class="remote-participant-meta">
        <strong></strong>
        <span>Connected</span>
      </div>
    `;
    card.querySelector("strong").textContent = participantLabel(participant);
    remoteMedia.appendChild(card);
    remoteCards.set(identity, card);
    updateRemoteCount();
    return card;
  }

  function removeRemoteCardIfEmpty(participant) {
    const identity = participant.identity;
    const card = remoteCards.get(identity);
    if (!card) return;
    if (card.querySelector("audio, video")) return;
    card.remove();
    remoteCards.delete(identity);
    updateRemoteCount();
    if (remoteMedia && !remoteCards.size) {
      remoteMedia.innerHTML = `
        <article class="remote-participant-card remote-participant-empty">
          <i class="bi bi-broadcast"></i>
          <span>When people switch on camera or speak, they will appear here.</span>
        </article>
      `;
    }
  }

  async function playMediaElement(element) {
    if (!element || element.tagName !== "AUDIO") return;
    try {
      element.volume = 1;
      await element.play();
    } catch (error) {
      setConnectionStatus("Tap Listen to allow meeting audio in this browser.", "error");
    }
  }

  function attachRemoteTrack(track, participant) {
    const card = getRemoteCard(participant);
    if (!card) return;
    const element = track.attach();
    const identity = participant.identity || "participant";
    element.dataset.remoteParticipant = identity;
    element.dataset.trackSid = track.sid || `${identity}-${track.kind}`;
    element.autoplay = true;
    element.playsInline = true;

    if (track.kind === "video") {
      const slot = card.querySelector("[data-video-slot]");
      if (slot) {
        slot.innerHTML = "";
        slot.appendChild(element);
      }
    } else {
      element.controls = false;
      element.hidden = true;
      card.appendChild(element);
      if (livekit.listening) playMediaElement(element);
    }
  }

  function attachBrowserRemoteTrack(track, stream, participant) {
    const card = getRemoteCard(participant);
    if (!card) return;
    const existing = card.querySelector(`[data-browser-track-id="${track.id}"]`);
    if (existing) return;

    const element = document.createElement(track.kind === "video" ? "video" : "audio");
    element.dataset.browserTrackId = track.id;
    element.autoplay = true;
    element.playsInline = true;
    element.srcObject = new MediaStream([track]);
    if (track.kind === "video") {
      const slot = card.querySelector("[data-video-slot]");
      if (slot) {
        slot.innerHTML = "";
        slot.appendChild(element);
      }
    } else {
      element.hidden = true;
      card.appendChild(element);
      if (direct.started || livekit.listening) playMediaElement(element);
    }

    track.addEventListener("ended", () => {
      element.remove();
      removeRemoteCardIfEmpty(participant);
    });
  }

  function detachRemoteTrack(track, participant) {
    track.detach().forEach((element) => element.remove());
    removeRemoteCardIfEmpty(participant);
  }

  function attachExistingRemoteTracks(mediaRoom) {
    mediaRoom.remoteParticipants?.forEach((participant) => {
      participant.trackPublications?.forEach((publication) => {
        if (publication.track && publication.isSubscribed !== false) {
          attachRemoteTrack(publication.track, participant);
        }
      });
    });
  }

  async function postJson(url, payload) {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(payload),
      credentials: "same-origin",
    });
    if (!response.ok) throw new Error(`Request failed: ${response.status}`);
    return response.json();
  }

  async function sendSignal(targetClientId, signalType, payload) {
    if (!signalUrl) return;
    await postJson(signalUrl, {
      client_id: direct.clientId,
      target_client_id: targetClientId,
      signal_type: signalType,
      payload,
    });
  }

  function createPeerConnection(participant) {
    if (direct.peers.has(participant.client_id)) return direct.peers.get(participant.client_id);
    const peer = {
      participant,
      makingOffer: false,
      connection: new RTCPeerConnection({
        iceServers: directIceServers(),
      }),
    };

    peer.connection.onicecandidate = (event) => {
      if (event.candidate) {
        sendSignal(participant.client_id, "candidate", event.candidate.toJSON()).catch(() => {});
      }
    };
    peer.connection.ontrack = (event) => {
      attachBrowserRemoteTrack(event.track, event.streams[0], {
        identity: participant.client_id,
        name: participant.name,
      });
    };
    peer.connection.onconnectionstatechange = () => {
      const state = peer.connection.connectionState;
      if (state === "connected") setConnectionStatus("Connected. Audio/video can now flow between participants.", "success");
      if (state === "failed" || state === "disconnected") {
        const relayHint = hasTurnRelay()
          ? "Connection was interrupted. Keep the room open while it reconnects."
          : "This network is blocking direct audio/video. Add TURN relay settings in Vercel so phones can hear each other.";
        setConnectionStatus(relayHint, "error");
      }
    };
    peer.connection.onnegotiationneeded = async () => {
      try {
        peer.makingOffer = true;
        await peer.connection.setLocalDescription(await peer.connection.createOffer());
        await sendSignal(participant.client_id, "offer", peer.connection.localDescription.toJSON());
      } catch (error) {
        setConnectionStatus("Could not prepare the media connection. Try rejoining the room.", "error");
      } finally {
        peer.makingOffer = false;
      }
    };

    if (direct.localStream) {
      direct.localStream.getTracks().forEach((track) => peer.connection.addTrack(track, direct.localStream));
    }
    direct.peers.set(participant.client_id, peer);
    return peer;
  }

  async function ensureDirectLocalStream(constraints) {
    const needsAudio = constraints.audio && (!direct.localStream || !direct.localStream.getAudioTracks().length);
    const needsVideo = constraints.video && (!direct.localStream || !direct.localStream.getVideoTracks().length);
    if (needsAudio || needsVideo) {
      const newStream = await navigator.mediaDevices.getUserMedia({ audio: needsAudio, video: needsVideo });
      const tracks = [
        ...(direct.localStream ? direct.localStream.getTracks() : []),
        ...newStream.getTracks(),
      ];
      direct.localStream = new MediaStream(tracks);
      streams.user = direct.localStream;
      if (needsVideo && video) {
        video.srcObject = direct.localStream;
        video.hidden = false;
        if (logo) logo.hidden = true;
      }
      direct.peers.forEach((peer) => {
        newStream.getTracks().forEach((track) => peer.connection.addTrack(track, direct.localStream));
      });
    }
    return direct.localStream;
  }

  async function syncPresence() {
    if (!presenceUrl) return;
    const data = await postJson(presenceUrl, {
      client_id: direct.clientId,
      display_name: participantName,
    });
    (data.participants || []).forEach((participant) => createPeerConnection(participant));
  }

  async function pollSignals() {
    if (!signalUrl) return;
    const response = await fetch(`${signalUrl}?client_id=${encodeURIComponent(direct.clientId)}&after=${direct.lastSignalId}`, {
      headers: { "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin",
      cache: "no-store",
    });
    if (!response.ok) return;
    const data = await response.json();
    for (const item of data.signals || []) {
      direct.lastSignalId = Math.max(direct.lastSignalId, item.id);
      const participant = {
        client_id: item.sender_client_id,
        name: item.sender_name || "Participant",
      };
      const peer = createPeerConnection(participant);
      if (item.signal_type === "offer") {
        await peer.connection.setRemoteDescription(item.payload);
        if (direct.localStream) {
          direct.localStream.getTracks().forEach((track) => {
            const alreadyAdded = peer.connection.getSenders().some((sender) => sender.track === track);
            if (!alreadyAdded) peer.connection.addTrack(track, direct.localStream);
          });
        }
        await peer.connection.setLocalDescription(await peer.connection.createAnswer());
        await sendSignal(item.sender_client_id, "answer", peer.connection.localDescription.toJSON());
      }
      if (item.signal_type === "answer" && peer.connection.signalingState !== "stable") {
        await peer.connection.setRemoteDescription(item.payload);
      }
      if (item.signal_type === "candidate" && item.payload) {
        await peer.connection.addIceCandidate(item.payload).catch(() => {});
      }
    }
  }

  async function startDirectRoom() {
    if (!presenceUrl || !signalUrl || direct.started || hasLiveKit() || hasDaily() || hasJitsi()) return;
    if (!("RTCPeerConnection" in window)) {
      setConnectionStatus("This browser does not support live audio/video rooms.", "error");
      return;
    }
    direct.started = true;
    setConnectionStatus("Joining the direct Pulse Live room...", "");
    await syncPresence();
    await pollSignals();
    direct.presenceTimer = window.setInterval(() => syncPresence().catch(() => {}), 5000);
    direct.signalTimer = window.setInterval(() => pollSignals().catch(() => {}), 1800);
    const relayMessage = hasTurnRelay()
      ? "Direct Pulse Live room is ready with relay support. Switch on Mic to speak, or Camera to be seen."
      : "Direct Pulse Live room is ready. Add TURN relay settings for reliable sound across phones and campus networks.";
    setConnectionStatus(relayMessage, hasTurnRelay() ? "success" : "error");
  }

  async function connectLiveKit() {
    if (!hasLiveKit()) return null;
    if (livekit.room) return livekit.room;
    const LK = liveKitClient();
    if (!LK || !LK.Room) {
      alert("Pulse Live media is still loading. Please try again in a moment.");
      return null;
    }

    const mediaRoom = new LK.Room({ adaptiveStream: true, dynacast: true });
    const events = LK.RoomEvent || {};
    mediaRoom.on(events.TrackSubscribed || "trackSubscribed", (track, publication, participant) => {
      attachRemoteTrack(track, participant);
    });
    mediaRoom.on(events.TrackUnsubscribed || "trackUnsubscribed", (track, publication, participant) => {
      detachRemoteTrack(track, participant || {});
    });
    mediaRoom.on(events.ParticipantDisconnected || "participantDisconnected", (participant) => {
      const card = remoteCards.get(participant.identity);
      if (card) card.remove();
      remoteCards.delete(participant.identity);
      updateRemoteCount();
    });
    mediaRoom.on(events.Disconnected || "disconnected", () => {
      livekit.room = null;
      livekit.audioTrack = null;
      livekit.videoTrack = null;
    });
    setConnectionStatus("Connecting to Pulse Live media...", "");
    await mediaRoom.connect(mediaConfig.server_url, mediaConfig.token);
    if (mediaRoom.startAudio) {
      await mediaRoom.startAudio().catch(() => {});
    }
    livekit.room = mediaRoom;
    attachExistingRemoteTracks(mediaRoom);
    setConnectionStatus("Connected to Pulse Live media. Switch on Mic to speak, or Camera to be seen.", "success");
    return livekit.room;
  }

  async function listenLiveKit(button) {
    if (!hasLiveKit()) {
      try {
        await startDirectRoom();
        direct.started = true;
        remoteMedia?.querySelectorAll("audio").forEach((element) => playMediaElement(element));
        setButton(button, true, "Listening", "bi-volume-up-fill");
      } catch (error) {
        alert("Audio could not start. Check browser sound permission and try again.");
      }
      return;
    }

    try {
      const mediaRoom = await connectLiveKit();
      if (!mediaRoom) return;
      if (mediaRoom.startAudio) await mediaRoom.startAudio();
      livekit.listening = true;
      remoteMedia?.querySelectorAll("audio").forEach((element) => playMediaElement(element));
      setButton(button, true, "Listening", "bi-volume-up-fill");
    } catch (error) {
      alert("Audio could not start. Check browser sound permission and try again.");
    }
  }

  async function ensureUserMedia(constraints) {
    if (!streams.user) {
      streams.user = await navigator.mediaDevices.getUserMedia(constraints);
    }
    const hasVideo = streams.user.getVideoTracks().length > 0;
    if (video && hasVideo) {
      video.srcObject = streams.user;
      video.hidden = false;
      if (logo) logo.hidden = true;
    }
    return streams.user;
  }

  function stopTracks(kind) {
    if (!streams.user) return;
    streams.user.getTracks().forEach((track) => {
      if (!kind || track.kind === kind) track.stop();
    });
    const hasLiveTracks = streams.user.getTracks().some((track) => track.readyState === "live");
    if (!hasLiveTracks) {
      streams.user = null;
      if (video) {
        video.srcObject = null;
        video.hidden = true;
      }
      if (logo) logo.hidden = false;
    }
  }

  async function toggleMic(button) {
    if (hasLiveKit()) {
      try {
        const LK = liveKitClient();
        const mediaRoom = await connectLiveKit();
        if (!LK || !mediaRoom) return;
        if (!livekit.audioTrack) {
          livekit.audioTrack = await LK.createLocalAudioTrack();
          await mediaRoom.localParticipant.publishTrack(livekit.audioTrack);
          livekit.listening = true;
          setButton(button, true, "Mic On", "bi-mic");
          setConnectionStatus("Your microphone is live. Others in this room can hear you.", "success");
          return;
        }
        if (livekit.audioTrack.isMuted) {
          await livekit.audioTrack.unmute();
          setButton(button, true, "Mic On", "bi-mic");
          setConnectionStatus("Your microphone is live. Others in this room can hear you.", "success");
        } else {
          await livekit.audioTrack.mute();
          setButton(button, false, "Muted", "bi-mic-mute");
          setConnectionStatus("Your microphone is muted.", "success");
        }
      } catch (error) {
        alert("Microphone access was blocked. Allow microphone permission in your browser.");
      }
      return;
    }

    try {
      await startDirectRoom();
      const hadAudio = !!(direct.localStream && direct.localStream.getAudioTracks().length);
      const stream = await ensureDirectLocalStream({ audio: true, video: false });
      const audioTrack = stream.getAudioTracks()[0];
      if (!audioTrack) return;
      if (!hadAudio || !audioTrack.enabled) {
        audioTrack.enabled = true;
        setButton(button, true, "Mic On", "bi-mic");
        setConnectionStatus("Your microphone is live. Others in this room can hear you.", "success");
        return;
      }
      audioTrack.enabled = false;
      setButton(button, false, "Muted", "bi-mic-mute");
      setConnectionStatus("Your microphone is muted.", "success");
    } catch (error) {
      alert("Microphone access was blocked. Allow microphone permission in your browser.");
    }
  }

  async function toggleCamera(button) {
    if (hasLiveKit()) {
      try {
        const LK = liveKitClient();
        const mediaRoom = await connectLiveKit();
        if (!LK || !mediaRoom) return;
        if (!livekit.videoTrack) {
          livekit.videoTrack = await LK.createLocalVideoTrack();
          await mediaRoom.localParticipant.publishTrack(livekit.videoTrack);
          showLocalVideoTrack(livekit.videoTrack);
          setButton(button, true, "Camera On", "bi-camera-video");
          setConnectionStatus("Your camera is live. Others in this room can see you.", "success");
          return;
        }
        if (livekit.videoTrack.isMuted) {
          await livekit.videoTrack.unmute();
          showLocalVideoTrack(livekit.videoTrack);
          setButton(button, true, "Camera On", "bi-camera-video");
          setConnectionStatus("Your camera is live. Others in this room can see you.", "success");
        } else {
          await livekit.videoTrack.mute();
          setButton(button, false, "Camera Off", "bi-camera-video-off");
          setConnectionStatus("Your camera is off.", "success");
        }
      } catch (error) {
        alert("Camera access was blocked. Allow camera permission in your browser.");
      }
      return;
    }

    try {
      await startDirectRoom();
      const hadVideo = !!(direct.localStream && direct.localStream.getVideoTracks().length);
      const stream = await ensureDirectLocalStream({ audio: false, video: true });
      const videoTrack = stream.getVideoTracks()[0];
      if (!videoTrack) return;
      if (!hadVideo || !videoTrack.enabled) {
        videoTrack.enabled = true;
        setButton(button, true, "Camera On", "bi-camera-video");
        setConnectionStatus("Your camera is live. Others in this room can see you.", "success");
        return;
      }
      videoTrack.enabled = false;
      setButton(button, false, "Camera Off", "bi-camera-video-off");
      setConnectionStatus("Your camera is off.", "success");
    } catch (error) {
      alert("Camera access was blocked. Allow camera permission in your browser.");
    }
  }

  async function shareScreen(button) {
    if (hasLiveKit()) {
      try {
        const mediaRoom = await connectLiveKit();
        if (!mediaRoom || !mediaRoom.localParticipant.setScreenShareEnabled) return;
        livekit.screenEnabled = !livekit.screenEnabled;
        await mediaRoom.localParticipant.setScreenShareEnabled(livekit.screenEnabled);
        setButton(button, livekit.screenEnabled, livekit.screenEnabled ? "Sharing" : "Share", livekit.screenEnabled ? "bi-display-fill" : "bi-display");
      } catch (error) {
        alert("Screen sharing was cancelled or blocked.");
      }
      return;
    }

    try {
      if (!navigator.mediaDevices.getDisplayMedia) {
        alert("Screen sharing is not supported in this browser.");
        return;
      }
      streams.screen = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false });
      if (video) {
        video.srcObject = streams.screen;
        video.hidden = false;
      }
      if (logo) logo.hidden = true;
      setButton(button, true, "Sharing", "bi-display-fill");
      streams.screen.getVideoTracks()[0].addEventListener("ended", () => {
        setButton(button, false, "Share", "bi-display");
        if (streams.user && video) {
          video.srcObject = streams.user;
        } else if (video) {
          video.srcObject = null;
          video.hidden = true;
          if (logo) logo.hidden = false;
        }
      });
    } catch (error) {
      alert("Screen sharing was cancelled or blocked.");
    }
  }

  room.addEventListener("click", (event) => {
    const button = event.target.closest("[data-control]");
    if (!button) return;
    const control = button.dataset.control;
    if (control === "listen") listenLiveKit(button);
    if (control === "mic") toggleMic(button);
    if (control === "camera") toggleCamera(button);
    if (control === "screen") shareScreen(button);
  });

  room.querySelectorAll(".pulse-live-tabs [data-bs-target]").forEach((button) => {
    button.addEventListener("click", (event) => {
      event.preventDefault();
      const target = room.querySelector(button.dataset.bsTarget);
      if (!target) return;
      room.querySelectorAll(".pulse-live-tabs .nav-link").forEach((item) => item.classList.remove("active"));
      room.querySelectorAll(".pulse-live-side-panel .tab-pane").forEach((pane) => pane.classList.remove("show", "active"));
      button.classList.add("active");
      target.classList.add("show", "active");
    });
  });

  async function refreshLivePanels() {
    try {
      const response = await fetch(window.location.href, {
        headers: { "X-Requested-With": "XMLHttpRequest" },
        cache: "no-store",
      });
      if (!response.ok) return;
      const html = await response.text();
      const nextDocument = new DOMParser().parseFromString(html, "text/html");
      ["#live-chat .live-panel-scroll", "#live-prayer .live-panel-scroll", "#live-scripture .live-panel-scroll"].forEach((selector) => {
        const current = room.querySelector(selector);
        const next = nextDocument.querySelector(selector);
        if (current && next && current.innerHTML !== next.innerHTML) {
          current.innerHTML = next.innerHTML;
          current.scrollTop = current.scrollHeight;
        }
      });
    } catch (error) {
      // A missed refresh should not interrupt a live meeting.
    }
  }

  if (room.querySelector(".pulse-live-side-panel")) {
    window.setInterval(refreshLivePanels, 8000);
  }

  if (notes) {
    const key = `pulse-live-notes-${meetingId}`;
    notes.value = localStorage.getItem(key) || "";
    notes.addEventListener("input", () => localStorage.setItem(key, notes.value));
  }

  window.addEventListener("beforeunload", () => {
    stopTracks();
    if (streams.screen) streams.screen.getTracks().forEach((track) => track.stop());
    if (livekit.room) livekit.room.disconnect();
  });
})();
