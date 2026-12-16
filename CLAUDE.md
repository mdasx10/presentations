# prezzy: Raj's presenter-driven talks

Static web talks, served by GitHub Pages from `main` (root) at https://mdasx10.github.io/prezzy/.
The site is public but not indexed (`robots.txt` plus a `noindex` meta tag on every page): keep both.

## Layout

- One folder per talk (`hubble-tension/` has one per day). Each is self-contained: `index.html`, its own `lib/` and `media/`, Manim sources in `scenes/`, and any talk-specific sources.
- The root `index.html` lists the talks by topic, and `README.md` lists the folders and each talk's private Claude page. Update both when a talk is added, renamed or removed.
- Each talk keeps its own engine copy in `lib/`, and they differ: `matrices-in-games` has continuous transitions (`choreograph` in its `talk.js`) plus `Talk.beats` and its own canvas helpers in `lib/fig.js`, Hubble uses `hubble.js`, and `doppler-cooling/lib/talk.js` has a fix so a beat's `demo` doesn't hang when a drag control shares its key. Never copy `lib/` between talks or overwrite it with the skill's starter.
- `hubble-tension/dayN/index.html` is generated: edit `dayN/src/index.src.html` or `build/build_dayN.py`, then run the build script.
- `matrices-in-games/index.html` is generated too: each slide is one file in `src/parts/` (its section, then the script that draws its live canvas figure). Edit those or `src/head.html`, then run `python3 matrices-in-games/src/build.py`. Its look (near-black ground, warm off-white ink, yellow for the key term and chrome, teal for the object followed, sentence-case labels) follows a reference deck Raj chose; keep it.
- Manim clips live in `media/manim/<Scene>/`, exported from `scenes/` with the manim skill's `manim_to_talk.py`. Re-export after every scene change; keep the `--region` matching the figure in `index.html`.

## Building and checking

- Build talks with the `talks` skill and clips with the `manim` skill. Start a new talk with the talks skill's `scripts/new_talk.py`.
- Before calling a talk done: `check_talk.py <talk>/index.html` must give 0 errors and 0 warnings. Then look at its contact sheet at projector scale and rebuild the speaking guide with `speaking_guide.py`.
- Don't commit `_check/`, `scenes/media/` render caches or `__pycache__/` (see `.gitignore`).

## House style (Raj's preferences)

- Dark charcoal ground, lower case, casual human voice, no slide titles.
- No title slide. Open on an icebreaker: a picture, object, clip or question from the topic that the explanation then uses, so the room reacts before any words. The talk's name goes in the browser tab and the presenter says it. (`matrices-in-games` still opens on a title cover copied from its reference deck; it should be changed to follow this rule.)
- Few words on stage. A label is a few words (a value with its unit, a name, a short phrase). At most one short earned takeaway per sequence. Context, asides, jokes and citations go in the speaker notes. Extra on-screen sentences read as AI-written and cluttered.
- No boxes: no callout cards, panels, speech bubbles or boxed pop-ups. A label is plain text right beside what it describes, in that thing's colour, so the reference is implicit. It can spring in on its advance.
- Text and equations arrive with a plain fade, not a line-by-line write-on sweep (Raj finds that overdone). Use a different transition only where it carries meaning: a figure that stays put across slides, a value that flies to where it is used, a bar that grows, a figure that tweens between states.
- Notes per step: `Say:` lines the presenter can say in their own words, delivery cues in parentheses, `Next:` on the slide's last step, and an `Understand it:` block for depth.
- Give each slide a `data-minutes` budget, and ask how long the talk should be if it isn't stated.
- Real data and credited figures where they exist; anything computed or simulated says so on the references slide.

## Publishing

- Work on a branch and open a pull request. Raj's standing instruction: whenever he asks for edits to the talks, open the pull request and merge it into `main` yourself once the checks above pass, without asking again. Pages redeploys within a minute or two.
- Each talk is also a private Claude page (slugs in `README.md`). To update one, republish that folder to its slug, leaving out source folders (`src/`, `scenes/`, `build/`, `tools/`) and presenter notes (`guide/`, `presenter-notes.pdf`).
