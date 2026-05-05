const CACHE_NAME = "event-portal-v2";
const ASSETS = [
  "/",
  "/login",
  "/static/css/style.css",
  "/static/js/app.js",
  "/static/js/sw-register.js",
  "/static/manifest.webmanifest",
  "/static/icons/portal-icon.svg",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
      )
    )
  );
});

self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});
