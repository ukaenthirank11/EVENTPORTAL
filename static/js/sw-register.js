if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/static/js/service-worker.js").catch(() => {
      // Registration failure can be ignored in local development.
    });
  });
}
