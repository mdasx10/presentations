/* hubble.js - small helpers shared by the four Hubble-tension talks.
 * Canvas setup at 2x, theme colours read from lib/talk.css, a seeded RNG for
 * simulated (disclosed) data, and a font-ready redraw. */
(function () {
  "use strict";
  var C = getComputedStyle(document.documentElement);
  var col = function (v) { return C.getPropertyValue(v).trim(); };
  var HT = {
    FONT: "'Fira Sans', system-ui, sans-serif",
    col: col,
    c: function () {
      return { ink: col("--ink"), muted: col("--muted"), rule: col("--rule"), cool: col("--cool"), rose: col("--rose"),
               warm: col("--warm"), green: col("--green"), violet: col("--violet"), ground: col("--ground") };
    },
    prep: function (canvas) {
      var ctx = canvas.getContext("2d");
      ctx.setTransform(canvas.width / 1920, 0, 0, canvas.height / 1080, 0, 0);
      return ctx;
    },
    afterFonts: function (fn) { fn(); if (document.fonts) document.fonts.ready.then(fn); },
    rng: function (seed) {               // mulberry32
      var a = seed >>> 0;
      return function () {
        a = (a + 0x6D2B79F5) >>> 0; var t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    },
    gauss: function (r) { var u = Math.max(1e-12, r()), v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); },
    text: function (ctx, s, x, y, o) {
      o = o || {};
      ctx.font = (o.weight || "400") + " " + (o.size || 26) + "px " + HT.FONT;
      ctx.fillStyle = o.color || HT.c().muted; ctx.textAlign = o.align || "left"; ctx.textBaseline = o.base || "alphabetic";
      ctx.fillText(s, x, y);
    },
    line: function (ctx, x0, y0, x1, y1, color, w, dash) {
      ctx.strokeStyle = color; ctx.lineWidth = w || 2; ctx.setLineDash(dash || []);
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.setLineDash([]);
    }
  };
  window.HT = HT;
})();
