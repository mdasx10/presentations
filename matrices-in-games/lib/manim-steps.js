/*
 * manim-steps.js - play a Manim scene exported by manim_to_talk.py as a
 * sequence of presenter advances inside an HTML talk. No dependencies; works
 * from file:// (the manifest is a <script>, not fetched).
 *
 *   <script src="media/manim/Secant/manifest.js"></script>
 *   <script src="lib/manim-steps.js"></script>
 *   <figure class="manim-clip" data-manim-clip="Secant" style="width:1920px;height:1080px"></figure>
 *
 *   const clip = ManimSteps.mount(document.querySelector('[data-manim-clip="Secant"]'));
 *   // in the talk's own key/advance handler:
 *   if (!clip.forward()) goToNextSlide();     // false = clip already finished
 *   if (!clip.back()) goToPreviousSlide();    // false = clip already at its start
 *   // entering the slide:   clip.show(0) going forwards, clip.show(clip.steps) going backwards
 *   // scrubber / deep link: clip.show(k)  (settled state, no motion)
 *   // leaving the slide:    clip.stop()
 *
 * States run 0..steps. State 0 is the picture before the first advance; state k
 * is the settled picture after advance k. forward() plays section k from the
 * exact state on screen; every other move (back, show, reduced motion, a video
 * that fails to play) swaps in the settled still, so the audience never sees a
 * state the presenter didn't reach.
 *
 * Events: the figure dispatches "manimstate" ({detail: {state, steps, playing}})
 * after every change, so a talk can keep its scrubber and notes in sync.
 *
 * Intro: a manifest may carry "intro" ({src, still, duration}), a clip that
 * leads into state 0 - for example from the previous slide's last picture.
 * playIntro() plays it (the talk calls it when the slide is entered going
 * forward); any other move settles it at state 0 first.
 */
