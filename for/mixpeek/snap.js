// Snap a video answer to whole shots. cuts: sorted cut times in seconds, with the start and end of the video.
// Keep every shot the answer covers by at least half. If there are none, take the shot at its midpoint.
(function (root) {
  function snap(tIn, tOut, cuts) {
    const shots = cuts.slice(1).map((b, i) => [cuts[i], b]).filter(([a, b]) => b > a);
    const keep = shots.filter(([a, b]) => (Math.min(b, tOut) - Math.max(a, tIn)) / (b - a) >= 0.5);
    if (keep.length) return [keep[0][0], keep[keep.length - 1][1]];
    const mid = (tIn + tOut) / 2, s = shots.find(([a, b]) => mid >= a && mid < b);
    return s ? s : [tIn, tOut];
  }
  const iou = (a, b) => { const i = Math.max(0, Math.min(a[1], b[1]) - Math.max(a[0], b[0])), u = a[1] - a[0] + b[1] - b[0] - i; return u > 0 ? i / u : 0; };
  const out = { snap, iou };
  if (typeof module !== 'undefined') module.exports = out; else root.Snap = out;
})(typeof window === 'undefined' ? globalThis : window);
