// Hints under login cards: "enter this once in Connections" (tools/plugin-vorlage/connections).
// Markup in the card:  <p class="note hub-note" id="hubNote-musicassistant" hidden></p>
// After each state load: hubNotes(state)   (state.hub = {service: {state, text}} from dfr_connections.hint)
function hubNote(node, hint) {
  if (!node) return;
  const text = hint && hint.text ? hint.text : "";
  node.hidden = !text;
  node.textContent = text;
  node.classList.toggle("ok", !!hint && hint.state === "ok");
  node.classList.toggle("warn", !!hint && (hint.state === "pending" || hint.state === "denied"));
}
function hubNotes(state) {
  const hub = (state && state.hub) || {};
  for (const node of document.querySelectorAll(".hub-note[id^='hubNote-']")) {
    hubNote(node, hub[node.id.slice(8)]);
  }
}
// true when the plugin's login for service comes from Connections (use it next to own-field checks)
function hubOk(state, service) {
  return !!(state && state.hub && state.hub[service] && state.hub[service].state === "ok");
}
