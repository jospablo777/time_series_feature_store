"""
The tools we draw the diagrams of the tutorial with.

A diagram is a function that receives a Canvas and puts boxes, arrows, icons and text on it. We
call each function twice, with the light colors and with the dark ones, so both versions always say
the same.

The text of the diagrams is stored as shapes. When a browser shows an SVG as an image, it doesn't
load the fonts the image asks for. With shapes, the diagram looks the same everywhere, and that
includes the README on GitHub.
"""
import html
import re
from contextlib import contextmanager
from functools import cache
from pathlib import Path

import uharfbuzz
from fontTools.pens.svgPathPen import SVGPathPen

HERE = Path(__file__).parent
FONTS = {"sans": HERE / "fonts" / "WorkSans.ttf", "code": HERE / "fonts" / "JetBrainsMono.ttf"}
UNITS = 1000  # both fonts draw their letters on a square of 1000 units

# Each color has a role, with a value for light mode and one for dark mode
COLORS = {
    # Text
    "ink": ("#1E2A38", "#E6EBF0"),
    "soft": ("#52687A", "#A9B8C6"),
    "on panel": ("#FFFFFF", "#FFFFFF"),
    "on color": ("#172243", "#111A24"),
    # Lines
    "arrow": ("#647D90", "#8CA3B5"),
    "on panel arrow": ("#FFFFFF", "#FFFFFF"),
    # Boxes
    "panel": ("#1E2A38", "#263646"),
    "card": ("#EEF1F4", "#22303E"),
    "node": ("#DDE3E9", "#2F4153"),
    "white": ("#FFFFFF", "#1B2733"),
    "code": ("#DCEFF7", "#1C3A49"),
    "slate": ("#647D90", "#5A7387"),
    "track": ("#DDE3E9", "#2F4153"),
    # The colors with a meaning, always the same one: the raw sales, the features, the feature store,
    # the model and the forecast
    "coral": ("#FF6F61", "#FF7F72"),
    "blue": ("#00A8CC", "#1DB4D6"),
    "lime": ("#A8D44C", "#A8D44C"),
    "lavender": ("#B39DDB", "#B9A5E2"),
    "yellow": ("#FFD966", "#E9C04B"),
    # A big blue area, like the frame of a block. In dark mode, the normal blue would be too bright
    "stage": ("#00A8CC", "#125468"),
    "on stage": ("#172243", "#E6EBF0"),
    "coral soft": ("#FFE1DD", "#4A2D2E"),
    "blue soft": ("#D3EFF6", "#1A3F4C"),
    "lime soft": ("#EAF5D3", "#34431F"),
    "lavender soft": ("#EDE7F8", "#3A3350"),
    "yellow soft": ("#FFF3CF", "#453A1C"),
    # Accents
    "royal": ("#4169E1", "#7C97F2"),
    "cream": ("#F9EED2", "#3B3526"),
    "feast": ("#036AEA", "#4C9BFF"),
    "green": ("#2E9E5B", "#5CCB8A"),
    "red": ("#E03131", "#FF6B6B"),
    # The lines and the bars of the charts. We checked that people with color blindness can tell them
    # apart, and that they have enough contrast with the page
    "series blue": ("#0089A8", "#1CA3C2"),
    "series coral": ("#E8503F", "#F0695A"),
    "series violet": ("#7D55EC", "#9A7BF5"),
    "series gray": ("#9AA9B6", "#5F7486"),
    "grid": ("#E3E8ED", "#2B3B4B"),
    "page": ("#FFFFFF", "#17212C"),
    # A terminal is dark in both modes
    "screen": ("#1E2A38", "#0E161E"),
    "screen edge": ("#1E2A38", "#34465A"),
    "screen text": ("#DCE3EA", "#DCE3EA"),
    "screen soft": ("#93A5B5", "#93A5B5"),
    "screen cyan": ("#56C8E3", "#56C8E3"),
    "screen green": ("#6FD49A", "#6FD49A"),
    "screen bar": ("#FF7F72", "#FF7F72"),
    "screen track": ("#3A4B5C", "#2A3947"),
}


