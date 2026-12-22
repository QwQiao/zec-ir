// Paste-able contrast audit: run in a page's console (or via automation). Lists text below WCAG AA.
(() => {
  const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const [r, g, b] = m.slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const bgOf = (e) => { while (e) { const c = getComputedStyle(e).backgroundColor; const a = (c.match(/[\d.]+/g) || [])[3]; if (c !== "rgba(0, 0, 0, 0)" && (a === undefined || +a > 0.9)) return c; e = e.parentElement; } return "rgb(255, 255, 255)"; };
  const seen = {};
  document.querySelectorAll(".rv").forEach((e) => e.classList.add("in"));
  for (const el of document.querySelectorAll("body *")) {
    if (el.closest("svg")) continue; // SVG text is painted with fill, not color
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 1)) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || cs.display === "none" || el.closest("[hidden],[aria-hidden=true]") || +cs.opacity === 0) continue;
    const fg = cs.color, bg = bgOf(el), L1 = lum(fg), L2 = lum(bg), cr = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const size = parseFloat(cs.fontSize), need = size >= 24 || (+cs.fontWeight >= 700 && size >= 18.66) ? 3 : 4.5;
    if (cr < need) { const k = fg + " on " + bg; seen[k] = seen[k] || { cr: +cr.toFixed(2), n: 0, ex: (typeof el.className === "string" ? el.className : el.tagName) + ": " + el.textContent.trim().slice(0, 40) }; seen[k].n++; }
  }
  return seen;
})();
