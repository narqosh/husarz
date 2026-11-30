(() => {
  const current = "__REPORT_VERSION__";
  let pending = false;
  function check() {
    if (pending || document.hidden) return;
    pending = true;
    const signal = document.createElement("script");
    signal.src = "./report-version.js?t=" + Date.now();
    signal.onload = () => {
      signal.remove();
      pending = false;
      if (window.husarzReportVersion && window.husarzReportVersion !== current) {
        location.reload();
      }
    };
    signal.onerror = () => {
      signal.remove();
      pending = false;
    };
    document.head.append(signal);
  }
  setInterval(check, 2500);
  document.addEventListener("visibilitychange", check);
})();