@cache
def font(family, weight):
    result = uharfbuzz.Font(uharfbuzz.Face(uharfbuzz.Blob.from_file_path(FONTS[family])))
    result.set_variations({"wght": weight})
    return result


@cache
def shape(text, family, weight):
    """
    Finds the letters of a text and where each of them goes. HarfBuzz, the library that does it in
    most browsers too, takes care of the space between pairs like "To" or "AV".
    """
    buffer = uharfbuzz.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    uharfbuzz.shape(font(family, weight), buffer, {"liga": family == "sans", "calt": False})
    letters, position = [], 0
    for info, place in zip(buffer.glyph_infos, buffer.glyph_positions):
        letters.append((info.codepoint, position + place.x_offset))
        position += place.x_advance
    return letters, position


@cache
def outline(letter, family, weight):
    pen = SVGPathPen(None, ntos=lambda number: str(round(number)))
    font(family, weight).draw_glyph_with_pen(letter, pen)
    return pen.getCommands()


@cache
def artwork(folder, name):
    """
    Returns the drawing inside an SVG file, without the <svg> tag around it.
    """
    text = (HERE / folder / f"{name}.svg").read_text()
    inside = re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)
    inside = re.sub(r"<title>.*?</title>|<path stroke=\"none\"[^>]*/>", "", inside, flags=re.S)
    return re.sub(r"\s+", " ", inside).strip()


