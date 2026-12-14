// Monte Carlo of 3D optical molasses for sodium: two-level atoms, six beams
// (+/- x, y, z), low intensity (no saturation), each beam detuned delta from the
// D2 resonance. Exact event-by-event (Gillespie) simulation: between scattering
// events velocity is constant; each event is one absorption from one beam
// (kick hbar k along that beam) followed by spontaneous emission in a random,
// isotropic direction (kick hbar k). Gravity and positions are ignored.
//
// Scattering rate from the beam travelling +x: (Gamma/2) s / (1 + (2(delta - k vx)/Gamma)^2),
// and from the beam travelling -x the same with delta + k vx.
var NA = {
  Gamma: 2 * Math.PI * 9.7946e6,   // 1/s, natural linewidth of the Na D2 line (Steck)
  lambda: 589.158e-9,              // m
  vr: 0.0294605,                   // m/s, recoil velocity hbar k / m
  m: 3.8175410e-26,                // kg
  kB: 1.380649e-23
};
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// opt: N atoms, s (saturation parameter per beam), detGamma (delta/Gamma, negative = red),
// sigma0 (initial rms velocity per axis, m/s), tEnd (s), nSamples, keep (atoms whose vx,vy are
// stored at each sample), trace: [ids] whose every event is recorded after traceFrom (s)
function molasses(opt) {
  var N = opt.N, k = 2 * Math.PI / NA.lambda, G = NA.Gamma, vr = NA.vr;
  var a = G / 2 * opt.s, kG = 2 * k / G, d2 = 2 * opt.detGamma;
  var nS = opt.nSamples, dtS = opt.tEnd / (nS - 1);
  var rnd = mulberry32(opt.seed || 7);
  var gauss = function () { var u = 1 - rnd(), v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  var keep = opt.keep || 0, path = new Float32Array(keep * nS * 2), msq = new Float64Array(nS);
  var trace = {}, traceFrom = opt.traceFrom || 0;
  (opt.trace || []).forEach(function (id) { trace[id] = []; });
  var r = new Float64Array(6), events = 0;
  for (var i = 0; i < N; i++) {
    var v = [opt.sigma0 * gauss(), opt.sigma0 * gauss(), opt.sigma0 * gauss()], t = 0, j = 0;
    var tr = trace[i];
    while (j < nS) {
      var R = 0;
      for (var ax = 0; ax < 3; ax++) {
        var x = kG * v[ax], p = d2 - x, q = d2 + x;
        r[2 * ax] = a / (1 + p * p); r[2 * ax + 1] = a / (1 + q * q); R += r[2 * ax] + r[2 * ax + 1];
      }
      var tn = t - Math.log(1 - rnd()) / R;
      while (j < nS && j * dtS <= tn) {
        msq[j] += v[0] * v[0] + v[1] * v[1] + v[2] * v[2];
        if (i < keep) { path[(i * nS + j) * 2] = v[0]; path[(i * nS + j) * 2 + 1] = v[1]; }
        j++;
      }
      if (j >= nS) break;
      t = tn; events++;
      var u = rnd() * R, c = 0, b;
      for (b = 0; b < 6; b++) { c += r[b]; if (u < c) break; }
      if (b > 5) b = 5;
      if (tr && t >= traceFrom && !tr.length) tr.push([traceFrom, v[0], v[1]]);   // velocity when tracing starts
      v[b >> 1] += (b & 1) ? -vr : vr;                       // absorption
      if (tr && t >= traceFrom) tr.push([t, v[0], v[1]]);
      var cz = 2 * rnd() - 1, ph = 2 * Math.PI * rnd(), sz = Math.sqrt(1 - cz * cz);
      v[0] += vr * sz * Math.cos(ph); v[1] += vr * sz * Math.sin(ph); v[2] += vr * cz;   // emission
      if (tr && t >= traceFrom) tr.push([t, v[0], v[1]]);
    }
  }
  var T = new Float64Array(nS);
  for (var j2 = 0; j2 < nS; j2++) T[j2] = NA.m * msq[j2] / N / 3 / NA.kB;   // per-axis kinetic temperature
  return { T: T, path: path, events: events, dt: dtS, trace: trace };
}
// Doppler theory, low intensity: kB T = (hbar Gamma / 4) (1 + x^2) / x, x = 2|delta|/Gamma
function dopplerT(detGamma) {
  var x = 2 * Math.abs(detGamma), hbar = 1.054571817e-34;
  return hbar * NA.Gamma / 4 * (1 + x * x) / x / NA.kB;
}
module.exports = { molasses: molasses, dopplerT: dopplerT, NA: NA };
