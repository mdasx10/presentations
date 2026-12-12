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

  var stage, scrubber, fill, blank, overlay, live, panel;
  var clips = [];            // {slide, el, inst, from}
  var sweeps = new Set();    // active slider demonstrations
  var listeners = [];
  var peers = [];            // other talk windows (presenter <-> audience)
  var startedAt = null;
  var inPage = false, panelTimer = null, toastEl = null, toastTimer = null;  // in-page presenter view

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
  Talk.position = function () { return positionOf(Talk.cur, Talk.step); };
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
        var busy = sweeps.size > 0 ||
          clips.some(function (c) { return c.inst.playing >= 0; }) ||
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

  /* -------------------------------------------------------------- setup */

  function init() {
    stage = document.getElementById("stage");
    Talk.slides = Array.prototype.slice.call(stage.querySelectorAll(":scope > section.slide"));
    Talk.slides.forEach(function (s, i) {
      if (!s.id) s.id = slug(s.dataset.name || "slide-" + (i + 1));
      s.setAttribute("aria-label", s.dataset.name || s.id);
    });
    renderTex(document);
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
      "\\violet": "\\htmlClass{term-violet}{#1}", "\\muted": "\\htmlClass{term-muted}{#1}"
    };
    root.querySelectorAll("[data-tex]").forEach(function (el) {
      try {
        katex.render(el.getAttribute("data-tex"), el, {
          displayMode: !el.hasAttribute("data-inline"), throwOnError: true, macros: Object.assign({}, macros),
          trust: function (c) { return c.command === "\\htmlClass"; }, strict: "ignore", output: "htmlAndMathml"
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
    if (startedAt === null && !opt.initial) startedAt = Date.now();
    sweeps.forEach(function (sw) { sw.cancel(true); });   // navigation finishes demonstrations
    var prevSlide = Talk.cur, prevStep = Talk.step, entering = opt.initial || si !== prevSlide;
    var reduced = Talk.reducedMotion;

    if (entering && !opt.initial) {
      var oldHook = Talk.hooks[Talk.slides[prevSlide].id];
      if (oldHook && oldHook.leave) oldHook.leave({ slide: Talk.slides[prevSlide], dir: how, reduced: reduced });
      clips.forEach(function (c) { if (c.slide === Talk.slides[prevSlide]) c.inst.stop(); });
    }
    var s = Talk.slides[si];
    var instant = how === "jump" || entering || reduced;
    if (instant) s.classList.add("no-anim");
    applyFragments(s, st, how);
    applyClips(s, st, how, entering);
    if (instant) { void s.offsetWidth; s.classList.remove("no-anim"); }

    if (entering) {
      Talk.slides.forEach(function (x, i) {
        x.classList.toggle("current", i === si);
        x.classList.toggle("before", i < si);
        x.classList.toggle("after", i > si);
        if (i === si) { x.removeAttribute("aria-hidden"); x.inert = false; }
        else { x.setAttribute("aria-hidden", "true"); x.inert = true; }
      });
      if (how === "jump" || reduced) {
        stage.classList.add("no-anim"); void stage.offsetWidth; stage.classList.remove("no-anim");
      }
      live.textContent = s.dataset.name || s.id;
    }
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

  function applyFragments(s, st, how) {
    s.querySelectorAll("[data-step]").forEach(function (e) {
      var on = st >= +e.dataset.step;
      if (how === "replay" && +e.dataset.step === st) {
        e.classList.add("no-anim"); e.classList.remove("shown"); void e.offsetWidth; e.classList.remove("no-anim");
      }
      e.classList.toggle("shown", on);
    });
    s.querySelectorAll("[data-exit]").forEach(function (e) { e.classList.toggle("exited", st >= +e.dataset.exit); });
    s.querySelectorAll("[data-dim-at]").forEach(function (e) { e.classList.toggle("dimmed", st >= +e.dataset.dimAt); });
  }

  function applyClips(s, st, how, entering) {
    clips.forEach(function (c) {
      if (c.slide !== s) return;
      var clip = c.inst;
      var want = Math.max(0, Math.min(clip.steps, st - c.from + 1));
      var shown = clip.playing >= 0 ? clip.playing + 1 : clip.state;   // where the clip is heading
      if (how === "replay") {
        if (want > 0 && want === shown && st - c.from + 1 === want) clip.replay();
        return;
      }
      if (!entering && how === "forward" && want === shown + 1) clip.forward();
      else if (want !== shown || clip.playing >= 0) clip.show(want);
    });
  }

  /* -------------------------------------------------------------- input */

  function onKey(e) {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    var t = e.target, tag = t && t.tagName;
    var inRange = tag === "INPUT" && t.type === "range";
    if ((tag === "INPUT" && !inRange) || tag === "TEXTAREA" || tag === "SELECT" || (t && t.isContentEditable)) return;
    var k = e.key;
    // A focused slider keeps its arrow keys; clickers send PageUp/PageDown.
    if (inRange && (k === "ArrowLeft" || k === "ArrowRight" || k === "ArrowUp" || k === "ArrowDown" || k === "Home" || k === "End")) return;
    if (k === "ArrowRight" || k === " " || k === "PageDown" || k === "Enter" || k === "l" || k === "L") { e.preventDefault(); Talk.next(); }
    else if (k === "ArrowLeft" || k === "PageUp" || k === "Backspace" || k === "k" || k === "K") { e.preventDefault(); Talk.prev(); }
    else if (k === "Home") { e.preventDefault(); go(0, 0, "jump"); }
    else if (k === "End") { e.preventDefault(); var l = Talk.slides.length - 1; go(l, stepsOf(l), "jump"); }
    else if (k === "r" || k === "R") Talk.replay();
    else if (k === "n" || k === "N") { if (e.shiftKey) toggleOverlay(); else openPresenter(); }  // Caps Lock sends "N" without Shift
    else if (k === "b" || k === "B" || k === ".") { blank.classList.toggle("on"); post({ talk: "blank", on: blank.classList.contains("on") }); }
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
  }
  function toggleOverlay() { overlay.classList.toggle("on"); updateOverlay(); }
  function notesHtml(s, st) {
    var out = "";
    s.querySelectorAll(".notes").forEach(function (n) {
      var at = n.dataset.step;
      if (at != null && +at > st) return;
      out += '<div class="note' + (at != null && +at === st ? " now" : "") + '">' + n.innerHTML + "</div>";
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
  function updatePanel() {
    if (!panel || !(isPresenter || inPage)) return;
    var s = Talk.slides[Talk.cur], t = startedAt ? Math.floor((Date.now() - startedAt) / 1000) : 0;
    panel.innerHTML =
      '<div class="timer">' + Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0") + "</div>" +
      '<div class="where">' + (s.dataset.name || s.id) + " - step " + Talk.step + " of " + stepsOf(Talk.cur) + "</div>" +
      '<div class="next">' + describeNext() + "</div>" + notesHtml(s, Talk.step) +
      '<div class="keys">Right/Space/L advance, Left/K reverse, R replay, B blank, Home/End. ' +
      (inPage ? "Press N to hide these notes." : "This window drives the audience view.") + "</div>";
  }

  function sync() {
    var p = positionOf(Talk.cur, Talk.step), t = totalAdvances();
    fill.style.width = (t ? 100 * p / t : 100) + "%";
    scrubber.setAttribute("aria-valuemax", String(t));
    scrubber.setAttribute("aria-valuenow", String(p));
    var s = Talk.slides[Talk.cur];
    scrubber.setAttribute("aria-valuetext", (s.dataset.name || s.id) + ", step " + Talk.step);
    var hash = "#/" + (Talk.cur + 1) + "/" + Talk.step;
    if (location.hash !== hash) history.replaceState(null, "", location.pathname + location.search + hash);
    updateOverlay(); updatePanel();
  }

  function parseHash() {
    var m = /^#\/(\d+)\/(\d+)$/.exec(location.hash);
    return m ? [+m[1] - 1, +m[2]] : null;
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
