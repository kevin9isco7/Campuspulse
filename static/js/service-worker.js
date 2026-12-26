// Keep page content live so website edits reach installed users immediately.
// This worker deliberately does not cache pages or assets.
self.addEventListener('install', function (event) {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener('activate', function (event) {
  event.waitUntil(self.clients.claim());
});

// Firebase displays notification payloads while the app is in the background.
// The config endpoint only exposes Firebase's public web settings and VAPID key.
try {
  importScripts('/app/push/firebase-config.js');
  var firebaseConfig = self.CAMPUS_PULSE_FIREBASE_CONFIG || {};
  if (firebaseConfig.messagingSenderId && firebaseConfig.appId) {
    importScripts('https://www.gstatic.com/firebasejs/13.0.0/firebase-app-compat.js');
    importScripts('https://www.gstatic.com/firebasejs/13.0.0/firebase-messaging-compat.js');
    firebase.initializeApp(firebaseConfig);
    firebase.messaging();
  }
} catch (error) {
  // Keep the website and offline fallback available before Firebase is configured.
}

self.addEventListener('notificationclick', function (event) {
  event.notification.close();
  var target = event.notification.data && event.notification.data.url || '/app/announcements/';
  if (target.charAt(0) === '/') target = self.location.origin + target;
  event.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (clients) {
    for (var i = 0; i < clients.length; i++) {
      if (clients[i].url.indexOf(self.location.origin) === 0 && 'focus' in clients[i]) {
        clients[i].navigate(target);
        return clients[i].focus();
      }
    }
    return self.clients.openWindow(target);
  }));
});

self.addEventListener('fetch', function (event) {
  var request = event.request;
  var url = new URL(request.url);

  if (request.method !== 'GET' || url.origin !== self.location.origin || request.mode !== 'navigate') {
    return;
  }

  if (/^\/(admin|dashboard|treasury|secretary|live)(\/|$)/.test(url.pathname)) {
    return;
  }

  event.respondWith(
    fetch(request, { cache: 'no-store' }).catch(function () {
      return new Response(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#101817"><title>Campus Pulse</title><body style="margin:0;background:#101817;color:#f8f4e8;font:18px system-ui;display:grid;min-height:100vh;place-items:center;text-align:center"><main><h1>Campus Pulse</h1><p>You are offline. Reconnect to see the latest updates.</p></main></body></html>',
        { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } }
      );
    })
  );
});
