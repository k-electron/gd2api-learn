// Fits a diagram into the guide (index.html), which opens it in a frame as <name>.html?inline=1.
// Without that parameter this file does nothing.
if (new URLSearchParams(location.search).get("inline") === "1" && window.parent !== window) {
  const html = document.documentElement;
  const big = () => html.dataset.present === "true";
  const tell = (what) => parent.postMessage({ diagram: what }, "*");
  html.dataset.inline = "small";

  document.write(`<style>
    [data-inline] :is(.parent-back-bar, .page-feedback) { display: none !important; }

    [data-inline="big"] .diagram-container { touch-action: pinch-zoom; }  /* a finger moves a zoomed drawing */
    [data-inline="big"] #btn-present { width: auto; min-width: 44px; min-height: 44px; padding-inline: 12px; }
    [data-inline="big"] #present-label { display: inline !important; position: static; width: auto; height: auto; margin: 0 0 0 6px; clip: auto; clip-path: none; overflow: visible; font-size: 14px; }
    @media (max-width: 720px) {  /* room for the way back and for zoom */
      [data-inline="big"] :is(.preset-wrap, #btn-motion, #btn-route-probe, #btn-semantic-lens, #btn-diagram-guide) { display: none !important; }
    }

    [data-inline="small"] body { min-height: 0; padding: 0 !important; overflow: hidden; background: var(--bg); }
    [data-inline="small"] :is(.header, .cards, .diagram-nav, .rail-reveal, .reader-rail, .focus-chip,
      .toolbar > :not(.toolbar-group, .what), .toolbar-group > :not(#btn-present), #present-label, svg > rect[fill="url(#grid)"]) { display: none !important; }
    [data-inline="small"] :is(.container, .diagram-container) { width: 100% !important; max-width: none !important; min-height: 0 !important;
      margin: 0 !important; padding: 0 !important; border: 0 !important; border-radius: 0; box-shadow: none; background: none !important; }
    [data-inline="small"] :is(.container, .diagram-container)::before { display: none; }
    [data-inline="small"] .diagram-container > svg { display: block; width: 100% !important; min-width: 0; height: auto !important; }
    [data-inline="small"] .toolbar { position: fixed; inset: auto 0 0; display: flex; flex-wrap: nowrap; justify-content: space-between; align-items: center;
      width: 100%; max-width: none; height: 48px; margin: 0; padding: 0 4px 0 12px; }
    [data-inline="small"] #btn-present { display: flex; align-items: center; justify-content: center; width: 48px; height: 44px; }
    .what { font: 14px/1.2 system-ui, sans-serif; color: var(--text-muted); }
    [data-inline="big"] .what, html:not([data-inline]) .what { display: none; }
  </style>`);

  // The bar below the drawing says what the chosen box is connected to. Archify's own card would cover the drawing.
  const describe = (bar) => {
    say(bar);
    for (let size = 14; size >= 11; size--) {  // on a phone, a long list of names must still fit the bar
      bar.style.fontSize = `${size}px`;
      if (bar.offsetHeight <= 48) break;
    }
  };
  const say = (bar) => {
    const id = Archify.focus.active();
    const name = (key) => document.querySelector(`[data-node-id="${CSS.escape(key)}"]`)?.dataset.nodeLabel ?? key;
    const names = (keys) => [...new Set(keys)].map(name).join(", ");
    if (typeof id !== "string") {
      bar.textContent = `${matchMedia("(hover: hover)").matches ? "Click" : "Tap"} a box to see its connections`;
      return;
    }
    const lines = [...document.querySelectorAll("[data-edge-from][data-edge-to]")].map((e) => e.dataset);
    const from = lines.filter((e) => e.edgeTo === id).map((e) => e.edgeFrom);
    const to = lines.filter((e) => e.edgeFrom === id).map((e) => e.edgeTo);
    const tables = document.querySelector('[data-node-context="Entity"], [data-class-kind]');  // no flow, only links
    bar.textContent = `${name(id)}: ` + (tables ? `linked to ${names([...from, ...to])}`
      : [from.length && `from ${names(from)}`, to.length && `to ${names(to)}`].filter(Boolean).join("; "));
  };

  // Archify's button lays the diagram out for the whole window, but in a frame the window is the frame.
  // So the frame has to grow with it: in full screen, or, where a browser has none (iPhone), over the page.
  let overPage = false;
  const change = async () => {
    html.dataset.inline = big() ? "big" : "small";
    if (big()) {
      try {
        if (!document.fullscreenEnabled) throw 0;
        await html.requestFullscreen();
      } catch {
        overPage = big();
        if (overPage) tell("big");
      }
    } else if (overPage) {
      overPage = false;
      tell("small");
    } else if (document.fullscreenElement) document.exitFullscreen();
  };
  document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) Archify.presentation.exit(); });
  addEventListener("message", (e) => { if (e.source === parent && e.data === "close") Archify.presentation.exit(); });

  // Archify moves a zoomed drawing only when the finger starts beside a box. On a phone the boxes fill the screen,
  // so a finger that moves away from a box starts the same movement.
  let start = null;
  document.addEventListener("pointerdown", (e) => {
    if (e.isTrusted) start = big() && e.pointerType === "touch" && e.isPrimary && e.target.closest("[data-node-id], [data-relationship-hit-key]") ? e : null;
  }, true);
  document.addEventListener("pointermove", (e) => {
    if (!start || Math.hypot(e.clientX - start.clientX, e.clientY - start.clientY) < 8) return;
    const { clientX, clientY, pointerId, pointerType } = start;
    start = null;
    document.querySelector(".diagram-container").dispatchEvent(new PointerEvent("pointerdown", { clientX, clientY, pointerId, pointerType, bubbles: true }));
  }, true);
  for (const end of ["pointerup", "pointercancel"]) document.addEventListener(end, () => { start = null; }, true);

  // Archify's one-letter shortcuts belong to the big version. Keys that scroll or move on must keep working here.
  document.addEventListener("keydown", (e) => {
    if (!big() && !["Enter", " ", "Escape", "Tab"].includes(e.key)) e.stopImmediatePropagation();
  }, true);

  addEventListener("load", () => {
    if (!window.Archify?.presentation || !document.getElementById("archify-fonts")) return;  // the picture stays
    new MutationObserver(change).observe(html, { attributeFilter: ["data-present"] });
    const bar = document.createElement("span");
    bar.className = "what";
    bar.setAttribute("role", "status");
    document.querySelector(".toolbar").prepend(bar);
    describe(bar);
    new MutationObserver(() => describe(bar)).observe(document.querySelector(".diagram-container > svg"), { subtree: true, attributeFilter: ["aria-pressed"] });
    tell("ready");
  });
}
