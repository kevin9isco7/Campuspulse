import { initializeApp } from "https://www.gstatic.com/firebasejs/13.0.0/firebase-app.js";
import { getMessaging, getToken, onMessage, isSupported } from "https://www.gstatic.com/firebasejs/13.0.0/firebase-messaging.js";

(function () {
  var button = document.getElementById("enablePushNotifications");
  var status = document.getElementById("pushNotificationStatus");
  if (!button || !status) return;

  function csrfToken() {
    var match = document.cookie.match(/(?:^|; )csrftoken=([^;]*)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  async function registerToken(token, platform) {
    var response = await fetch("/app/push/register/", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
      body: JSON.stringify({ token: token, platform: platform })
    });
    var result = await response.json();
    if (!response.ok) throw new Error(result.message || "Could not save notification settings.");
    status.textContent = result.message;
  }

  window.CampusPulsePush = {
    registerNativeToken: function (token) {
      if (!token) return;
      registerToken(token, "android").catch(function (error) { status.textContent = error.message; });
    }
  };

  var nativeBridge = window.CampusPulseNative;
  if (nativeBridge && nativeBridge.getPushToken()) {
    window.CampusPulsePush.registerNativeToken(nativeBridge.getPushToken());
    status.textContent = "Notifications are enabled on this Android device.";
  }

  button.addEventListener("click", async function () {
    button.disabled = true;
    try {
      if (nativeBridge) {
        if (!nativeBridge.isPushConfigured()) {
          status.textContent = "Android push is waiting for Campus Pulse Firebase setup.";
        } else {
          nativeBridge.requestPushPermission();
          status.textContent = "Allow notifications in the Android prompt to finish setup.";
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
        status.textContent = (note.title || "Campus Pulse") + (note.body ? ": " + note.body : "");
      });
    } catch (error) {
      status.textContent = error.message || "Could not enable notifications on this device.";
    } finally {
      button.disabled = false;
    }
  });
}());
