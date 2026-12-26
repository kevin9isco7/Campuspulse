(function () {
  var prompt = document.getElementById("appPushPrompt");
  if (!prompt) return;

  var enableButton = document.getElementById("appPushPromptEnable");
  var laterButton = document.getElementById("appPushPromptLater");
  var status = document.getElementById("pushNotificationPromptStatus");
  var dismissedKey = "campusPulsePushPromptDismissed";

  function isInstalledApp() {
    return Boolean(window.CampusPulseNative) ||
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true;
  }

  function finishPrompt() {
    prompt.hidden = true;
    try { localStorage.setItem(dismissedKey, "1"); } catch (error) { /* The prompt can still close. */ }
  }

  function showPrompt() {
    if (!isInstalledApp()) return;
    try { if (localStorage.getItem(dismissedKey) === "1") return; } catch (error) { /* Keep prompting for this session. */ }

    if (window.CampusPulseNative && window.CampusPulseNative.getPushToken()) return;
    if (!window.CampusPulseNative && "Notification" in window && Notification.permission === "granted") {
      if (window.CampusPulsePush) window.CampusPulsePush.enable();
      return;
    }
    prompt.hidden = false;
  }

  enableButton.addEventListener("click", function () {
    enableButton.disabled = true;
    if (window.CampusPulsePush && window.CampusPulsePush.enable) {
      window.CampusPulsePush.enable();
    } else if (status) {
      status.textContent = "Notifications are still loading. Please try again in a moment.";
    }
    window.setTimeout(function () { enableButton.disabled = false; }, 1800);
  });

  laterButton.addEventListener("click", finishPrompt);
  window.addEventListener("campuspulsepushenabled", finishPrompt);

  if (window.CampusPulsePush) {
    window.setTimeout(showPrompt, 650);
  } else {
    window.addEventListener("campuspulsepushready", function () {
      window.setTimeout(showPrompt, 650);
    }, { once: true });
    window.setTimeout(showPrompt, 2500);
  }
}());
