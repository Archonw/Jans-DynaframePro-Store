// "Where to show" picker for Jan's widget plugins (tools/plugin-vorlage/widget-layer/screens.js, 12.12.2026).
// Page: <div id="Screens" class="screens"></div>, load this file before the page's own script, then on every
// state: WidgetScreens.render(el("Screens"), state.screens, state.settings.Screens, langIndex, (v) => save({ Screens: v }));
//   (save() taking ONE object; if your page has save(name, value), pass (v) => save("Screens", v) instead.)
// Optional title: <span data-screens-title></span> next to the div (filled in the page language).
// state.screens comes from the plugin: [{id: "main"}, {id: "rf:0", name: "Kitchen TV", enabled: true}, ...].
"use strict";
window.WidgetScreens = (() => {
  const T = {
    title: ["Wo anzeigen", "Where to show", "Dónde mostrar"],
    main: ["Hauptbildschirm (dieser Rahmen)", "Main screen (this frame)", "Pantalla principal (este marco)"],
    off: ["ausgeschaltet", "switched off", "apagado"],
    none: ["Keine Remote Frames eingerichtet. Die gibt es in DynaFrame unter Remote Frames.",
      "No Remote Frames set up. You find them in DynaFrame under Remote Frames.",
      "No hay Remote Frames configurados. Están en DynaFrame, en Remote Frames."],
    hint: ["Jeder Remote Frame bekommt ein eigenes Overlay nur mit den Widgets, die du für ihn ankreuzt. Sein bisheriges Overlay kommt zurück, wenn kein Widget mehr darauf ist.",
      "Each Remote Frame gets its own overlay with only the widgets you tick for it. Its overlay from before comes back once no widget is left on it.",
      "Cada Remote Frame recibe su propio overlay solo con los widgets que marques para él. Su overlay anterior vuelve cuando ya no queda ningún widget."],
  };
  function render(box, screens, value, lang, onChange) {
    if (!box) return;
    const li = Math.max(0, Math.min(2, Number(lang) || 0));
    const title = box.parentElement && box.parentElement.querySelector("[data-screens-title]");
    if (title) title.textContent = T.title[li];
    const picked = String(value || "main").split(",").map((s) => s.trim()).filter(Boolean);
    const list = (screens && screens.length ? screens : [{ id: "main" }]);
    const sig = JSON.stringify([list, picked, li]);
    if (box.dataset.sig === sig || box.contains(document.activeElement)) return;
    box.dataset.sig = sig;
    box.textContent = "";
    for (const sc of list) {
      const label = document.createElement("label");
      label.className = "screen-choice";
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.value = sc.id;
      cb.checked = picked.includes(sc.id);
      const name = sc.id === "main" ? T.main[li] : `${sc.name || sc.id}${sc.enabled === false ? ` (${T.off[li]})` : ""}`;
      label.append(cb, document.createTextNode(" " + name));
      cb.addEventListener("change", () => {
        let next = [...box.querySelectorAll("input:checked")].map((i) => i.value);
        if (!next.length) { cb.checked = true; next = [cb.value]; }   // at least one screen
        onChange(next.join(","));
      });
      box.appendChild(label);
    }
    const note = document.createElement("small");
    note.className = "hint";
    note.textContent = list.length > 1 ? T.hint[li] : T.none[li];
    box.appendChild(note);
  }
  return { render };
})();
