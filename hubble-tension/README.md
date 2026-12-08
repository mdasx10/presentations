# The Hubble Tension: a 4-day presentation

Four presenter-driven talks, one folder per day. Each one runs offline in a browser (Chrome works best).

| Day | Folder | Topic | Slides / advances |
|---|---|---|---|
| 1 | day1 | The local measurement: H0 ≈ 73 (expansion, the distance ladder) | 15 / 49 |
| 2 | day2 | The universe model: H0 ≈ 67 (CMB sound horizon, BAO + BBN, n-sigma) | 12 / 38 |
| 3 | day3 | Explanation 1: a measurement error? (knockout tests, JWST, TRGB dispute) | 12 / 43 |
| 4 | day4 | Explanation 2: new physics? (H0·r_s rule, early dark energy, M_B lock, scoreboard) | 11 / 22 |

## Presenting
1. Open `dayN/index.html` (double-click). Keep the `lib/` and `media/` folders next to it.
2. Press **N** to open the presenter window (the current step's notes, the next slide, a timer).
   If the browser blocks the pop-up, allow pop-ups for the file and press N again. Put the
   main window on the projector and **F** for fullscreen. Keys pressed in either window drive both.
3. Right arrow / Space / PageDown (most clickers) = advance. Left = back. R = replay a step.
   B = blank screen. Home / End = first / last. Shift+N = notes overlay for one-screen rehearsal.
4. Sliders (Day 1 slides 4 and 10, Day 2 slide 5, Day 4 slide 3) sweep by themselves once, then
   you can drag them to answer questions.

Every slide's notes have three parts: **Say** (what to say at each advance), **Understand it**
(the physics and where each number comes from, with page references to CW26, DV21, PDG and the
study guide), and **If asked** (likely questions).

## What is real data and what is simulated
Measured values (H0 results, sigma values, parameters) come from the course papers and the study
guide. Computed curves use CAMB (CMB angle, ages, BAO correlation function). Clearly labelled
**simulated** items: the supernova Hubble diagram (Days 1 and 4, where you drag the slider), the
red-giant stars in the TRGB animation (Day 3), the illustrative Cepheid and supernova light curves
(Day 1), and the early-dark-energy toy model (Day 4). Each talk's last slide lists them.

Real images and paper figures (credited on the slide and on each references slide):
- Day 1 slide 2: the Hubble Ultra Deep Field (NASA, ESA, S. Beckwith and the HUDF Team); 35 of its
  galaxies fly out of the image into the expansion diagram.
- Day 1 slide 1: the Planck CMB map and NGC 4258 beside the two numbers.
- Day 1 slide 5: real examples of each rung beside the ladder (Milky Way, LMC, NGC 4258, six
  supernova hosts, a deep field for the Hubble flow), from Riess et al. 2022, Fig. 4.
- Day 1 slide 6: parallax drawn over a real Hubble star field (Omega Centauri).
- Day 1 slide 7: Henrietta Leavitt's own 1912 plots (Harvard Circular 173, Figs 1 and 2).
- Day 1 slide 8: real supernova light curves before and after the stretch correction
  (Perlmutter's Nobel lecture, Fig. 16, after Kim et al. 1997).
- Day 1 slide 11: the complete SH0ES distance ladder (Riess et al. 2022, Fig. 12).
- Day 2 slide 1: the Planck 2018 CMB map and a 10° × 10° zoom (Planck 2018 I, Figs 6 and 7).
- Day 2 slide 3: the Planck 2018 temperature power spectrum (Planck 2018 VI, Fig. 1).
- Day 2 slide 8: the first BAO detection in SDSS galaxies (Eisenstein et al. 2005, Fig. 3).
- Day 2 slide 10: the globular cluster Omega Centauri next to "oldest stars".
- Day 2 slide 7 and Day 4 slides 2, 4, 6: Cai & Wang 2026 overview figures (from the study guide).
- Day 3 slide 1: Hubble's own 1929 velocity-distance data (digitized from the replot in
  Freedman & Madore 2010, Fig. 1), with NGC 4258 marked.
- Day 3 slide 3: JWST image of NGC 5584 and the same Cepheids seen by Hubble and JWST
  (Riess et al. 2023, Figs 4 and 8).
- Day 3 slide 8: JWST colour-magnitude diagram of NGC 7250 with Cepheids, carbon stars and the
  red-giant tip (Freedman et al. 2025, Fig. 4).
- Day 3 slide 10 and Day 4 slide 9: the referees shown as real objects: the lensed quasar
  HE 0435−1223 (Wong et al. 2020, Fig. 1c), NGC 4258, and a schematic gravitational-wave chirp.
The source PDFs are in the `sources` folder next to this one (C:\Users\Mihir\Downloads\hubbltensions\sources).

## Changes in v2.3
- Real objects and original figures on more slides (list above): Day 1 slides 1, 5, 6, 7, 8;
  Day 2 slides 3, 8, 10; Day 3 slides 1, 10; Day 4 slide 9.
- Day 1 slide 6 (parallax) rebuilt: a nearby star shifts against a real Hubble star field while
  a top-down inset shows Earth's orbit; the geometry and d = 1 AU / p follow.

## Changes in v2.2
- Day 1 slide 2 opens on the Hubble Ultra Deep Field; its galaxies lift out and become the model.
- Day 2 slide 1 flies into the marked square of the Planck map; Day 3 slide 3 pushes into NGC 5584.

## Changes in v2
- Presenter window: the notes column now shows (it was hidden by a CSS rule in `lib/talk.css`).
- Less text on the slides: explainer lines, captions and subtitles moved into the speaker notes.
  Slides keep only the evidence, labels on the marks, and the occasional one-line result.
- Real observations and existing figures where they show the point: the Planck map, the HST vs
  JWST Cepheid images and two paper figures replace simulated stand-ins, and the Cai & Wang overview
  figures replace three hand-drawn diagrams. Custom animations stay where they show something no
  paper figure does (expansion, the sound wave, the CMB angle, the TRGB edge detector, the sliders).

## Editing
- Slide text and notes: `dayN/src/index.src.html`, then rebuild with `python3 build/build_dayN.py`
  (the build fills in the generated SVG plots and writes `dayN/index.html`).
- Animations: `dayN/scenes/*.py` (Manim Community 0.22). Re-export a scene from its talk folder with
  the manim skill's `manim_to_talk.py scenes/<file>.py <Scene> --out media/manim`.
- Data scripts: `build/camb_data.py` (CAMB curves). `build/cmb_patch.py` and `build/crowding_images.py`
  made the v1 simulated images and are no longer used.

Prepared with AI assistance (Claude). Cite AI use per the course policy.
