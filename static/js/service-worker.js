// Keep page content live so website edits reach installed users immediately.
// This worker deliberately does not cache pages or assets.
self.addEventListener('install', function (event) {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener('activate', function (event) {
  event.waitUntil(self.clients.claim());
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
