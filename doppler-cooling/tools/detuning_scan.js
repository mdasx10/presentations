// Steady-state temperature against detuning: simulation vs Doppler theory.
// node tools/detuning_scan.js   (the numbers are copied into index.html, #best-detuning)
var mc = require('./molasses_mc.js');
[0.25, 0.5, 1, 2].forEach(function (dg) {
  var x = 2 * dg, Tth = mc.dopplerT(-dg);
  var beta_m = 314187.3 * 0.1 * 4 * x / Math.pow(1 + x * x, 2);   // velocity damping rate, 1/s (hbar k^2 s/m * 4x/(1+x^2)^2)
  var tEnd = 8 / beta_m;
  var res = mc.molasses({ N: 2000, s: 0.1, detGamma: -dg, sigma0: Math.sqrt(2 * mc.NA.kB * Tth / mc.NA.m), tEnd: tEnd, nSamples: 161, seed: 3 + dg * 10 });
  var late = 0, c = 0; for (var j = 80; j < 161; j++) { late += res.T[j]; c++; }
  console.log(JSON.stringify({ detGamma: dg, theory_uK: +(Tth * 1e6).toFixed(1), sim_uK: +(late / c * 1e6).toFixed(1), tEnd_us: +(tEnd * 1e6).toFixed(0) }));
});
