"""
The images of the web page itself: the card that people see when somebody shares the link, and the
icon of the browser tab. Both are PNG files, because social networks and some browsers don't accept
an SVG here.

    uv run --with fonttools --with uharfbuzz --with resvg-py python communication/diagrams/web.py
"""
from datetime import date
from pathlib import Path

import resvg_py
from canvas import Canvas
from charts import Plot, read

IMAGES = Path(__file__).parents[1] / "img"


def card(c):
    c.box(0, 0, 1200, 630, "panel", radius=0)

    # The real sales of our example, and our forecast for the weeks around Christmas
    rows = [{**row, "day": date.fromisoformat(row["week"]).toordinal()} for row in read("example")]
    rows = [row for row in rows if row["day"] >= date(2024, 11, 25).toordinal()]
    sold = [(row["day"], row["bottles"]) for row in rows if row["bottles"] is not None]
    said = [(row["day"], row["forecast"]) for row in rows if row["forecast"] is not None]
    plot = Plot(c, 0, 330, 1200, 270, (rows[0]["day"], rows[-1]["day"]), (0, 2000))
    c.box(plot.x(said[0][0]), 330, 1200, 300, "lavender soft", radius=0)
    plot.area(sold, "blue")
    plot.line(sold, "blue", 5)
    plot.line([sold[-1], *said], "lavender", 6)
    c.box(0, 598, 1200, 32, "panel", radius=0)

    for row, line in enumerate(["Building a feature store", "for time series forecasting"]):
        c.text(64, 118 + row * 74, line, 62, 700, "on panel", "start")
    c.text(64, 262, "with MageML and Feast, on a normal laptop", 34, 500, "yellow", "start")
    c.mageml(1012, 92, 62)
    c.logo("feast", 1112, 92, 62, "feast")


def icon(c):
    c.box(0, 0, 512, 512, "panel", radius=112)
    c.store(256, 262, 380, "yellow")


if __name__ == "__main__":
    for name, draw, width, height, size in [("card", card, 1200, 630, 1200), ("favicon", icon, 512, 512, 128)]:
        canvas = Canvas(width, height, name, name, dark=name == "card")
        draw(canvas)
        path = IMAGES / f"{name}.png"
        path.write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=canvas.svg(), width=size)))
        print(path.name, f"{path.stat().st_size / 1024:.0f} KB")
