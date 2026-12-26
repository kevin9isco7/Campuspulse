import { initializeApp } from "https://www.gstatic.com/firebasejs/13.0.0/firebase-app.js";
import { getMessaging, getToken, onMessage, isSupported } from "https://www.gstatic.com/firebasejs/13.0.0/firebase-messaging.js";

(function () {
  var button = document.getElementById("enablePushNotifications");
  var profileStatus = document.getElementById("pushNotificationStatus");
  var promptStatus = document.getElementById("pushNotificationPromptStatus");
  if (!button && !promptStatus) return;

  function setStatus(message) {
    if (profileStatus) profileStatus.textContent = message;
    if (promptStatus) promptStatus.textContent = message;
  }

  function csrfToken() {
    var match = document.cookie.match(/(?:^|; )csrftoken=([^;]*)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function savePendingToken(token, platform) {
    try {
      localStorage.setItem("campusPulsePendingPushToken", JSON.stringify({ token: token, platform: platform }));
      return true;
    } catch (error) {
      return false;
    }
  }

  async function registerToken(token, platform) {
    var response = await fetch("/app/push/register/", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
      body: JSON.stringify({ token: token, platform: platform })
    });
    var result = await response.json();
    if (response.status === 401 && savePendingToken(token, platform)) {
      setStatus("Notifications are allowed. Sign in to connect them to your account.");
      window.dispatchEvent(new CustomEvent("campuspulsepushenabled"));
      return;
    }
    if (!response.ok) throw new Error(result.message || "Could not save notification settings.");
    try { localStorage.removeItem("campusPulsePendingPushToken"); } catch (error) { /* Registration still succeeded. */ }
    setStatus(result.message);
    window.dispatchEvent(new CustomEvent("campuspulsepushenabled"));
  }

  window.CampusPulsePush = {
    registerNativeToken: function (token) {
      if (!token) return;
      registerToken(token, "android").catch(function (error) { setStatus(error.message); });
    },
    permissionDenied: function () {
      setStatus("Notifications are off. You can allow them in your device settings or try again here.");
    },
    enable: enableNotifications
  };

  var nativeBridge = window.CampusPulseNative;
  var pendingToken = null;
  try { pendingToken = JSON.parse(localStorage.getItem("campusPulsePendingPushToken") || "null"); } catch (error) { /* Ignore invalid cached data. */ }
  if (nativeBridge && nativeBridge.getPushToken()) {
    var nativeToken = nativeBridge.getPushToken();
    window.CampusPulsePush.registerNativeToken(nativeToken);
    if (!pendingToken || pendingToken.token !== nativeToken) {
      setStatus("Notifications are enabled on this Android device.");
    }
  } else if (pendingToken && pendingToken.token && pendingToken.platform) {
    registerToken(pendingToken.token, pendingToken.platform).catch(function (error) { setStatus(error.message); });
  }

  async function enableNotifications() {
    if (button) button.disabled = true;
    try {
      if (nativeBridge) {
        if (!nativeBridge.isPushConfigured()) {
          setStatus("Notifications need the latest Campus Pulse app update. Please install the newest version and try again.");
        } else {
          nativeBridge.requestPushPermission();
          setStatus("Choose Allow in the Android prompt to finish setup.");
        }
        return;
      }

      var isAppleMobile = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
        (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
      var isInstalledApp = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
      if (isAppleMobile && !isInstalledApp) {
        throw new Error("On iPhone or iPad, add Campus Pulse to your Home Screen and open that app before enabling notifications.");
      }
      if (!("Notification" in window) || !("serviceWorker" in navigator)) {
        throw new Error("Notifications are not supported by this browser. On iPhone, add Campus Pulse to your Home Screen first.");
      }
      if (!window.CAMPUS_PULSE_FIREBASE_CONFIG || !window.CAMPUS_PULSE_FIREBASE_CONFIG.messagingSenderId || !window.CAMPUS_PULSE_FCM_VAPID_KEY) {
        throw new Error("Push notifications are waiting for Campus Pulse Firebase setup.");
      }
      var permission = Notification.permission;
      if (permission === "default") permission = await Notification.requestPermission();
      if (permission !== "granted") throw new Error("Notification permission was not granted. You can enable it in your device settings.");

      var supported = await isSupported();
      if (!supported) throw new Error("This browser cannot receive push notifications.");
      var registration = await navigator.serviceWorker.ready;
      var app = initializeApp(window.CAMPUS_PULSE_FIREBASE_CONFIG);
      var messaging = getMessaging(app);
      var token = await getToken(messaging, {
        vapidKey: window.CAMPUS_PULSE_FCM_VAPID_KEY,
        serviceWorkerRegistration: registration
      });
      if (!token) throw new Error("The browser did not return a notification token. Please try again.");
      await registerToken(token, "web");
      onMessage(messaging, function (payload) {
        var note = payload.notification || {};
        setStatus((note.title || "Campus Pulse") + (note.body ? ": " + note.body : ""));
      });
    } catch (error) {
      setStatus(error.message || "Could not enable notifications on this device.");
    } finally {
      if (button) button.disabled = false;
    }
  }

  if (button) button.addEventListener("click", enableNotifications);
  window.dispatchEvent(new Event("campuspulsepushready"));
}());
