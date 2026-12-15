/*
 * talk.js - presenter engine for immersive science talks. No dependencies
 * besides the bundled KaTeX and (optionally) manim-steps.js. Works from file://.
 *
 * The talk is a deterministic sequence of presenter advances. Each
 * <section class="slide"> has steps 0..N; N comes from its stepped elements
 * (data-step / data-exit / data-dim-at), its Manim clips (data-steps-from) and
 * its hook (Talk.define). See references/runtime.md for the full markup.
 *
 * Keys (audience or presenter window):
 *   Right / Space / PageDown / Enter / L   advance    Left / PageUp / Backspace / K   reverse
 *   R  replay the current step         N  presenter window      Shift+N  notes overlay
 *   (N works with Caps Lock on. Where a second window can't open - a sandboxed viewer such as a
 *   claude.ai artifact, or a pop-up blocker - N shows the same presenter view beside the slide.)
 *   Home / End  first / last state     B or .  blank screen     F  fullscreen
 *   C  bright-room mode (more contrast for a washed-out projector; also ?bright)
 *   T  contents (slides grouped by data-module; Enter or click jumps, Esc closes)
 *
 * Deep links: the address bar shows #s3-2 (slide 3, step 2). Loading the page
 * with #s3-2, #s3, #<slide-id>, #<slide-id>-2 or the old #/3/2 opens that state.
 * Time budgets: data-minutes="2" on a slide gives the presenter window a slide
 * clock and an ahead/behind line against the planned schedule.
 *
 * Going forward (or back), text and equations fade in while settling a few px
 * into place and fade out the same way (data-enter="sweep" keeps the old
 * left-to-right write-on for a line where the sweep means something); a value marked as the same thing in two places flies from one to
 * the other (data-morph-src="k" -> data-morph="k", or \htmlData{morphsrc=k} /
 * \htmlData{morph=k} inside TeX); bars grow (data-enter="grow") and numbers
 * count up (data-count); a Manim clip with an intro plays it on entry, and a
 * figure with data-intro="continue" picks up exactly where the previous
 * slide's picture stopped, so the old picture is swapped out, not erased.
 * Jumps, the scrubber and reduced motion change state with no motion.
 */
