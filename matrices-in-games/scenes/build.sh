#!/usr/bin/env bash
# Re-export every Manim clip for the talk. Run from matrices-in-games/:
#   MANIM_TO_TALK=/path/to/manim/scripts/manim_to_talk.py bash scenes/build.sh [Scene ...]
# Regions must match the figures' positions in index.html (see game.py).
set -euo pipefail
cd "$(dirname "$0")/.."
EXPORT="${MANIM_TO_TALK:?set MANIM_TO_TALK to manim_to_talk.py from the manim skill}"

region() {
  case "$1" in
    TitleWarp|ShipMesh) echo 1060x1080 ;;
    GridMove)           echo 1040x1000 ;;
    ShipDemo|AreaCheck) echo 1100x1000 ;;
    *) echo "unknown scene $1" >&2; exit 1 ;;
  esac
}

scenes=("$@")
[ ${#scenes[@]} -eq 0 ] && scenes=(TitleWarp ShipMesh GridMove ShipDemo AreaCheck)
for s in "${scenes[@]}"; do
  rm -f "media/manim/$s/in.mp4" "media/manim/$s/intro.png"
  python3 "$EXPORT" scenes/game.py "$s" --out media/manim --region "$(region "$s")" --page index.html
  if [ "$s" != TitleWarp ]; then python3 scenes/split_intro.py "media/manim/$s"; fi
done
