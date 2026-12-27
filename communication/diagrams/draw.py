"""
Draws the diagrams and the charts of the tutorial and of the presentation, each one for light mode
and for dark mode.

    uv run --with fonttools --with uharfbuzz python communication/diagrams/draw.py

The images go to communication/img/diagrams. If you want to change one, change its function and run
the command again. With the names of some diagrams at the end, it draws only those.

- concepts.py has the ideas: features, windows, point-in-time joins...
- system.py has our system: the pipelines, the two stores, the worker...
- charts.py has the numbers, and it takes them from chart_data/.
- slides.py has the drawings that only the presentation needs.
"""
import sys
from pathlib import Path

import charts  # noqa: F401. When we import them, their diagrams enter the list
import concepts  # noqa: F401
import slides  # noqa: F401
import system  # noqa: F401
from canvas import DIAGRAMS, Canvas

OUTPUT = Path(__file__).parents[1] / "img" / "diagrams"


def main(names):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    chosen = [diagram for diagram in DIAGRAMS if not names or diagram[0] in names]
    for name, width, height, title, description, draw in chosen:
        for mode in ("light", "dark"):
            canvas = Canvas(width, height, title, description, dark=mode == "dark")
            draw(canvas)
            (OUTPUT / f"{name}-{mode}.svg").write_text(canvas.svg())
    print(f"{len(chosen)} diagrams in {OUTPUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
