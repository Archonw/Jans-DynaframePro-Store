// ==== year-in-review:start (tools/plugin-vorlage/year-in-review, nicht von Hand ändern) ====
const YIR_TEXT = /*YIR_TEXT*/{};
const YIR_WHAT = /*YIR_WHAT*/{};

function yirRender(state) {
  const box = document.getElementById("ShareYearInReview");
  if (!box) return;
  const code = String((typeof lang !== "undefined" && lang) || document.documentElement.lang || "en").slice(0, 2);
  const tx = YIR_TEXT[code] || YIR_TEXT.en;
  const what = YIR_WHAT[code] || YIR_WHAT.en || "";
  const info = (state && state.yearInReview) || {};
  for (const node of document.querySelectorAll("[data-yir]")) {
    const key = node.dataset.yir;
    let text = tx[key] || "";
    text = text.replace("{what}", what).replace("{folder}", info.folder || "~/yearinreview");
    node.textContent = text;
  }
  const on = Boolean(state?.settings?.ShareYearInReview ?? info.on);
  if ((state?.settings || "on" in info) && document.activeElement !== box) box.checked = on;
  const note = document.getElementById("yearInReviewNote");
  if (!note) return;
  let text = tx.off;
  if (on) {
    text = info.cards ? tx.on.replace("{cards}", info.cards).replace("{through}", info.through || "")
      : info.photos ? tx.onPhotos.replace("{photos}", Number(info.photos).toLocaleString(code)).replace("{through}", info.through || "")
      : tx.onEmpty;
    if (info.problem) text += " " + tx.problem.replace("{problem}", info.problem);
  }
  note.textContent = text;
  note.className = on ? (info.problem ? "status warn" : "status ok") : "status";
}

{
  const yirOriginalRender = render;
  // eslint-disable-next-line no-func-assign
  render = function (...args) {
    try {
      return yirOriginalRender.apply(this, args);
    } finally {
      try { yirRender(args[0]); } catch (_) { /* Seite läuft weiter */ }
    }
  };
  document.getElementById("ShareYearInReview")?.addEventListener("change", async (event) => {
    try {
      await fetch("./api/settings", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ShareYearInReview: event.target.checked }) });
    } catch (_) { /* nächster Stand zeigt es */ }
    try { const res = await fetch("./api/state", { cache: "no-store" }); if (res.ok) yirRender(await res.json()); } catch (_) { /* egal */ }
  });
  try { if (typeof current !== "undefined" && current) yirRender(current); } catch (_) { /* noch nicht geladen */ }
}
// ==== year-in-review:end ====
