# doppler cooling: how light makes atoms cold

A presenter-driven talk (~18 min, 11 slides) built on the /talks engine. Open `index.html` in a browser; it works offline from `file://`.

Keys: → / space advance, ← back, N speaker notes (presenter window, or beside the slide where pop-ups are blocked), T contents, C bright-room mode, F fullscreen, B blank, R replay.

- `scenes/` Manim sources (Manim Community v0.22.1). Re-export one with the manim skill's `manim_to_talk.py scenes/<file>.py <Scene> --out media/manim`.
- `scenes/data/molasses.json` is written by `node tools/make_molasses_data.js` (Monte Carlo in `tools/molasses_mc.js`); `node tools/detuning_scan.js` gives the simulated points on the detuning slide.
- `guide/` speaking guide (HTML, Markdown, PDF) from the talks skill's `speaking_guide.py`.
- `lib/talk.js` has a one-line fix: a beat's `demo` no longer hangs when a drag control shares its key (`c.input` check in `demo()`).
