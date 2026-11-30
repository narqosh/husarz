(() => {
  const current = "__REPORT_VERSION__";

  const stages = document.querySelector(".stages");
  const currentStage = stages.querySelector("[aria-current]");

  new ResizeObserver(() => {
    if (stages.scrollHeight <= stages.clientHeight) return;

    if (currentStage) {
      currentStage.scrollIntoView({ block: "nearest" });
    } else {
      stages.scrollTop = stages.scrollHeight;
    }
  }).observe(stages);

  const plan = document.getElementById("report-plan");
  if (plan) {
    plan.open = location.hash === "#plan";
    plan.addEventListener("toggle", () => {
      const url = new URL(location.href);
      url.hash = plan.open ? "plan" : "";
      history.replaceState(null, "", url);
    });
  }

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