class Canvas:
    def __init__(self, width, height, title, description, dark=False):
        self.width, self.height = width, height
        self.title, self.description = title, description
        self.dark = dark
        self.shapes = []
        self.letters = {}

    def color(self, name):
        return COLORS[name][self.dark] if name in COLORS else name

    def add(self, shape):
        self.shapes.append(shape)

    @contextmanager
    def faded(self, faded=True, opacity=0.2):
        """
        What we draw inside of this block is almost transparent, so the rest of the drawing stands out:

        with c.faded():
            c.text(...)
        """
        if faded:
            self.add(f'<g opacity="{opacity}">')
        yield
        if faded:
            self.add("</g>")

    def box(self, x, y, width, height, fill="card", radius=10, stroke=None, dash=None, line=2):
        extra = ""
        if stroke:
            extra = f' stroke="{self.color(stroke)}" stroke-width="{line}"'
            if dash:
                extra += f' stroke-dasharray="{dash}"'
        fill = "none" if fill is None else self.color(fill)
        self.add(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="{radius}" '
            f'fill="{fill}"{extra}/>'
        )

    def circle(self, x, y, radius, fill):
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{self.color(fill)}"/>')

    def text(self, x, y, text, size=17, weight=500, color="ink", align="middle", family="sans"):
        """
        Writes one line of text. y is the line the letters stand on.
        """
        letters, width = shape(text, family, weight)
        scale = size / UNITS
        x -= {"start": 0, "middle": width / 2, "end": width}[align] * scale
        uses = []
        for letter, position in letters:
            path = outline(letter, family, weight)
            if path:
                name = f"{family[0]}{weight}-{letter}"
                self.letters[name] = path
                uses.append(f'<use href="#{name}" x="{position}"/>')
        self.add(
            f'<g fill="{self.color(color)}" transform="translate({x:.1f} {y:.1f}) '
            f'scale({scale:.4f} {-scale:.4f})">{"".join(uses)}</g>'
        )

    def lines(self, x, y, lines, size=17, space=1.35, **options):
        """
        Writes several lines of text, centered around y.
        """
        first = y - (len(lines) - 1) * size * space / 2 + size * 0.35
        for number, line in enumerate(lines):
            self.text(x, first + number * size * space, line, size=size, **options)

    def icon(self, name, x, y, size=40, color="ink", line=1.6):
        """
        Draws an icon of Tabler with its center in x, y.
        """
        self.add(
            f'<g transform="translate({x - size / 2:g} {y - size / 2:g}) scale({size / 24:.4f})" '
            f'fill="none" stroke="{self.color(color)}" stroke-width="{line}" '
            f'stroke-linecap="round" stroke-linejoin="round">{artwork("icons", name)}</g>'
        )

    def logo(self, name, x, y, size=40, color="ink"):
        """
        Draws a logo of Simple Icons with its center in x, y.
        """
        self.add(
            f'<g transform="translate({x - size / 2:g} {y - size / 2:g}) scale({size / 24:.4f})" '
            f'fill="{self.color(color)}">{artwork("logos", name)}</g>'
        )

    def mageml(self, x, y, height=36):
        """
        Draws the logo of MageML with its center in x, y.
        """
        scale = height / 14
        first, last = "#9A7BF5", "#4CC0FF"
        self.add(
            f'<linearGradient id="mageml" x1="0" x2="1"><stop offset=".28" stop-color="{first}"/>'
            f'<stop offset="1" stop-color="{last}"/></linearGradient>'
            f'<g transform="translate({x - 10 * scale:g} {y - 7 * scale:g}) scale({scale:.4f})" '
            f'fill="url(#mageml)">{artwork("logos", "mageml")}</g>'
        )

    def arrow(self, *points, color="arrow", line=3, head=True, dash=None, corner=12):
        """
        Draws a line through the points, with round corners and an arrow head at the end.
        """
        # When an arrow is straight, two of its points can be the same. We keep one.
        points = [point for point, before in zip(points, [None, *points]) if point != before]
        path = f"M{points[0][0]:g} {points[0][1]:g}"
        for before, here, after in zip(points, points[1:], points[2:]):
            start = self._towards(here, before, corner)
            end = self._towards(here, after, corner)
            path += f"L{start[0]:g} {start[1]:g}Q{here[0]:g} {here[1]:g} {end[0]:g} {end[1]:g}"
        x, y = points[-1]
        path += f"L{x:g} {y:g}"
        style = (
            f'fill="none" stroke="{self.color(color)}" stroke-width="{line}" '
            f'stroke-linecap="round" stroke-linejoin="round"'
        )
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{path}" {style}{extra}/>')
        if head:
            # Two short lines that start at the tip and open 45 degrees to each side
            before = self._towards(points[-1], points[-2], 1)
            dx, dy = x - before[0], y - before[1]
            size = 2.6 * line
            wings = [(x - size * (dx + side * dy), y - size * (dy - side * dx)) for side in (1, -1)]
            (x1, y1), (x2, y2) = wings
            self.add(f'<path d="M{x1:g} {y1:g}L{x:g} {y:g}L{x2:g} {y2:g}" {style}/>')

    @staticmethod
    def _towards(start, end, distance):
        """
        The point at a distance from start, on the way to end.
        """
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = (dx**2 + dy**2) ** 0.5
        step = min(distance, length / 2) / length
        return start[0] + dx * step, start[1] + dy * step

    def measure(self, text, size=17, weight=500, family="sans"):
        """
        The width a text will have on the canvas.
        """
        return shape(text, family, weight)[1] * size / UNITS

    def phrase(self, x, y, parts, size=17, align="start"):
        """
        Writes a line whose parts have different styles. Each part is a text and its options:
        ("578", dict(weight=700)).
        """
        parts = [(text, {"weight": 500, "family": "sans", **options}) for text, options in parts]
        widths = [self.measure(t, size, o["weight"], o["family"]) for t, o in parts]
        x -= {"start": 0, "middle": sum(widths) / 2, "end": sum(widths)}[align]
        for (text, options), width in zip(parts, widths):
            self.text(x, y, text, size=size, align="start", **options)
            x += width

    def pill(self, x, y, text, fill="node", size=14, color="ink", align="middle", pad=12, **options):
        """
        A text inside a rounded box that is as wide as the text needs. y is the center. It returns
        the width, so the next pill knows where to start.
        """
        options = {"weight": 600, "family": "sans", **options}
        width = self.measure(text, size, **options) + 2 * pad
        height = size * 1.9
        left = x - {"start": 0, "middle": width / 2, "end": width}[align]
        self.box(left, y - height / 2, width, height, fill, radius=round(height / 2))
        self.text(left + width / 2, y + size * 0.35, text, size, color=color, **options)
        return width

    def path(self, d, fill="none", stroke=None, line=2, dash=None, opacity=None):
        fill = fill if fill == "none" else self.color(fill)
        extra = f' stroke="{self.color(stroke)}" stroke-width="{line}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
        extra += f' stroke-dasharray="{dash}"' if dash else ""
        extra += f' fill-opacity="{opacity}"' if opacity else ""
        self.add(f'<path d="{d}" fill="{fill}"{extra}/>')

    def bear(self, x, y, size=100):
        """
        The teddy bear of our workshop of 2025. x, y is the center of its head.
        """
        fur, light, dark = "#B0784A", "#E2B98C", "#3A2618"
        r = size / 2
        for side in (-1, 1):
            self.circle(x + side * r * 0.72, y - r * 0.70, r * 0.36, fur)
            self.circle(x + side * r * 0.72, y - r * 0.70, r * 0.20, light)
        self.circle(x, y, r, fur)
        self.path(
            f"M{x - r * .46:g} {y + r * .36:g}a{r * .46:g} {r * .37:g} 0 1 0 {r * .92:g} 0"
            f"a{r * .46:g} {r * .37:g} 0 1 0 {-r * .92:g} 0", light,
        )
        for side in (-1, 1):
            self.circle(x + side * r * 0.40, y - r * 0.14, r * 0.10, dark)
            self.circle(x + side * r * 0.40 + r * 0.03, y - r * 0.17, r * 0.03, "#FFFFFF")
        self.path(
            f"M{x - r * .15:g} {y + r * .17:g}h{r * .30:g}q{r * .03:g} {r * .14:g} {-r * .15:g} {r * .17:g}"
            f"q{-r * .18:g} {-r * .03:g} {-r * .15:g} {-r * .17:g}z", dark,
        )
        self.path(
            f"M{x:g} {y + r * .32:g}v{r * .10:g}M{x - r * .17:g} {y + r * .44:g}"
            f"q{r * .08:g} {r * .10:g} {r * .17:g} {-r * .02:g}q{r * .09:g} {r * .12:g} {r * .17:g} {r * .02:g}",
            stroke=dark, line=max(1.5, size / 45),
        )

    def store(self, x, y, size=100, color="blue"):
        """
        A little store with its awning, like the one that represented the feature store in 2025.
        x, y is the center.
        """
        s = size / 100
        left, top = x - 50 * s, y - 46 * s
        self.box(left + 8 * s, top + 34 * s, 84 * s, 60 * s, "white", radius=3 * s, stroke="ink", line=2.4 * s)
        self.box(left + 17 * s, top + 52 * s, 38 * s, 26 * s, "blue soft", radius=2 * s, stroke="ink", line=2 * s)
        self.box(left + 63 * s, top + 52 * s, 20 * s, 42 * s, color, radius=2 * s, stroke="ink", line=2 * s)
        self.circle(left + 79 * s, top + 75 * s, 1.8 * s, "ink")
        width = 100 / 6
        for number in range(6):
            a = left + number * width * s
            b = a + width * s
            self.path(
                f"M{a + (3 if number == 0 else 0) * s:g} {top:g}H{b - (3 if number == 5 else 0) * s:g}"
                f"L{b:g} {top + 32 * s:g}a{width / 2 * s:g} {width / 2 * s:g} 0 0 1 {-width * s:g} 0z",
                "white" if number % 2 else color, stroke="ink", line=2 * s,
            )

    def check(self, x, y, size=30):
        """
        The mark we put on the parts that are ready.
        """
        self.circle(x, y, size / 2, "green")
        self.icon("check", x, y, size * 0.72, "white", line=3)

    def svg(self):
        letters = "".join(f'<path id="{name}" d="{d}"/>' for name, d in self.letters.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" role="img">'
            f"<title>{html.escape(self.title)}</title>"
            f"<desc>{html.escape(self.description)}</desc>"
            f"<defs>{letters}</defs>{''.join(self.shapes)}</svg>\n"
        )


DIAGRAMS = []


def diagram(name, width, height, title, description):
    """
    Adds a function to the list of diagrams that draw.py makes. The description is what a screen
    reader says about the image.
    """
    def register(function):
        DIAGRAMS.append((name, width, height, title, description, function))
        return function
    return register
