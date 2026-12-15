/*
 * fig.js - shared canvas drawing for "Moving Pictures with Matrices".
 * Every figure is drawn live on a <canvas class="fig"> covering the 1920x1080
 * stage, from a few numbers per beat (Talk.beats in talk.js). Stage pixels
 * throughout; the backing store is 2x for a sharp projection.
 */
(function () {
  "use strict";

  var C = {
    ground: "#111111", ink: "#f2f0e9", muted: "#bdbbb5", dim: "#7d888f",
    rule: "#494946", faint: "#252928", grid: "#2c302f",
    gold: "#ffd54a", teal: "#86d8ca", red: "#ff8f87", pink: "#ef9fca",
    blue: "#a7b9ff", green: "#9fd89a"
  };
  var FONT = '"Fira Sans", system-ui, sans-serif';

  // The game objects, in game units (y up).
  // The 8-vertex mesh ship of the "application" slide and its 7 triangles.
  var MESH_V = { nose: [0, 3], cL: [-1, 1], cR: [1, 1], wL: [-3, -1], wR: [3, -1], ctr: [0, -1], tL: [-1, -2], tR: [1, -2] };
  var MESH_KEYS = ["nose", "cL", "cR", "wL", "wR", "ctr", "tL", "tR"];
  var MESH_T = [["nose", "cL", "cR"], ["cL", "cR", "ctr"], ["cL", "wL", "ctr"], ["cR", "ctr", "wR"],
                ["wL", "tL", "ctr"], ["wR", "ctr", "tR"], ["tL", "tR", "ctr"]];
  // The 3-corner ship P of the worked demonstration: A = nose, B = left wing, C = right wing.
  var P = [[0, 2], [-1, -1], [1, -1]];

  var clamp = function (t, a, b) { return Math.max(a == null ? 0 : a, Math.min(b == null ? 1 : b, t)); };
  var mix = function (a, b, t) { return a + (b - a) * t; };
  // Smoothstep of t over [a, b]: lets one beat parameter (0..1) drive several staggered moves.
  var ramp = function (t, a, b) { a = a || 0; b = b == null ? 1 : b; var u = clamp((t - a) / (b - a)); return u * u * (3 - 2 * u); };

  // Prepare the slide's canvas for a frame and return its context (stage px).
  function begin(canvas) {
    if (canvas.width !== 3840) { canvas.width = 3840; canvas.height = 2160; }
    var g = canvas.getContext("2d");
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, canvas.width, canvas.height);
    g.setTransform(2, 0, 0, 2, 0, 0);
    g.lineCap = "round"; g.lineJoin = "round";
    return g;
  }
  // Run f with extra opacity a (skipped when a <= 0).
  function alpha(g, a, f) { if (a <= 0) return; g.save(); g.globalAlpha *= clamp(a); f(); g.restore(); }
  function line(g, x1, y1, x2, y2, c, w, dash) {
    g.strokeStyle = c; g.lineWidth = w || 2; g.setLineDash(dash || []);
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.setLineDash([]);
  }
  function dot(g, x, y, r, c) { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
  // Ringed dot: ground-coloured centre, as for a mean or a picked point.
  function ring(g, x, y, r, c, w) { dot(g, x, y, r, c); dot(g, x, y, r - (w || 3), C.ground); }
  function arrow(g, x1, y1, x2, y2, c, w, head) {
    w = w || 4; head = head || 18;
    var a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1);
    if (L < 1) return;
    var hx = x2 - Math.cos(a) * head * .8, hy = y2 - Math.sin(a) * head * .8;
    line(g, x1, y1, hx, hy, c, w);
    g.fillStyle = c; g.beginPath(); g.moveTo(x2, y2);
    g.lineTo(x2 - head * Math.cos(a - .42), y2 - head * Math.sin(a - .42));
    g.lineTo(x2 - head * Math.cos(a + .42), y2 - head * Math.sin(a + .42));
    g.closePath(); g.fill();
  }
  // Text in Fira Sans. align: left|center|right; base: middle|alphabetic|top.
  function text(g, s, x, y, o) {
    o = o || {};
    g.font = (o.weight || 400) + " " + (o.size || 30) + "px " + FONT;
    g.fillStyle = o.color || C.ink; g.textAlign = o.align || "center"; g.textBaseline = o.base || "middle";
    if (o.rotate) { g.save(); g.translate(x, y); g.rotate(o.rotate); g.fillText(s, 0, 0); g.restore(); }
    else g.fillText(s, x, y);
  }
  function poly(g, pts, o) {
    o = o || {};
    g.beginPath(); pts.forEach(function (p, i) { if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }); g.closePath();
    if (o.fill) { g.fillStyle = o.fill; g.fill(); }
    if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.width || 3; g.setLineDash(o.dash || []); g.stroke(); g.setLineDash([]); }
  }

  // A plane: game units -> stage px. cx, cy = stage position of the origin; unit = px per game unit.
  function plane(cx, cy, unit) {
    return {
      cx: cx, cy: cy, unit: unit,
      at: function (x, y) { return [cx + x * unit, cy - y * unit]; },
      // Apply 2x2 matrix m = [a, b, c, d] (row-major) then translate by t = [tx, ty].
      map: function (m, t, x, y) {
        var X = m[0] * x + m[1] * y + (t ? t[0] : 0), Y = m[2] * x + m[3] * y + (t ? t[1] : 0);
        return [cx + X * unit, cy - Y * unit];
      }
    };
  }
  // Grid lines x = i, y = j over [x0, x1] x [y0, y1], pushed through matrix m (default identity).
  function grid(g, pl, x0, x1, y0, y1, o) {
    o = o || {}; var m = o.m || [1, 0, 0, 1], t = o.t;
    var col = o.color || C.grid, w = o.width || 1.5;
    for (var i = Math.ceil(x0); i <= x1; i++) {
      var a = pl.map(m, t, i, y0), b = pl.map(m, t, i, y1);
      line(g, a[0], a[1], b[0], b[1], i === 0 && o.axes ? (o.axisColor || C.rule) : col, i === 0 && o.axes ? w * 1.6 : w);
    }
    for (var j = Math.ceil(y0); j <= y1; j++) {
      var c = pl.map(m, t, x0, j), d = pl.map(m, t, x1, j);
      line(g, c[0], c[1], d[0], d[1], j === 0 && o.axes ? (o.axisColor || C.rule) : col, j === 0 && o.axes ? w * 1.6 : w);
    }
  }
  // Tick labels along the axes of an untransformed plane.
  function ticks(g, pl, x0, x1, y0, y1, o) {
    o = o || {}; var size = o.size || 26, col = o.color || C.dim, step = o.step || 1;
    for (var i = Math.ceil(x0 / step) * step; i <= x1; i += step) if (i) { var p = pl.at(i, 0); text(g, String(i).replace("-", "−"), p[0], p[1] + 26, { size: size, color: col }); }
    for (var j = Math.ceil(y0 / step) * step; j <= y1; j += step) if (j) { var q = pl.at(0, j); text(g, String(j).replace("-", "−"), q[0] - 16, q[1], { size: size, color: col, align: "right" }); }
  }

  // 2x2 matrix helpers (row-major [a, b, c, d]).
  var M2 = {
    I: [1, 0, 0, 1],
    mul: function (A, B) { return [A[0] * B[0] + A[1] * B[2], A[0] * B[1] + A[1] * B[3], A[2] * B[0] + A[3] * B[2], A[2] * B[1] + A[3] * B[3]]; },
    rot: function (th) { var c = Math.cos(th), s = Math.sin(th); return [c, -s, s, c]; },
    scale: function (k) { return [k, 0, 0, k]; },
    det: function (A) { return A[0] * A[3] - A[1] * A[2]; },
    lerp: function (A, B, t) { return A.map(function (v, i) { return v + (B[i] - v) * t; }); },
    apply: function (A, p) { return [A[0] * p[0] + A[1] * p[1], A[2] * p[0] + A[3] * p[1]]; }
  };

  // Number for display: -0 -> 0, a real minus sign, up to `dp` decimals with trailing zeros dropped.
  function num(v, dp) {
    dp = dp == null ? 2 : dp;
    var r = Math.round(v * Math.pow(10, dp)) / Math.pow(10, dp);
    if (Object.is(r, -0) || Math.abs(r) < 1e-9) r = 0;
    return String(r).replace("-", "−");
  }
  // Same, for TeX (plain hyphen minus is fine there).
  function tnum(v, dp) { return num(v, dp).replace("−", "-"); }
  // A KaTeX bmatrix from rows of strings or numbers.
  function bmatrix(rows, dp) {
    return "\\begin{bmatrix}" + rows.map(function (r) {
      return r.map(function (v) { return typeof v === "number" ? tnum(v, dp) : v; }).join("&");
    }).join("\\\\") + "\\end{bmatrix}";
  }
  // Render TeX into el, skipping the work when it has not changed (safe to call every frame).
  function tex(el, s) {
    if (!el || el._tex === s) return;
    el._tex = s;
    var macros = { "\\warm": "\\htmlClass{term-warm}{#1}", "\\cool": "\\htmlClass{term-cool}{#1}",
      "\\green": "\\htmlClass{term-green}{#1}", "\\rose": "\\htmlClass{term-rose}{#1}",
      "\\pink": "\\htmlClass{term-pink}{#1}", "\\blue": "\\htmlClass{term-blue}{#1}",
      "\\muted": "\\htmlClass{term-muted}{#1}" };
    try { katex.render(s, el, { displayMode: true, throwOnError: false, macros: macros, trust: function (c) { return c.command === "\\htmlClass" || c.command === "\\htmlData"; }, strict: "ignore" }); }
    catch (e) { el.textContent = s; }
  }
  // Set text only when it changed.
  function put(el, s) { if (el && el._txt !== s) { el._txt = s; el.textContent = s; } }

  window.Fig = {
    C: C, FONT: FONT, MESH_V: MESH_V, MESH_KEYS: MESH_KEYS, MESH_T: MESH_T, P: P,
    clamp: clamp, mix: mix, ramp: ramp, begin: begin, alpha: alpha, line: line, dot: dot, ring: ring,
    arrow: arrow, text: text, poly: poly, plane: plane, grid: grid, ticks: ticks, M2: M2,
    num: num, tnum: tnum, bmatrix: bmatrix, tex: tex, put: put
  };
})();