(function () {
  "use strict";

  var reduceQuery = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  var params = new URLSearchParams(location.search);
  var isPresenter = params.has("presenter");

  var Talk = window.Talk = {
    hooks: {}, slides: [], cur: 0, step: 0, ready: false, isPresenter: isPresenter,
    get reducedMotion() { return !!(reduceQuery && reduceQuery.matches); }
  };

  var stage, scrubber, fill, blank, overlay, live, panel, contents;
  var clips = [];            // {slide, el, inst, from}
  var running = [];          // choreography in flight: {anim, cleanup, done}
  var sweeps = new Set();    // active slider demonstrations
  var listeners = [];
  var peers = [];            // other talk windows (presenter <-> audience)
  var startedAt = null;
  var spent = [], enteredAt = null, furthest = 0;   // seconds banked per slide; when the current visit began
  var inPage = false, panelTimer = null, toastEl = null, toastTimer = null, panelState = "";  // in-page presenter view

  /* ---------------------------------------------------------------- API */

  // Talk.define("slide-id", { steps, enter(ctx), update(ctx), leave(ctx), isSettled() })
  // ctx = { slide, step, prev, dir: "forward"|"back"|"jump"|"replay", reduced, entering }
  Talk.define = function (id, hook) { Talk.hooks[id] = hook; };
  Talk.on = function (fn) { listeners.push(fn); };

  Talk.next = function () {
    var n = stepsOf(Talk.cur);
    if (Talk.step < n) go(Talk.cur, Talk.step + 1, "forward");
    else if (Talk.cur < Talk.slides.length - 1) go(Talk.cur + 1, 0, "forward");
  };
  Talk.prev = function () {
    if (Talk.step > 0) go(Talk.cur, Talk.step - 1, "back");
    else if (Talk.cur > 0) go(Talk.cur - 1, stepsOf(Talk.cur - 1), "back");
  };
  Talk.replay = function () { go(Talk.cur, Talk.step, "replay"); };
  Talk.goTo = function (slide, step) {
    var si = typeof slide === "string" ? Talk.slides.findIndex(function (s) { return s.id === slide; }) : slide;
    go(Math.max(0, si), step || 0, "jump");
  };
  // The plain hash for a state ("#s3-2"), for links from other pages or a guide.
  // Hand-written links can use the slide id instead ("#fps-3"), which survives
  // inserting slides before it.
  Talk.hashFor = function (slide, step) {
    var si = typeof slide === "string" ? Talk.slides.findIndex(function (s) { return s.id === slide; }) : slide;
    return "#s" + (si + 1) + "-" + (step || 0);
  };
  // Each note of a slide split into its parts: { step, say: [html], next, understand: [html] }.
  // Lines starting "Next:" bridge to the following slide; "Understand it:" starts
  // the depth block the presenter reads rather than recites.
  Talk.notes = function (slide) {
    var s = typeof slide === "number" ? Talk.slides[slide] : slide, out = [];
    s.querySelectorAll(".notes").forEach(function (n) { out.push(noteParts(n)); });
    return out;
  };
  Talk.position =function () { return positionOf(Talk.cur, Talk.step); };
  Talk.total = function () { return totalAdvances(); };
  Talk.sequence = function () {
    var out = [];
    Talk.slides.forEach(function (s, i) {
      for (var k = 0; k <= stepsOf(i); k++) out.push({ slide: i, step: k, id: s.id, name: s.dataset.name || s.id });
    });
    return out;
  };

  // Resolves once nothing is moving: no CSS transition or animation running,
  // no Manim section playing, no slider demonstration, every hook settled.
  Talk.settled = function () {
    return new Promise(function (resolve) {
      var calm = 0;
      (function check() {
        var busy = sweeps.size > 0 || running.length > 0 ||
          clips.some(function (c) { return c.inst.playing >= 0 || c.inst.introPlaying; }) ||
          Object.keys(Talk.hooks).some(function (k) { var h = Talk.hooks[k]; return h.isSettled && h.isSettled() === false; }) ||
          (document.getAnimations && document.getAnimations().some(function (a) { return a.playState === "running"; }));
        calm = busy ? 0 : calm + 1;
        if (calm >= 3) resolve(); else requestAnimationFrame(check);
      })();
    });
  };

  // Demonstrate a slider once on entry: from -> pauseAt (hold) -> to, updating
  // the calculation through the input's normal "input" event. Any manual
  // touch takes over at once; navigation finishes it at its endpoint.
  Talk.sweep = function (input, o) {
    o = o || {};
    var from = o.from != null ? +o.from : +input.min, to = o.to != null ? +o.to : +input.max;
    var pauseAt = o.pauseAt != null ? +o.pauseAt : null;
    var dur = o.duration || 2600, hold = o.hold || 900;
    var set = function (v) { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
    if (Talk.reducedMotion) { set(to); return { cancel: function () {} }; }
    var seg1 = pauseAt == null ? 1 : Math.abs(pauseAt - from) / (Math.abs(pauseAt - from) + Math.abs(to - pauseAt) || 1);
    var t0 = performance.now(), raf = 0, done = false;
    var ease = function (u) { return u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; };
    var sw = {
      cancel: function (finish) {
        if (done) return; done = true; cancelAnimationFrame(raf); sweeps.delete(sw);
        input.removeEventListener("pointerdown", takeover); input.removeEventListener("keydown", takeover);
        if (finish) set(to);
      }
    };
    var takeover = function () { sw.cancel(false); };
    input.addEventListener("pointerdown", takeover); input.addEventListener("keydown", takeover);
    sweeps.add(sw);
    (function frame(now) {
      var t = now - t0, a1 = dur * seg1, v;
      if (pauseAt == null) v = from + (to - from) * ease(Math.min(1, t / dur));
      else if (t < a1) v = from + (pauseAt - from) * ease(t / a1);
      else if (t < a1 + hold) v = pauseAt;
      else v = pauseAt + (to - pauseAt) * ease(Math.min(1, (t - a1 - hold) / (dur - a1)));
      set(v);
      if (t >= dur + hold * (pauseAt == null ? 0 : 1)) { sw.cancel(false); set(to); return; }
      raf = requestAnimationFrame(frame);
    })(t0);
    return sw;
  };

  // Opacity for a point at a given depth (from Talk.project): nearer is brighter.
  // The manim skill's talkcam.depth_alpha is the same function, so a Manim clip
  // and the live canvas shade a point cloud identically.
  Talk.depthAlpha = function (depth, o) {
    o = o || {};
    var a0 = o.a0 != null ? o.a0 : 0.7, k = o.k != null ? o.k : 1.2, lo = o.min != null ? o.min : 0.25, hi = o.max != null ? o.max : 1;
    return Math.max(lo, Math.min(hi, a0 - k * depth));
  };

  // Parameter beats. Each step names target values for the slide's parameters
  // (a camera angle, a grid size, a highlighted index); draw(p, info) renders a
  // parameter set. Numbers animate from what is on screen, so an interrupted
  // move continues from where it stopped; other values switch when the move
  // starts. Arriving any other way (entering, reverse, jump, reduced motion)
  // draws the step's settled parameters directly. A beat may carry
  // demo: { key, seq: [..], duration } to sweep one parameter through a sequence
  // once after its move (navigation finishes it); it ends on the beat's value.
  // controls: [{ key, input }] binds range inputs both ways.
  Talk.beats = function (id, spec) {
    var beats = spec.beats && spec.beats.length ? spec.beats : [{}];
    var dur = spec.duration || 900, shown = null, step = 0, raf = 0, running = false;
    var controls = spec.controls || [];
    var ease = function (u) { return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
    var meta = { demo: 1, cue: 1 };
    function target(k) {
      var p = {}, b = spec.base || {}, key;
      for (key in b) p[key] = b[key];
      for (var i = 0; i <= Math.min(k, beats.length - 1); i++) for (key in beats[i]) if (!meta[key]) p[key] = beats[i][key];
      return p;
    }
    function render(p) {
      shown = p;
      controls.forEach(function (c) { if (c.input && p[c.key] != null && document.activeElement !== c.input) c.input.value = p[c.key]; });
      spec.draw(p, { step: step, slide: document.getElementById(id), beat: beats[Math.min(step, beats.length - 1)] });
    }
    function stop() { cancelAnimationFrame(raf); running = false; }
    function tween(to, done) {
      var from = shown || to, t0 = performance.now(), key, mid = {};
      for (key in to) mid[key] = (typeof to[key] === "number" && typeof from[key] === "number") ? from[key] : to[key];
      running = true;
      (function frame(now) {
        var u = Math.min(1, (now - t0) / dur), e = ease(u), p = {};
        for (key in to) p[key] = (typeof to[key] === "number" && typeof mid[key] === "number") ? mid[key] + (to[key] - mid[key]) * e : to[key];
        render(p);
        if (u < 1) raf = requestAnimationFrame(frame); else { running = false; if (done) done(); }
      })(t0);
    }
    function demo(d, settledP) {
      var seq = d.seq, n = seq.length, t0 = performance.now(), dd = d.duration || 3000, live = true;
      var sw = { owner: id, cancel: function (finish) { if (!live) return; live = false; cancelAnimationFrame(raf); sweeps.delete(sw); running = false; if (finish) render(settledP); } };
      sweeps.add(sw); running = true;
      controls.forEach(function (c) { if (c.key === d.key && c.input) c.input.addEventListener("pointerdown", function once() { c.input.removeEventListener("pointerdown", once); if (live) { live = false; cancelAnimationFrame(raf); sweeps.delete(sw); running = false; } }); });
      (function frame(now) {
        if (!live) return;
        var u = Math.min(1, (now - t0) / dd), x = u * (n - 1), i = Math.min(n - 2, Math.floor(x)), f = ease(x - i), p = {};
        for (var key in shown) p[key] = shown[key];
        p[d.key] = seq[i] + (seq[i + 1] - seq[i]) * f;
        if (d.round) p[d.key] = Math.round(p[d.key]);
        render(p);
        if (u < 1) raf = requestAnimationFrame(frame); else sw.cancel(true);
      })(t0);
    }
    function move(ctx) {
      stop(); step = ctx.step;
      var to = target(step), beat = beats[Math.min(step, beats.length - 1)];
      var animate = (ctx.dir === "forward" || ctx.dir === "replay") && !ctx.entering && !ctx.reduced;
      if (ctx.dir === "replay") shown = target(Math.max(0, step - 1));
      if (!animate) { render(to); return; }
      tween(to, beat.demo ? function () { demo(beat.demo, to); } : null);
    }
    function takeOver() { stop(); sweeps.forEach(function (sw) { if (sw.owner === id) sw.cancel(); }); }
    function setParam(key, v, c) {
      if (!shown || Talk.slides[Talk.cur].id !== id) return;
      if (c && c.min != null) v = Math.max(c.min, v);
      if (c && c.max != null) v = Math.min(c.max, v);
      var p = {}; for (var k in shown) p[k] = shown[k];
      p[key] = v; render(p);
    }
    controls.forEach(function (c) {
      if (c.input) c.input.addEventListener("input", function () { setParam(c.key, +c.input.value, c); });
      if (!c.drag && !c.wheel) return;
      // Direct manipulation: drag (or scroll) on the picture itself. Manual
      // changes are temporary: the next advance animates on from here, and
      // reverse, jumps and reloads land on the step's settled picture.
      var target = c.el || document.querySelector("#" + id + " canvas") || document.getElementById(id);
      target.style.touchAction = "none"; target.style.cursor = "grab";
      var last = null;
      if (c.drag) {
        target.addEventListener("pointerdown", function (e) {
          if (!shown || Talk.slides[Talk.cur].id !== id) return;
          takeOver(); last = [e.clientX, e.clientY]; target.setPointerCapture(e.pointerId); target.style.cursor = "grabbing";
        });
        target.addEventListener("pointermove", function (e) {
          if (!last) return;
          var k = 1920 / stage.getBoundingClientRect().width;     // screen px -> stage px
          var d = (c.drag === "y" ? e.clientY - last[1] : e.clientX - last[0]) * k;
          last = [e.clientX, e.clientY];
          setParam(c.key, shown[c.key] + d * (c.per || 0.01), c);
        });
        var end = function () { last = null; target.style.cursor = "grab"; };
        target.addEventListener("pointerup", end); target.addEventListener("pointercancel", end);
      }
      if (c.wheel) target.addEventListener("wheel", function (e) {
        if (!shown || Talk.slides[Talk.cur].id !== id) return;
        e.preventDefault(); takeOver(); setParam(c.key, shown[c.key] * Math.exp(-e.deltaY * (c.per || 0.001)), c);
      }, { passive: false });
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (shown) render(shown); });
    Talk.define(id, { steps: beats.length - 1, enter: move, update: move, leave: stop,
      isSettled: function () { return !running; } });
    return { redraw: function () { if (shown) render(shown); }, params: function () { return shown; }, target: target };
  };

  // Project a z-up world point for a camera {yaw, pitch, dist, scale, cx, cy}.
  // Returns [x, y, depth] in stage pixels; draw far points first (sort by depth, descending).
  Talk.project = function (pt, cam) {
    var cy = Math.cos(cam.yaw || 0), sy = Math.sin(cam.yaw || 0), cp = Math.cos(cam.pitch || 0), sp = Math.sin(cam.pitch || 0);
    var x = pt[0] * cy - pt[1] * sy, y = pt[0] * sy + pt[1] * cy, z = pt[2];
    var depth = y * cp + z * sp, up = z * cp - y * sp, dist = cam.dist || 6, f = dist / (dist + depth);
    return [(cam.cx || 960) + (cam.scale || 300) * f * x, (cam.cy || 540) - (cam.scale || 300) * f * up, depth];
  };

  /* -------------------------------------------------------------- setup */

  function init() {
    stage = document.getElementById("stage");
    Talk.slides = Array.prototype.slice.call(stage.querySelectorAll(":scope > section.slide"));
    Talk.slides.forEach(function (s, i) {
      if (!s.id) s.id = slug(s.dataset.name || "slide-" + (i + 1));
      s.setAttribute("aria-label", s.dataset.name || s.id);
    });
    renderTex(document);
    Talk.slides.forEach(function (sl) { sl._units = collectUnits(sl, []); });
    if (window.ManimSteps) {
      Talk.slides.forEach(function (s) {
        s.querySelectorAll("[data-manim-clip]").forEach(function (el) {
          clips.push({ slide: s, el: el, inst: ManimSteps.mount(el), from: +(el.dataset.stepsFrom || 1) });
        });
      });
    }
    buildChrome();
    window.addEventListener("resize", fit); fit();
    document.addEventListener("keydown", onKey);
    window.addEventListener("message", onMessage);
    var bright = params.has("bright");
    try { bright = bright || sessionStorage.getItem("talk-bright") === "1"; } catch (e) {}
    if (bright) document.body.classList.add("bright");
    if (isPresenter && window.opener) { peers.push(window.opener); post({ talk: "hello" }); }
    window.addEventListener("hashchange", function () { var h = parseHash(); if (h) go(h[0], h[1], "jump"); });
    var h = parseHash() || [0, 0];
    Talk.slides.forEach(function (s, i) { s.classList.add(i < h[0] ? "before" : i > h[0] ? "after" : "current"); });
    Talk.ready = true;
    go(h[0], h[1], "jump", { initial: true });
  }

  function renderTex(root) {
    if (!window.katex) return;
    var macros = {
      "\\warm": "\\htmlClass{term-warm}{#1}", "\\cool": "\\htmlClass{term-cool}{#1}",
      "\\green": "\\htmlClass{term-green}{#1}", "\\rose": "\\htmlClass{term-rose}{#1}",
      "\\violet": "\\htmlClass{term-violet}{#1}", "\\muted": "\\htmlClass{term-muted}{#1}",
      "\\pink": "\\htmlClass{term-pink}{#1}", "\\blue": "\\htmlClass{term-blue}{#1}"
    };
    root.querySelectorAll("[data-tex]").forEach(function (el) {
      try {
        katex.render(el.getAttribute("data-tex"), el, {
          displayMode: !el.hasAttribute("data-inline"), throwOnError: true, macros: Object.assign({}, macros),
          trust: function (c) { return c.command === "\\htmlClass" || c.command === "\\htmlData"; }, strict: "ignore", output: "htmlAndMathml"
        });
      } catch (e) {
        el.textContent = el.getAttribute("data-tex");
        el.style.color = "#ff6b6b";
        console.error("KaTeX error in", el, e.message);
      }
    });
  }

  function buildChrome() {
    scrubber = el("div", { id: "scrubber", role: "slider", tabindex: "0", "aria-label": "Talk position",
      "aria-valuemin": "0" }, stage);
    fill = el("div", { "class": "fill" }, scrubber);
    // Small chevrons at the bottom right, as in a projected lecture deck.
    var chev = el("nav", { id: "chevrons", "aria-label": "Talk navigation" }, stage);
    [["Previous", "M15 5l-7 7 7 7", function () { Talk.prev(); }],
     ["Next", "M9 5l7 7-7 7", function () { Talk.next(); }]].forEach(function (d) {
      var b = el("button", { type: "button", "aria-label": d[0], title: d[0] }, chev);
      b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + d[1] + '"/></svg>';
      b.addEventListener("click", function (e) { e.stopPropagation(); d[2](); b.blur(); });
    });
    blank = el("div", { id: "blank" }, stage);
    overlay = el("div", { id: "notes-overlay", "aria-hidden": "true" }, stage);
    live = el("div", { "class": "sr-only", "aria-live": "polite" }, document.body);
    var dragging = false;
    var seek = function (e) {
      var r = scrubber.getBoundingClientRect();
      var f = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      var p = positionToState(Math.round(f * totalAdvances()));
      go(p[0], p[1], "jump");
    };
    scrubber.addEventListener("pointerdown", function (e) { dragging = true; scrubber.setPointerCapture(e.pointerId); seek(e); });
    scrubber.addEventListener("pointermove", function (e) { if (dragging) seek(e); });
    scrubber.addEventListener("pointerup", function () { dragging = false; });
    if (isPresenter) {
      document.body.classList.add("presenter");
      panel = el("div", { id: "presenter-panel" }, document.body);
      setInterval(updatePanel, 1000);
    }
  }

  function fit() {
    var box = (isPresenter || inPage) ? { w: innerWidth * 0.66, h: innerHeight } : { w: innerWidth, h: innerHeight };
    var s = Math.min(box.w / 1920, box.h / 1080);
    stage.style.transform = "scale(" + s + ")";
    stage.style.left = Math.round((box.w - 1920 * s) / 2) + "px";
    stage.style.top = Math.round((box.h - 1080 * s) / 2) + "px";
  }

  /* --------------------------------------------------------- navigation */

  function stepsOf(i) {
    var s = Talk.slides[i];
    if (s._steps != null) return s._steps;
    var n = 0;
    s.querySelectorAll("[data-step],[data-exit],[data-dim-at]").forEach(function (e) {
      ["step", "exit", "dimAt"].forEach(function (k) { if (e.dataset[k]) n = Math.max(n, +e.dataset[k]); });
    });
    clips.forEach(function (c) { if (c.slide === s) n = Math.max(n, c.from + c.inst.steps - 1); });
    var h = Talk.hooks[s.id];
    if (h && h.steps) n = Math.max(n, h.steps);
    return (s._steps = n);
  }
  function totalAdvances() {
    var t = 0;
    for (var i = 0; i < Talk.slides.length; i++) t += stepsOf(i) + 1;
    return t - 1;
  }
  function positionOf(si, st) {
    var p = 0;
    for (var i = 0; i < si; i++) p += stepsOf(i) + 1;
    return p + st;
  }
  function positionToState(p) {
    for (var i = 0; i < Talk.slides.length; i++) {
      var n = stepsOf(i) + 1;
      if (p < n) return [i, p];
      p -= n;
    }
    var last = Talk.slides.length - 1;
    return [last, stepsOf(last)];
  }

  function go(si, st, how, opt) {
    opt = opt || {};
    si = Math.max(0, Math.min(Talk.slides.length - 1, si | 0));
    st = Math.max(0, Math.min(stepsOf(si), st | 0));
    if (!opt.initial) {                                    // the clock starts on the first advance
      var now = Date.now();
      if (startedAt === null) { startedAt = now; enteredAt = now; }
      else if (si !== Talk.cur) { spent[Talk.cur] = (spent[Talk.cur] || 0) + (now - enteredAt) / 1000; enteredAt = now; }
      furthest = Math.max(furthest, si);
    }
    settleAll();                                           // finish any motion still running
    sweeps.forEach(function (sw) { sw.cancel(true); });   // navigation finishes demonstrations
    var prevSlide = Talk.cur, prevStep = Talk.step, entering = opt.initial || si !== prevSlide;
    var reduced = Talk.reducedMotion;
    var oldS = Talk.slides[prevSlide], s = Talk.slides[si];
    var animate = !opt.initial && !reduced && how !== "jump" &&
      s.dataset.transition !== "cut" && !(entering && oldS.dataset.transition === "cut");

    // what was on screen before this move
    var before = new Map();
    if (animate) {
      if (entering) oldS._units.forEach(function (u) { before.set(u, visibleIn(u, oldS)); });
      else if (how === "replay") {
        applyFragments(s, st - 1);
        s._units.forEach(function (u) { before.set(u, st > 0 && visibleIn(u, s)); });
      } else s._units.forEach(function (u) { before.set(u, visibleIn(u, s)); });
    }

    if (entering && !opt.initial) {
      var oldHook = Talk.hooks[oldS.id];
      if (oldHook && oldHook.leave) oldHook.leave({ slide: oldS, dir: how, reduced: reduced });
      clips.forEach(function (c) { if (c.slide === oldS) c.inst.stop(); });
    }
    var instant = !animate;
    if (instant) s.classList.add("no-anim");
    applyFragments(s, st);
    var intros = applyClips(s, st, how, entering);
    if (instant) { void s.offsetWidth; s.classList.remove("no-anim"); }

    if (entering) {
      Talk.slides.forEach(function (x, i) {
        x.classList.toggle("current", i === si);
        x.classList.toggle("before", i < si);
        x.classList.toggle("after", i > si);
        if (i === si) { x.removeAttribute("aria-hidden"); x.inert = false; }
        else { x.setAttribute("aria-hidden", "true"); x.inert = true; }
      });
      live.textContent = s.dataset.name || s.id;
    }
    // Chrome can keep a stale "hidden" on a unit that faded out (with its slide, or
    // by data-exit) after it should show again; touching a custom property makes
    // it recompute.
    s._units.forEach(function (u) { u.style.setProperty("--seen", String((+u.style.getPropertyValue("--seen") || 0) + 1)); });
    if (animate) choreograph({ from: oldS, to: s, entering: entering, how: how, before: before, intros: intros });

    Talk.cur = si; Talk.step = st;
    var hook = Talk.hooks[s.id];
    var ctx = { slide: s, step: st, prev: entering ? null : prevStep, dir: how, reduced: reduced, entering: entering };
    if (hook) {
      if (entering && hook.enter) hook.enter(ctx);
      else if (hook.update) hook.update(ctx);
    }
    sync();
    if (!opt.remote && !opt.initial) post({ talk: "go", si: si, st: st, how: how });
    listeners.forEach(function (fn) { fn({ slide: si, step: st, how: how }); });
  }

  function applyFragments(s, st) {
    s.querySelectorAll("[data-step]").forEach(function (e) { e.classList.toggle("shown", st >= +e.dataset.step); });
    s.querySelectorAll("[data-exit]").forEach(function (e) { e.classList.toggle("exited", st >= +e.dataset.exit); });
    s.querySelectorAll("[data-dim-at]").forEach(function (e) { e.classList.toggle("dimmed", st >= +e.dataset.dimAt); });
  }

  // Returns the figures whose intro started playing (they are not written on).
  function applyClips(s, st, how, entering) {
    var intros = [];
    clips.forEach(function (c) {
      if (c.slide !== s) return;
      var clip = c.inst;
      var want = Math.max(0, Math.min(clip.steps, st - c.from + 1));
      var shown = clip.playing >= 0 ? clip.playing + 1 : clip.state;   // where the clip is heading
      if (want === 0 && ((entering && how === "forward") || (how === "replay" && st === 0))) {
        if (clip.playIntro()) { intros.push(c.el); return; }
      }
      if (how === "replay") {
        if (want > 0 && want === shown && st - c.from + 1 === want) clip.replay();
        return;
      }
      if (!entering && how === "forward" && want === shown + 1) clip.forward();
      else if (want !== shown || clip.playing >= 0 || clip.introPlaying) clip.show(want);
    });
    return intros;
  }

  /* -------------------------------------------------------- choreography */

  // A unit is the smallest thing that is written on as a whole: an equation,
  // a line of text, a box, a bar, a figure. Containers are walked into.
  function isUnit(el) {
    if (el.matches(".eq, .manim-clip, figure, img, svg, video, canvas, h1, h2, h3, [data-enter], [data-unit]")) return true;
    var cs = getComputedStyle(el);
    if (parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0) return true;
    if (cs.backgroundColor !== "rgba(0, 0, 0, 0)" && cs.backgroundColor !== "transparent") return true;
    if (!el.children.length) return true;
    for (var n = el.firstChild; n; n = n.nextSibling) if (n.nodeType === 3 && n.textContent.trim()) return true;
    return Array.prototype.every.call(el.children, function (k) {
      return k.tagName === "BR" || getComputedStyle(k).display.indexOf("inline") === 0;
    });
  }
  function collectUnits(root, out) {
    Array.prototype.forEach.call(root.children, function (el) {
      if (el.matches(".notes, script, style, template")) return;
      if (isUnit(el)) out.push(el); else collectUnits(el, out);
    });
    return out;
  }
  // Is the unit shown in its slide's current state (ignoring which slide is current)?
  function visibleIn(u, slide) {
    for (var n = u; n && n !== slide; n = n.parentElement) {
      if (n.hasAttribute("data-step") && !n.classList.contains("shown")) return false;
      if (n.classList.contains("exited")) return false;
    }
    return true;
  }

  var scale = function () { return stage.getBoundingClientRect().width / 1920 || 1; };
  function stageRect(el, k) {
    var r = el.getBoundingClientRect(), b = stage.getBoundingClientRect();
    k = k || scale();
    return { x: (r.left - b.left) / k, y: (r.top - b.top) / k, w: r.width / k, h: r.height / k };
  }

  function track(anim, cleanup) {
    var r = { anim: anim, cleanup: cleanup, done: false };
    running.push(r);
    anim.onfinish = function () { finish(r); };
    return r;
  }
  function finish(r) {
    if (r.done) return;
    r.done = true;
    var i = running.indexOf(r);
    if (i >= 0) running.splice(i, 1);
    // Drop any held end state first (erase holds "gone" until here), then restore
    // inline styles: in the other order Chrome can keep a stale inherited
    // visibility on a faded element after its slide comes back.
    try { r.anim.cancel(); } catch (e) {}
    if (r.cleanup) r.cleanup();
  }
  function settleAll() {
    running.slice().forEach(function (r) { try { r.anim.cancel(); } catch (e) {} finish(r); });
  }

  var EASE = "cubic-bezier(.3, .1, .25, 1)";
  function sweepMask(el, w) {
    var band = Math.max(16, Math.min(90, w * 0.12));
    var img = "linear-gradient(90deg, #000 " + w + "px, transparent " + (w + 2 * band) + "px)";
    var size = (2 * w + 2 * band) + "px 100%";
    el.style.webkitMaskImage = el.style.maskImage = img;
    el.style.webkitMaskSize = el.style.maskSize = size;
    el.style.webkitMaskRepeat = el.style.maskRepeat = "no-repeat";
    return -(w + 2 * band) + "px 0px";
  }
  function clearMask(el) {
    ["webkitMaskImage", "maskImage", "webkitMaskSize", "maskSize", "webkitMaskRepeat", "maskRepeat"]
      .forEach(function (p) { el.style[p] = ""; });
  }
  function writeDur(w, fast) { return Math.max(300, Math.min(850, 240 + w * 0.35)) * fast; }

  // Bring a unit in. Default: a plain fade while it settles a few px into place.
  // data-enter="grow" scales a bar out from its left end; data-enter="sweep" keeps
  // the old left-to-right write-on for the rare line where the sweep itself means something.
  function write(el, o) {
    var w = Math.max(1, el.offsetWidth), mode = el.dataset.enter;
    if (mode === "grow") {
      el.style.transformOrigin = "0 50%";
      track(el.animate([{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }],
        { duration: 900 * o.fast, delay: o.delay, easing: "cubic-bezier(.2, .7, .2, 1)", fill: "backwards" }),
        function () { el.style.transformOrigin = ""; });
      return o.delay + 900 * o.fast;
    }
    var dur, from, to;
    if (mode === "sweep") {
      dur = o.dur || writeDur(w, o.fast);
      from = { transform: "translate(" + o.dx + "px, " + o.dy + "px)" };
      from.webkitMaskPosition = from.maskPosition = sweepMask(el, w);
      to = { transform: "translate(0, 0)", webkitMaskPosition: "0px 0px", maskPosition: "0px 0px" };
    } else {
      dur = o.dur || 520 * o.fast;
      from = { opacity: 0, transform: "translate(" + o.dx * 0.5 + "px, " + o.dy * 0.6 + "px)" };
      to = { opacity: 1, transform: "translate(0, 0)" };
    }
    track(el.animate([from, to], { duration: dur, delay: o.delay, easing: EASE, fill: "backwards" }),
      function () { clearMask(el); });
    el.querySelectorAll("[data-count]").forEach(function (n) { countUp(n, o.delay, Math.max(dur, 900 * o.fast)); });
    if (el.hasAttribute("data-count")) countUp(el, o.delay, Math.max(dur, 900 * o.fast));
    return o.delay + dur;
  }

  // Take a unit away: the reverse of how it came in (a fade by default).
  function erase(el, o) {
    var w = Math.max(1, el.offsetWidth), dur = Math.max(220, Math.min(420, 180 + w * 0.12)) * o.fast, mode = el.dataset.enter;
    el.style.visibility = "visible";                  // keep it on screen until it is gone
    var cleanup = function () { el.style.visibility = ""; el.style.transformOrigin = ""; clearMask(el); };
    if (mode === "grow") {
      el.style.transformOrigin = "0 50%";
      track(el.animate([{ transform: "scaleX(1)" }, { transform: "scaleX(0)" }],
        { duration: dur, delay: o.delay, easing: EASE, fill: "forwards" }), cleanup);
      return;
    }
    var from, to;
    if (mode === "sweep") {
      from = { transform: "translate(0, 0)", webkitMaskPosition: "0px 0px", maskPosition: "0px 0px" };
      to = { transform: "translate(" + o.dx + "px, " + o.dy + "px)" };
      to.webkitMaskPosition = to.maskPosition = sweepMask(el, w);
    } else {
      from = { opacity: 1, transform: "translate(0, 0)" };
      to = { opacity: 0, transform: "translate(" + o.dx * 0.5 + "px, " + o.dy * 0.6 + "px)" };
    }
    track(el.animate([from, to], { duration: dur, delay: o.delay, easing: EASE, fill: "forwards" }), cleanup);
  }

  // Keep a unit of the slide being left on screen, unchanged, for dur ms.
  function hold(el, dur) {
    el.style.visibility = "visible";
    track(el.animate([{ opacity: 1 }, { opacity: 1 }], { duration: dur, fill: "forwards" }),
      function () { el.style.visibility = ""; });
  }

  // Count a number up from 0 while its line is written.
  function countUp(n, delay, dur) {
    var text = n.dataset.countText || (n.dataset.countText = n.textContent);
    var target = parseFloat(text.replace(/[^0-9.\-]/g, "")) || 0;
    var grouped = /,/.test(text), deci = (text.split(".")[1] || "").replace(/[^0-9]/g, "").length;
    var fmt = function (v) {
      var s = v.toFixed(deci);
      return grouped ? s.replace(/\B(?=(\d{3})+(?!\d))/g, ",") : s;
    };
    // a timer that is not on the number itself, so the number's own style is never animated
    var anim = document.createElement("i").animate([{ opacity: 1 }, { opacity: 1 }], { duration: dur, delay: delay });
    var raf = 0;
    (function tick() {
      var t = anim.currentTime == null ? 0 : Math.max(0, anim.currentTime - delay) / dur;
      var e = 1 - Math.pow(1 - Math.min(1, t), 3);
      n.textContent = fmt(target * e);
      if (t < 1 && anim.playState !== "finished" && anim.playState !== "idle") raf = requestAnimationFrame(tick);
    })();
    track(anim, function () { cancelAnimationFrame(raf); n.textContent = text; });
  }

  // A value flies from one place to another: a copy of the source travels to
  // the target (scaling and recolouring on the way); the target appears as it lands.
  function planFlight(src, dst, k) {
    var sr = stageRect(src, k), tr = stageRect(dst, k);
    if (!sr.w || !tr.w) return null;
    var g = document.createElement("div");
    g.className = "morph-ghost";
    g.setAttribute("aria-hidden", "true");
    var clone = src.cloneNode(true);
    clone.removeAttribute("data-morph-src"); clone.removeAttribute("data-morphsrc");
    clone.style.visibility = "";             // follow the ghost (hidden until its flight starts)
    var holder = clone;
    if (src.closest(".katex")) {
      holder = document.createElement("span");
      holder.className = "katex";
      holder.style.fontSize = getComputedStyle(src.parentElement).fontSize;
      holder.appendChild(clone);
    } else g.style.font = getComputedStyle(src).font;
    g.appendChild(holder);
    g.style.left = sr.x + "px"; g.style.top = sr.y + "px";
    g.style.visibility = "hidden";
    stage.appendChild(g);
    // Line the copy's centre up with the source's; it scales about that centre.
    var cr = stageRect(clone, k);
    var gx = sr.x + (sr.x + sr.w / 2) - (cr.x + cr.w / 2), gy = sr.y + (sr.y + sr.h / 2) - (cr.y + cr.h / 2);
    g.style.left = gx + "px"; g.style.top = gy + "px";
    g.style.transformOrigin = (cr.x - sr.x + cr.w / 2) + "px " + (cr.y - sr.y + cr.h / 2) + "px";
    var f = sr.h > 4 && tr.h > 4 ? tr.h / sr.h : tr.w / sr.w;
    return { g: g, src: src, dst: dst, f: f,
      dx: (tr.x + tr.w / 2) - (sr.x + sr.w / 2), dy: (tr.y + tr.h / 2) - (sr.y + sr.h / 2),
      c0: getComputedStyle(src).color, c1: getComputedStyle(dst).color };
  }
  function fly(p, delay, dur, hideSrc) {
    var g = p.g;
    p.dst.style.visibility = "hidden";
    if (hideSrc) p.src.style.visibility = "hidden";
    var anim = g.animate([
      { transform: "translate(0px, 0px) scale(1)", color: p.c0, visibility: "visible" },
      { transform: "translate(" + p.dx + "px, " + p.dy + "px) scale(" + p.f + ")", color: p.c1, visibility: "visible" }
    ], { duration: dur, delay: delay, easing: "cubic-bezier(.45, 0, .2, 1)" });
    track(anim, function () {
      g.remove();
      p.dst.style.visibility = "";
      if (hideSrc) p.src.style.visibility = "";
    });
  }

  function findSource(key, slides) {
    var sel = '[data-morph-src="' + key + '"], [data-morphsrc="' + key + '"]';
    for (var i = 0; i < slides.length; i++) {
      var list = slides[i].querySelectorAll(sel);
      for (var j = 0; j < list.length; j++) return list[j];
    }
    return null;
  }
  function unitOf(el, slide) {
    for (var n = el; n && n !== slide; n = n.parentElement) if (slide._units.indexOf(n) >= 0) return n;
    return null;
  }

  function choreograph(c) {
    var back = c.how === "back", fast = back ? 0.6 : 1, dir = back ? -1 : 1;
    var k = scale();
    var exits = [], enters = [];
    if (c.entering) {
      c.from._units.forEach(function (u) { if (c.before.get(u)) exits.push(u); });
      c.to._units.forEach(function (u) { if (visibleIn(u, c.to)) enters.push(u); });
      // A picture that continues the previous one replaces it in place.
      var cont = c.intros.some(function (f) { return f.dataset.intro === "continue"; });
      if (cont) exits = exits.filter(function (u) { return !u.matches(".manim-clip"); });
    } else {
      c.to._units.forEach(function (u) {
        var was = !!c.before.get(u), now = visibleIn(u, c.to);
        if (was && !now) exits.push(u); else if (!was && now) enters.push(u);
      });
    }
    enters = enters.filter(function (u) { return c.intros.indexOf(u) < 0; });   // intros draw themselves

    // Measure every flight before anything moves.
    var flights = [];
    enters.forEach(function (u) {
      var targets = Array.prototype.slice.call(u.querySelectorAll("[data-morph]"));
      if (u.hasAttribute("data-morph")) targets.unshift(u);
      targets.forEach(function (t) {
        var src = findSource(t.getAttribute("data-morph"), c.entering ? [c.to, c.from] : [c.to]);
        if (!src) return;
        var srcSlide = c.to.contains(src) ? c.to : c.from;
        var su = unitOf(src, srcSlide);
        var srcVisibleBefore = su && (c.before.get(su) || false) && (srcSlide === c.from || !c.entering);
        var srcVisibleAfter = su && srcSlide === c.to && visibleIn(su, c.to);
        if (!srcVisibleBefore && !srcVisibleAfter) return;
        var p = planFlight(src, t, k);
        if (p) { p.srcUnit = su; p.moving = !srcVisibleAfter; flights.push(p); }
      });
    });

    var ends = new Map();
    var exDx = c.entering ? -28 * dir : 0, exDy = c.entering ? 0 : -14 * dir;
    // A figure that carries over (canvas.fig[data-carry] on the new slide) is drawn
    // in the same place as the old one: the old figure holds still under the new one
    // while it fades in, so what the two share never dims.
    var carry = c.entering && c.to.querySelector("canvas.fig[data-carry]");
    exits.forEach(function (u, i) {
      var still = u.matches("h1, h2, h3, .manim-clip");
      if (carry && u.matches("canvas.fig")) { hold(u, 560 * fast); return; }
      erase(u, { delay: i * 18 * fast, fast: fast, dx: still ? 0 : exDx, dy: still ? 0 : exDy });
    });
    var base = exits.length ? 200 * fast : 0;
    var stag = c.entering ? Math.min(45, 500 / Math.max(1, enters.length)) : 70;
    var enDx = c.entering ? 28 * dir : 0, enDy = c.entering ? 0 : 10 * dir;
    enters.forEach(function (u, i) {
      var still = u.matches("h1, h2, h3, .manim-clip");
      if (carry && u === carry) { ends.set(u, write(u, { delay: 0, fast: fast, dx: 0, dy: 0 })); return; }
      ends.set(u, write(u, { delay: base + i * stag * fast, fast: fast, dx: still ? 0 : enDx, dy: still ? 0 : enDy }));
    });
    flights.forEach(function (p) {
      var start = ends.has(p.srcUnit) ? ends.get(p.srcUnit) + 60 * fast : (p.moving ? 0 : base + 60 * fast);
      fly(p, start, 720 * fast, p.moving);
    });
  }

  /* -------------------------------------------------------------- input */

  function onKey(e) {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target, tag = t && t.tagName;
    var inRange = tag === "INPUT" && t.type === "range";
    if ((tag === "INPUT" && !inRange) || tag === "TEXTAREA" || tag === "SELECT" || (t && t.isContentEditable)) return;
    var k = e.key;
    if (contents && contents.classList.contains("on")) { contentsKey(e); return; }
    // A focused slider keeps its arrow keys; clickers send PageUp/PageDown.
    if (inRange && (k === "ArrowLeft" || k === "ArrowRight" || k === "ArrowUp" || k === "ArrowDown" || k === "Home" || k === "End")) return;
    if (k === "ArrowRight" || k === " " || k === "PageDown" || k === "Enter" || k === "l" || k === "L") { e.preventDefault(); Talk.next(); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace" || k === "k" || k === "K") { e.preventDefault(); Talk.prev(); }
    else if (k === "Home") { e.preventDefault(); go(0, 0, "jump"); }
    else if (k === "End") { e.preventDefault(); var l = Talk.slides.length - 1; go(l, stepsOf(l), "jump"); }
    else if (k === "r" || k === "R") Talk.replay();
    else if (k === "n" || k === "N") { if (e.shiftKey) toggleOverlay(); else openPresenter(); }  // Caps Lock sends "N" without Shift
    else if (k === "b" || k === "B" || k === ".") { blank.classList.toggle("on"); post({ talk: "blank", on: blank.classList.contains("on") }); }
    else if (k === "t" || k === "T") openContents();
    else if (k === "c" || k === "C") setBright(!document.body.classList.contains("bright"), true);
    else if (k === "f" || k === "F") {
      if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(function () {});
    }
  }

  // After a pointer drag on a slider, return the keyboard to navigation.
  document.addEventListener("pointerup", function (e) {
    var t = e.target;
    if (t && t.tagName === "INPUT" && t.type === "range") setTimeout(function () { t.blur(); }, 0);
  });

  /* ------------------------------------------------ presenter / overlay */

  function openPresenter() {
    if (isPresenter) return;
    if (inPage) { setInPage(false); return; }          // N again hides the in-page notes
    var w = null;
    try { w = window.open(location.pathname + "?presenter" + location.hash, "talk-presenter", "width=1500,height=860"); }
    catch (e) { w = null; }
    if (w && !w.closed) {
      if (peers.indexOf(w) < 0) peers.push(w);
      try { w.focus(); } catch (e) {}
      // Some blockers hand back a window and close it at once.
      setTimeout(function () { try { if (w.closed && !inPage && !peers.some(function (p) { return p && !p.closed; })) inPageFallback(); } catch (e) {} }, 600);
      return;
    }
    inPageFallback();
  }
  // A sandboxed viewer (a claude.ai artifact) or a pop-up blocker refuses the second window:
  // show the presenter view - stage, notes, next step, timer - in this window instead.
  function inPageFallback() {
    setInPage(true);
    toast("A second window can't open here, so your notes are beside the slide. Press N again to hide them.");
  }
  function setInPage(on) {
    inPage = on;
    document.body.classList.toggle("presenter", on);
    if (on && !panel) panel = el("div", { id: "presenter-panel" }, document.body);
    clearInterval(panelTimer);
    panelTimer = on ? setInterval(updatePanel, 1000) : null;
    fit(); updatePanel();
  }
  function toast(text) {
    if (!toastEl) toastEl = el("div", { id: "talk-toast", role: "status" }, document.body);
    toastEl.textContent = text;
    toastEl.classList.add("on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("on"); }, 6000);
  }
  function post(msg) {
    peers = peers.filter(function (w) { return w && !w.closed; });
    peers.forEach(function (w) { try { w.postMessage(msg, "*"); } catch (e) {} });
  }
  function onMessage(e) {
    var m = e.data;
    if (!m || !m.talk) return;
    if (peers.indexOf(e.source) < 0 && e.source) peers.push(e.source);
    if (m.talk === "hello") post({ talk: "go", si: Talk.cur, st: Talk.step, how: "jump" });
    else if (m.talk === "go") go(m.si, m.st, m.how === "replay" || m.how === "forward" || m.how === "back" ? m.how : "jump", { remote: true });
    else if (m.talk === "blank") blank.classList.toggle("on", !!m.on);
    else if (m.talk === "bright") setBright(!!m.on, false);
  }
  // Bright-room mode: a washed-out projector lifts the black level and greys out
  // muted labels, rules and dimmed items. Raise their contrast for the whole stage.
  function setBright(on, tell) {
    document.body.classList.toggle("bright", on);
    if (tell) post({ talk: "bright", on: on });
    try { sessionStorage.setItem("talk-bright", on ? "1" : ""); } catch (e) {}
  }
  // Contents: every slide by name, grouped under the data-module of the slide
  // that starts each group. For long lectures; it never shows counts.
  function openContents() {
    if (!contents) {
      contents = el("div", { id: "contents", role: "dialog", "aria-label": "Contents" }, stage);
    }
    var html = "", mod;
    Talk.slides.forEach(function (s, i) {
      var m = s.dataset.module || mod || "";
      if (i === 0 || m !== mod) { html += (i ? "</ol></div>" : "") + '<div class="grp">' + (m ? "<h3>" + m + "</h3>" : "") + "<ol>"; mod = m; }
      html += '<li><button data-i="' + i + '"' + (i === Talk.cur ? ' class="here" aria-current="true"' : "") + '>' + (s.dataset.name || s.id) + "</button></li>";
    });
    contents.innerHTML = html + "</ol></div>";
    contents.querySelectorAll("button").forEach(function (b) {
      b.onclick = function () { closeContents(); go(+b.dataset.i, 0, "jump"); };
    });
    contents.classList.add("on");
    var here = contents.querySelector(".here") || contents.querySelector("button");
    if (here) { here.focus(); here.scrollIntoView({ block: "center" }); }
  }
  function closeContents() { if (contents) contents.classList.remove("on"); if (document.activeElement) document.activeElement.blur(); }
  function contentsKey(e) {
    var bs = [].slice.call(contents.querySelectorAll("button")), i = bs.indexOf(document.activeElement);
    if (e.key === "Escape" || e.key === "t" || e.key === "T") { e.preventDefault(); closeContents(); }
    else if (e.key === "ArrowDown" || e.key === "ArrowRight") { e.preventDefault(); (bs[Math.min(bs.length - 1, i + 1)] || bs[0]).focus(); }
    else if (e.key === "ArrowUp" || e.key === "ArrowLeft") { e.preventDefault(); (bs[Math.max(0, i - 1)] || bs[0]).focus(); }
    else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); if (bs[i]) bs[i].click(); }
  }
  function toggleOverlay() { overlay.classList.toggle("on"); updateOverlay(); }
  function noteParts(n) {
    var p = { step: n.dataset.step != null ? +n.dataset.step : 0, say: [], next: "", understand: [] }, deep = false;
    n.innerHTML.replace(/<br\s*\/?>/gi, "\n").split("\n").forEach(function (l) {
      var m; l = l.trim();
      if (!l) return;
      if ((m = /^next:\s*/i.exec(l))) { p.next = l.slice(m[0].length); deep = false; }
      else if ((m = /^understand it:\s*/i.exec(l))) { deep = true; if (l.length > m[0].length) p.understand.push(l.slice(m[0].length)); }
      else if (deep) p.understand.push(l);
      else p.say.push(l.replace(/^say:\s*/i, ""));
    });
    return p;
  }
  // Delivery cues in parentheses, e.g. (pause), stand out from the words to say.
  function cues(h) {
    return h.split(/(<[^>]*>)/).map(function (seg, i) {
      return i % 2 ? seg : seg.replace(/\(([^()]{1,80})\)/g, '<span class="cue">($1)</span>');
    }).join("");
  }
  function noteHtml(p, now) {
    return '<div class="note' + (now ? " now" : "") + '">' +
      p.say.map(function (l) { return '<p class="say">' + cues(l) + "</p>"; }).join("") +
      (p.next ? '<p class="bridge">→ ' + p.next + "</p>" : "") +
      (p.understand.length ? '<div class="deep"><span class="tag">understand it</span>' +
        p.understand.map(function (l) { return "<p>" + l + "</p>"; }).join("") + "</div>" : "") + "</div>";
  }
  function notesHtml(s, st) {
    var out = "";
    s.querySelectorAll(".notes").forEach(function (n) {
      var p = noteParts(n);
      if (p.step <= st) out += noteHtml(p, p.step === st);
    });
    return out || '<div class="note muted">No notes for this slide.</div>';
  }
  function updateOverlay() {
    if (overlay.classList.contains("on")) overlay.innerHTML = notesHtml(Talk.slides[Talk.cur], Talk.step);
  }
  function describeNext() {
    var n = stepsOf(Talk.cur);
    if (Talk.step < n) return "Next: step " + (Talk.step + 1) + " of " + n + " on this slide";
    var nx = Talk.slides[Talk.cur + 1];
    return nx ? "Next: " + (nx.dataset.name || nx.id) : "End of talk";
  }
  function clock(sec) {
    sec = Math.max(0, Math.round(sec));
    return Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2, "0");
  }
  function budgetOf(i) { var m = parseFloat(Talk.slides[i].dataset.minutes); return m > 0 ? m * 60 : 0; }
  // Slide clock against data-minutes, and where the talk stands against the
  // plan: the planned time at the furthest slide reached, plus the time spent
  // there up to its budget. Going back to an earlier slide doesn't rewind the plan.
  function budgetHtml() {
    var start = [], total = 0, i;
    for (i = 0; i < Talk.slides.length; i++) { start.push(total); total += budgetOf(i); }
    if (!total) return "";
    var now = Date.now(), going = startedAt !== null;
    var visit = going ? (now - enteredAt) / 1000 : 0, elapsed = going ? (now - startedAt) / 1000 : 0;
    var here = (spent[Talk.cur] || 0) + visit, b = budgetOf(Talk.cur), html = "";
    if (b) html += '<div class="slide-clock' + (here > b ? " over" : "") + '">' + clock(here) + " of " + clock(b) + " on this slide" +
      '<span class="bar"><span style="width:' + Math.min(100, 100 * here / b).toFixed(1) + '%"></span></span></div>';
    else html += '<div class="slide-clock none">no budget for this slide</div>';
    var atF = (spent[furthest] || 0) + (Talk.cur === furthest ? visit : 0);
    var d = elapsed - (start[furthest] + Math.min(atF, budgetOf(furthest)));
    html += '<div class="schedule' + (d > 60 ? " behind" : "") + '">' +
      (Math.abs(d) < 15 ? "on plan" : clock(Math.abs(d)) + (d > 0 ? " behind" : " ahead")) + " · planned " + clock(total) + "</div>";
    return html;
  }
  function updatePanel() {
    if (!panel || !(isPresenter || inPage)) return;
    if (!panel.querySelector(".timer")) panel.innerHTML = '<div class="head"><div class="timer"></div><div class="budget"></div>' +
      '<div class="where"></div><div class="next"></div></div><div class="notes-now"></div><div class="keys"></div>';
    panel.querySelector(".timer").textContent = clock(startedAt ? (Date.now() - startedAt) / 1000 : 0);
    panel.querySelector(".budget").innerHTML = budgetHtml();
    var key = Talk.cur + "/" + Talk.step + "/" + inPage;
    if (key === panelState) return;                      // notes change only on navigation
    panelState = key;
    var s = Talk.slides[Talk.cur];
    panel.querySelector(".where").textContent = (s.dataset.name || s.id) + " - step " + Talk.step + " of " + stepsOf(Talk.cur);
    panel.querySelector(".next").textContent = describeNext();
    panel.querySelector(".notes-now").innerHTML = notesHtml(s, Talk.step);
    var now = panel.querySelector(".note.now"), head = panel.querySelector(".head").offsetHeight;
    if (now && now.offsetTop + now.offsetHeight > panel.scrollTop + panel.clientHeight)   // keep the current note in view,
      panel.scrollTop = Math.min(now.offsetTop + now.offsetHeight - panel.clientHeight + 24, now.offsetTop - head - 8);  // its start first
    panel.querySelector(".keys").textContent = "Right/Space/L advance, Left/K reverse, R replay, B blank, C bright room, T contents, Home/End. " +
      (inPage ? "Press N to hide these notes." : "This window drives the audience view.");
  }

  function sync() {
    var p = positionOf(Talk.cur, Talk.step), t = totalAdvances();
    fill.style.width = (t ? 100 * p / t : 100) + "%";
    scrubber.setAttribute("aria-valuemax", String(t));
    scrubber.setAttribute("aria-valuenow", String(p));
    var s = Talk.slides[Talk.cur];
    scrubber.setAttribute("aria-valuetext", (s.dataset.name || s.id) + ", step " + Talk.step);
    var hash = Talk.hashFor(Talk.cur, Talk.step);
    if (location.hash !== hash) {
      try { history.replaceState(null, "", location.pathname + location.search + hash); } catch (e) {}
    }
    updateOverlay(); updatePanel();
  }

  // #s3-2 / #s3 (slide 3, step 2 / 0), #<slide-id> / #<slide-id>-2, and the old #/3/2.
  function parseHash() {
    var h = location.hash.replace(/^#/, ""), m, i;
    try { h = decodeURIComponent(h); } catch (e) {}
    if (!h) return null;
    if ((m = /^\/(\d+)\/(\d+)$/.exec(h)) || (m = /^s(\d+)(?:-(\d+))?$/i.exec(h))) return [+m[1] - 1, +(m[2] || 0)];
    var byId = function (id) { return Talk.slides.findIndex(function (s) { return s.id === id; }); };
    if ((i = byId(h)) >= 0) return [i, 0];
    if ((m = /^(.+)-(\d+)$/.exec(h)) && (i = byId(m[1])) >= 0) return [i, +m[2]];
    return null;
  }

  /* ------------------------------------------------------------- helpers */

  function el(tag, attrs, parent) {
    var e = document.createElement(tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function slug(s) { return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else setTimeout(init, 0);
})();