(function () {
  "use strict";

  var reduceQuery = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;

  function el(tag, attrs, parent) {
    var e = document.createElement(tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function ManimSteps(figure, clip, opts) {
    this.figure = figure;
    this.clip = clip;
    this.opts = opts || {};
    this.steps = clip.sections.length;
    this.state = 0;
    this.playing = -1;          // index of the section currently playing, or -1
    this.failed = false;        // a video error switches the clip to stills
    this._build();
    this.show(this.opts.startAt || 0);
  }

  ManimSteps.prototype._build = function () {
    var f = this.figure, clip = this.clip, self = this;
    f.classList.add("manim-steps");
    if (getComputedStyle(f).position === "static") f.style.position = "relative";
    f.style.margin = f.style.margin || "0";
    f.style.overflow = "hidden";
    f.setAttribute("role", "img");
    f.setAttribute("aria-roledescription", "animation");
    var fill = "position:absolute;inset:0;width:100%;height:100%;object-fit:contain;display:block;";
    // Preload every still so swaps are instant.
    this.stills = clip.states.map(function (s) {
      var im = new Image();
      im.src = clip.base + s.still;
      if (im.decode) im.decode().catch(function () {});
      return im;
    });
    this.img = el("img", { "class": "manim-still", alt: "", style: fill }, f);
    this.introPlaying = false;
    if (clip.intro) {
      this.introStill = new Image();
      this.introStill.src = clip.base + clip.intro.still;
      if (this.introStill.decode) this.introStill.decode().catch(function () {});
      this.introVideo = el("video", {
        "class": "manim-video manim-intro", muted: "", playsinline: "", preload: "auto",
        "aria-hidden": "true", style: fill + "visibility:hidden;"
      }, f);
      this.introVideo.muted = true;
      this.introVideo.src = clip.base + clip.intro.src;
      this.introVideo.addEventListener("ended", function () { self._introDone(); });
      this.introVideo.addEventListener("error", function () { self._introDone(); });
    }
    this.videos = clip.sections.map(function (s, i) {
      var v = el("video", {
        "class": "manim-video", muted: "", playsinline: "", preload: "auto",
        "aria-hidden": "true", style: fill + "visibility:hidden;"
      }, f);
      v.muted = true;
      v.src = clip.base + s.src;
      v.addEventListener("ended", function () { self._finish(i); });
      v.addEventListener("error", function () { self._fail(i); });
      return v;
    });
  };

  ManimSteps.prototype._reduced = function () {
    return this.failed || this.opts.reducedMotion === true ||
      (this.opts.reducedMotion !== false && reduceQuery && reduceQuery.matches);
  };

  ManimSteps.prototype._setStill = function (k) {
    this.img.src = this.stills[k].src;
    var label = this.clip.states[k].label || "";
    this.img.alt = label;
    this.figure.setAttribute("aria-label", label);
  };

  ManimSteps.prototype._hideVideos = function () {
    var all = this.introVideo ? this.videos.concat([this.introVideo]) : this.videos;
    all.forEach(function (v) {
      if (!v.paused) v.pause();
      v.style.visibility = "hidden";
    });
  };

  ManimSteps.prototype._emit = function () {
    this.figure.dispatchEvent(new CustomEvent("manimstate", {
      bubbles: true,
      detail: { state: this.state, steps: this.steps, playing: this.playing >= 0 }
    }));
  };

  // Jump to settled state k without motion.
  ManimSteps.prototype.show = function (k) {
    k = Math.max(0, Math.min(this.steps, k | 0));
    this.playing = -1;
    this.introPlaying = false;
    this._setStill(k);
    this._hideVideos();
    this.state = k;
    this._emit();
    return this;
  };

  ManimSteps.prototype.stop = function () { return this.show(this.state); };

  // Play the section that leads from the current state to the next one.
  // Returns false when the clip is already at its last state.
  ManimSteps.prototype.forward = function () {
    if (this.introPlaying) this.show(0);   // advance pressed during the intro: settle it first
    if (this.playing >= 0) {
      // Advance pressed mid-section: settle it, then continue from there.
      var target = this.playing + 1;
      this.show(target);
      if (target >= this.steps) return true;
    }
    if (this.state >= this.steps) return false;
    this._play(this.state);
    return true;
  };

  // Returns false when the clip is already at state 0.
  ManimSteps.prototype.back = function () {
    if (this.playing >= 0) {           // reversing mid-section returns to its start
      this.show(this.playing);
      return true;
    }
    if (this.state <= 0) return false;
    this.show(this.state - 1);
    return true;
  };

  // Replay the section that produced the current state.
  ManimSteps.prototype.replay = function () {
    if (this.state <= 0) return false;
    this.show(this.state - 1);
    this._play(this.state);
    return true;
  };

  ManimSteps.prototype._play = function (i) {
    var self = this, v = this.videos[i];
    if (this._reduced()) { this.show(i + 1); return; }
    this._hideVideos();
    this._setStill(i);                 // same picture as the video's first frame
    this.playing = i;
    this.state = i;
    this._emit();
    var reveal = function () {
      if (self.playing === i) v.style.visibility = "visible";
      v.removeEventListener("playing", reveal);
    };
    v.addEventListener("playing", reveal);
    try { v.currentTime = 0; } catch (e) {}
    var p = v.play();
    if (p && p.catch) p.catch(function () { self._fail(i); });
  };

  // Play the intro into state 0. Returns false when there is none to play.
  ManimSteps.prototype.playIntro = function () {
    if (!this.introVideo) return false;
    if (this._reduced()) { this.show(0); return false; }
    var self = this, v = this.introVideo;
    this._hideVideos();
    this.playing = -1;
    this.state = 0;
    this.introPlaying = true;
    this.img.src = this.introStill.src;    // same picture as the intro's first frame
    this.figure.setAttribute("aria-label", this.clip.intro.name || "");
    this._emit();
    var reveal = function () {
      if (self.introPlaying) v.style.visibility = "visible";
      v.removeEventListener("playing", reveal);
    };
    v.addEventListener("playing", reveal);
    try { v.currentTime = 0; } catch (e) {}
    var p = v.play();
    if (p && p.catch) p.catch(function () { self._introDone(); });
    return true;
  };

  ManimSteps.prototype._introDone = function () {
    if (!this.introPlaying) return;
    var self = this, im = this.stills[0];
    var swap = function () { if (self.introPlaying) self.show(0); };
    if (im.decode) im.decode().then(swap, swap); else swap();
  };

  ManimSteps.prototype._finish = function (i) {
    if (this.playing !== i) return;
    var self = this, k = i + 1, im = this.stills[k];
    var swap = function () {
      if (self.playing !== i) return;  // interrupted meanwhile
      self.show(k);
    };
    // Swap to the settled still only once it is decoded, so nothing flashes.
    if (im.decode) im.decode().then(swap, swap); else swap();
  };

  ManimSteps.prototype._fail = function (i) {
    this.failed = true;
    if (window.console) console.warn("manim-steps: video failed, using stills:", this.clip.sections[i].src);
    if (this.playing === i) this.show(i + 1);
  };

  ManimSteps.mount = function (figure, opts) {
    if (figure._manimSteps) return figure._manimSteps;
    var name = figure.getAttribute("data-manim-clip");
    var clip = (window.MANIM_CLIPS || {})[name];
    if (!clip) throw new Error("manim-steps: no manifest loaded for clip '" + name + "'");
    var inst = new ManimSteps(figure, clip, opts);
    figure._manimSteps = inst;
    return inst;
  };

  ManimSteps.mountAll = function (root, opts) {
    return Array.prototype.map.call(
      (root || document).querySelectorAll("[data-manim-clip]"),
      function (f) { return ManimSteps.mount(f, opts); });
  };

  window.ManimSteps = ManimSteps;
})();
