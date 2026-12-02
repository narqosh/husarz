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

  for (const plan of document.querySelectorAll(".plan-history > .plan")) {
    const initialOpen = plan.open || location.hash === `#${plan.id}`;
    plan.open = history.state?.plans?.[plan.id] ?? initialOpen;
    plan.addEventListener("toggle", () => {
      const state = history.state || {};
      if (plan.open === (state.plans?.[plan.id] ?? initialOpen)) return;
      history.replaceState({ ...state, plans: { ...state.plans, [plan.id]: plan.open } }, "");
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

  const updatedTime = document.querySelector(".updated-time");
  if (!updatedTime || typeof Intl.RelativeTimeFormat !== "function") return;

  // A valid HTML language tag can be too specific for Intl, as with en-gb-oed.
  let locale;
  const language = document.documentElement.lang.split("-");
  while (language.length) {
    try {
      [locale] = Intl.getCanonicalLocales(language.join("-"));
      break;
    } catch (error) {
      if (!(error instanceof RangeError)) throw error;
      language.pop();
    }
  }
  const published = new Date(updatedTime.dateTime);
  const relativeTime = new Intl.RelativeTimeFormat(locale, { numeric: "always" });
  const now = new Intl.RelativeTimeFormat(locale, { numeric: "auto" }).format(0, "second");
  const units = [["day", 86400], ["hour", 3600], ["minute", 60], ["second", 1]];
  updatedTime.title = published.toLocaleString(relativeTime.resolvedOptions().locale);

  function updateAge() {
    if (document.hidden) return;
    const seconds = Math.max(0, Math.floor((Date.now() - published) / 1000));
    const [unit, size] = units.find(([, size]) => seconds >= size) || units[3];
    updatedTime.textContent = seconds ? relativeTime.format(-Math.floor(seconds / size), unit) : now;
  }
  updateAge();
  setInterval(updateAge, 2500);
  document.addEventListener("visibilitychange", updateAge);
})();
