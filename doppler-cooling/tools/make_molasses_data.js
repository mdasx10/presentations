// Writes scenes/data/molasses.json for the Molasses Manim scene.
// node tools/make_molasses_data.js
var mc = require('./molasses_mc.js'), fs = require('fs'), path = require('path');
var opt = { N: 1000, s: 0.1, detGamma: -0.5, sigma0: 0.8, tEnd: 310e-6, nSamples: 311,
            keep: 600, seed: 2026, trace: [345], traceFrom: 300e-6 };
var res = mc.molasses(opt);
var keep = [];
for (var i = 0; i < opt.keep; i++) {
  var row = [];
  for (var j = 0; j < opt.nSamples; j++) row.push([+(res.path[(i * opt.nSamples + j) * 2] * 100).toFixed(2), +(res.path[(i * opt.nSamples + j) * 2 + 1] * 100).toFixed(2)]);
  keep.push(row);
}
var traces = {};
Object.keys(res.trace).forEach(function (id) { traces[id] = res.trace[id].map(function (e) { return [+(e[0] * 1e6).toFixed(3), +(e[1] * 100).toFixed(3), +(e[2] * 100).toFixed(3)]; }); });
var late = 0, c = 0; for (var j = 150; j < opt.nSamples; j++) { late += res.T[j]; c++; }
var out = { note: 'velocities in cm/s, times in microseconds; see tools/molasses_mc.js', opt: opt,
            t_us: Array.from({ length: opt.nSamples }, function (_, j) { return +(j * res.dt * 1e6).toFixed(3); }),
            T_uK: Array.from(res.T, function (x) { return +(x * 1e6).toFixed(2); }),
            T_late_mean_uK: +(late / c * 1e6).toFixed(1), T_theory_uK: +(mc.dopplerT(-0.5) * 1e6).toFixed(1),
            events: res.events, dots: keep, traces: traces };
fs.writeFileSync(path.join(__dirname, '../scenes/data/molasses.json'), JSON.stringify(out));
console.log('events', res.events, 'T0', out.T_uK[0], 'late mean', out.T_late_mean_uK, 'theory', out.T_theory_uK,
            'trace lengths', Object.keys(traces).map(function (k) { return traces[k].length; }));
