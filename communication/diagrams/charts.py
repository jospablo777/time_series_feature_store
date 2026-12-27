"""
The charts with the numbers of our project. get_numbers.py takes the numbers from the pipelines, and
benchmarks.csv comes from our measurements (the README of benchmarks/ explains them).
"""
import csv
from datetime import date
from pathlib import Path

from canvas import diagram

CHART_DATA = Path(__file__).parent / "chart_data"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def read(name):
    """
    Reads a table of numbers. What looks like a number becomes a number.
    """
    def value(text):
        try:
            return float(text)
        except ValueError:
            return text or None
    with open(CHART_DATA / f"{name}.csv") as file:
        return [{key: value(text) for key, text in row.items()} for row in csv.DictReader(file)]


class Plot:
    """
    The area of a chart. It turns the values of the data into places on the canvas.
    """
    def __init__(self, c, left, top, width, height, x_range, y_range):
        self.c, self.left, self.top, self.width, self.height = c, left, top, width, height
        self.x_range, self.y_range = x_range, y_range

    def x(self, value):
        first, last = self.x_range
        return self.left + (value - first) / (last - first) * self.width

    def y(self, value):
        low, high = self.y_range
        return self.top + self.height - (value - low) / (high - low) * self.height

    def rows(self, values, names=None, size=14.5):
        for value, name in zip(values, names or [f"{value:,}" for value in values]):
            self.c.box(self.left, self.y(value) - 0.5, self.width, 1, "grid", radius=0)
            self.c.text(self.left - 10, self.y(value) + 5, name, size, 500, "soft", "end")

    def line(self, points, color, width=2.5, dash=None):
        path = "".join(f"{'L' if n else 'M'}{self.x(a):.1f} {self.y(b):.1f}" for n, (a, b) in enumerate(points))
        self.c.path(path, stroke=color, line=width, dash=dash)

    def area(self, points, color, opacity=0.14):
        path = "".join(f"{'L' if n else 'M'}{self.x(a):.1f} {self.y(b):.1f}" for n, (a, b) in enumerate(points))
        base = self.y(self.y_range[0])
        path += f"L{self.x(points[-1][0]):.1f} {base:.1f}L{self.x(points[0][0]):.1f} {base:.1f}z"
        self.c.path(path, color, opacity=opacity)

    def dot(self, a, b, color, radius=5):
        """
        A dot with a ring of the color of the page, so we see it on top of a line.
        """
        self.c.circle(self.x(a), self.y(b), radius + 2, "page")
        self.c.circle(self.x(a), self.y(b), radius, color)


def month_marks(c, plot, y, first, last):
    """
    Writes the months under a chart whose x axis is a date.
    """
    year, month = first.year, first.month + (first.day > 1)
    while date(year + (month - 1) // 12, (month - 1) % 12 + 1, 1) <= last:
        day = date(year + (month - 1) // 12, (month - 1) % 12 + 1, 1)
        x = plot.x(day.toordinal())
        c.box(x, y, 1, 6, "arrow", radius=0)
        # In a long chart we name one month of every three, and the last one needs room for its name
        if (day.month % 3 == 1 or (last - first).days < 400) and x < plot.left + plot.width - 40:
            c.text(x + 3, y + 19, MONTHS[day.month - 1] + (f" {day.year}" if day.month == 1 else ""), 13.5, 500, "soft", "start")
        month += 1


@diagram(
    "season", 960, 480, "Each liquor has its season",
    "Four charts with the bottles of each week of the year, compared with the average week, from 2021 "
    "to 2025. Cream liqueurs sell 1.9 times their average in the week before Christmas, and 0.6 times "
    "in July. Gin has its best week in June, tequila around Cinco de Mayo, and whisky in December. "
    "The three of them reach 1.2 times their average.",
)
def season(c):
    rows = read("season")
    panels = [
        ("Cream", "Cream liqueurs almost double before Christmas"), ("Gin", "Gin is for the summer"),
        ("Tequila", "Tequila has its best week around Cinco de Mayo"), ("Whisky", "Whisky sells more in December"),
    ]
    for place, (kind, title) in enumerate(panels):
        left, top = 60 + place % 2 * 478, 56 + place // 2 * 236
        points = [(row["number"], row["level"]) for row in rows if row["liquor_type"] == kind]
        plot = Plot(c, left, top, 408, 138, (1, 52), (0.5, 2.1))
        c.text(left - 40, top - 22, title, 17, 650, align="start")
        for value in (0.5, 1, 1.5, 2):
            c.box(left, plot.y(value) - 0.5, 408, 1, "arrow" if value == 1 else "grid", radius=0)
            c.text(left - 10, plot.y(value) + 5, f"{value:g}", 14, 500, "soft", "end")
        plot.line(points, "series blue")
        week, level = max(points, key=lambda point: point[1])
        plot.dot(week, level, "series blue")
        c.text(plot.x(week), plot.y(level) - 14, f"{level:.1f}", 15, 700)
        for month, letter in enumerate("JFMAMJJASOND"):
            c.text(plot.x(1 + (month + 0.5) * 4.33), top + 158, letter, 13.5, 500, "soft")
    c.text(480, 474, "1 is the average week of the year", 14.5, 500, "soft")


@diagram(
    "holidays", 960, 470, "Six holidays stop the orders",
    "A row per holiday of Iowa and a dot per year, with the bottles ordered that day compared with a "
    "normal one. On New Year's Day, Memorial Day, Independence Day, Labor Day, Thanksgiving and "
    "Christmas, almost all the dots are at zero. On Martin Luther King Jr. Day, Lincoln's Birthday, "
    "Washington's Birthday, Juneteenth and Veterans Day, almost all of them are close to a normal day.",
)
def holidays(c):
    groups = [
        ("They stop the orders", "series coral",
         ["New Year's Day", "Memorial Day", "Independence Day", "Labor Day", "Thanksgiving Day", "Christmas Day"]),
        ("They change almost nothing", "series blue",
         ["Martin Luther King Jr. Day", "Lincoln's Birthday", "Washington's Birthday",
          "Juneteenth National Independence Day", "Veterans Day"]),
    ]
    levels = {}
    for row in read("holidays"):
        levels.setdefault(row["holiday"], []).append(row["level"])
    plot = Plot(c, 262, 44, 668, 380, (0, 1.25), (0, 1))
    for value, name in [(0, "nobody orders"), (0.5, "half"), (1, "a normal day")]:
        c.box(plot.x(value) - 0.5, 34, 1, 394, "arrow" if value == 1 else "grid", radius=0)
        c.text(plot.x(value), 22, name, 14.5, 600, "soft", "start" if value == 0 else "middle")
    y = 62
    for title, color, names in groups:
        c.circle(20, y - 5, 6, color)
        c.text(34, y, title, 16.5, 650, align="start")
        y += 30
        for name in names:
            c.text(246, y, name.replace(" National Independence Day", ""), 15, 500, "ink", "end")
            for place, level in enumerate(sorted(levels[name])):
                # The dots of the same place move a bit up or down, so we see that there are several
                shift = (place % 5 - 2) * 2.6
                c.circle(plot.x(level), y - 5 + shift, 6.2, "page")
                c.circle(plot.x(level), y - 5 + shift, 4.7, color)
            y += 28
        y += 18
    c.text(480, 460, "A dot is a year, since 2012. Only the holidays that fell from Monday to Friday", 14.5, 500, "soft")


@diagram(
    "errors", 960, 400, "How many bottles we miss, by how far we look",
    "Bottles missed for each 100 sold, from 1 to 8 weeks ahead. Repeating the last week misses between "
    "19 and 22. Our first guess misses between 16 and 18. The model misses between 13 and 14 in the "
    "eight weeks.",
)
def errors(c):
    rows = read("errors")
    plot = Plot(c, 56, 56, 640, 280, (1, 8), (0, 25))
    c.text(14, 26, "Bottles missed for each 100 sold", 17, 650, align="start")
    plot.rows([0, 5, 10, 15, 20, 25])
    for week in range(1, 9):
        c.text(plot.x(week), 362, str(week), 15, 500, "soft")
    c.text(plot.x(4.5), 388, "weeks ahead", 15, 600, "soft")
    for name, color, title in [
        ("last_week", "series gray", "Repeat the last week"), ("first_guess", "series blue", "Our first guess"),
        ("model", "series violet", "The model"),
    ]:
        points = [(row["horizon"], row[name]) for row in rows]
        plot.line(points, color, 3)
        for point in points:
            plot.dot(*point, color, 4)
        y = plot.y(points[-1][1])
        low, high = min(b for _, b in points), max(b for _, b in points)
        c.phrase(712, y + 5, [(title, dict(weight=650)), (f"  {low:.0f} to {high:.0f}", dict(color="soft"))], 16)


@diagram(
    "exam-year", 960, 420, "A year of exam",
    "Two lines with the bottles of all the customers, week by week, from November 2025 to November "
    "2026. The line of the forecast, made up to four weeks before, follows the line of what they "
    "really bought.",
)
def exam_year(c):
    rows = [{**row, "day": date.fromisoformat(row["week"])} for row in read("exam")]
    first, last = rows[0]["day"], rows[-1]["day"]
    plot = Plot(c, 60, 74, 882, 286, (first.toordinal(), last.toordinal()), (0, 800))
    c.text(14, 26, "Thousands of bottles per week, all the customers", 17, 650, align="start")
    plot.rows([0, 200, 400, 600, 800])
    month_marks(c, plot, 360, first, last)
    real = [(row["day"].toordinal(), row["bottles"] / 1000) for row in rows]
    said = [(row["day"].toordinal(), row["model"] / 1000) for row in rows]
    plot.area(real, "series blue")
    plot.line(real, "series blue", 2.5)
    plot.line(said, "series violet", 2.5)
    for x, color, name in [(14, "series blue", "What they bought"), (184, "series violet", "What the model said, up to four weeks before")]:
        c.box(x, 45, 22, 4, color, radius=2)
        c.text(x + 30, 52, name, 15, 600, align="start")


@diagram(
    "example", 960, 420, "Cream liqueurs for Christmas",
    "The bottles of cream liqueur that Fareway bought each week since December 2024, and our forecast "
    "for the next eight weeks. In Christmas week of 2024 it bought 1,285 bottles, in 2025 it bought "
    "1,826, and for 2026 the model says 1,324.",
)
def example(c):
    rows = [{**row, "day": date.fromisoformat(row["week"])} for row in read("example")]
    rows = [row for row in rows if row["day"] >= date(2024, 11, 25)]
    first, last = rows[0]["day"], rows[-1]["day"]
    plot = Plot(c, 66, 74, 876, 286, (first.toordinal(), last.toordinal()), (0, 2000))
    c.text(14, 26, "Bottles of cream liqueur per week, Fareway", 17, 650, align="start")
    plot.rows([0, 500, 1000, 1500, 2000])
    month_marks(c, plot, 360, first, last)
    sold = [(row["day"].toordinal(), row["bottles"]) for row in rows if row["bottles"] is not None]
    said = [(row["day"].toordinal(), row["forecast"]) for row in rows if row["forecast"] is not None]
    today = date(2026, 11, 30).toordinal()
    c.box(plot.x(today), 74, plot.x(last.toordinal()) - plot.x(today), 286, "lavender soft", radius=0)
    plot.area(sold, "series blue")
    plot.line(sold, "series blue", 2.5)
    plot.line([sold[-1], *said], "series violet", 3)
    for day, shift, anchor in [(date(2024, 12, 23), 12, "start"), (date(2025, 12, 22), 0, "middle")]:
        bottles = dict(sold)[day.toordinal()]
        plot.dot(day.toordinal(), bottles, "series blue")
        c.text(plot.x(day.toordinal()) + shift, plot.y(bottles) - 14 if not shift else plot.y(bottles) + 5, f"{bottles:,.0f}", 16, 700, align=anchor)
    top = max(said, key=lambda point: point[1])
    plot.dot(*top, "series violet")
    c.text(plot.x(top[0]) - 4, plot.y(top[1]) - 14, f"{top[1]:,.0f}", 16, 700)
    for x, color, name in [(14, "series blue", "What it bought"), (164, "series violet", "What we expect, 8 weeks ahead")]:
        c.box(x, 45, 22, 4, color, radius=2)
        c.text(x + 30, 52, name, 15, 600, align="start")


@diagram(
    "sizes", 960, 300, "Many questions, few bottles",
    "Two bars. The first one splits the questions of the exam by the size of the customer: 44 percent "
    "are about customers that buy fewer than 50 bottles per week, 39 percent from 50 to 1,000, and "
    "17 percent more than 1,000. The second one splits the bottles: 0.4, 7 and 93 percent.",
)
def sizes(c):
    rows = {row["size"]: row for row in read("sizes")}
    names = ["fewer than 50", "50 to 1,000", "more than 1,000"]
    colors = {"fewer than 50": "series coral", "50 to 1,000": "series gray", "more than 1,000": "series blue"}
    c.text(14, 28, "The customers, by the bottles they buy per week", 17, 650, align="start")
    x = 14
    for name in names:
        c.box(x, 48, 16, 16, colors[name], radius=4)
        c.text(x + 24, 62, name, 15, 600, align="start")
        x += 44 + c.measure(name, 15, 600)
    for place, (key, title) in enumerate([("questions", "The questions of the exam"), ("bottles", "The bottles they buy")]):
        y = 110 + place * 96
        c.text(14, y, title, 15.5, 600, "soft", "start")
        x, space = 14, 934 - 6
        for name in names:
            share = rows[name][key]
            width = max(share * space, 3)
            c.box(x, y + 14, width, 44, colors[name], radius=5 if width > 10 else 1)
            if share > 0.05:
                # White on the strong colors in light mode, and the other way around in dark mode
                white = (name == "50 to 1,000") == c.dark
                c.text(x + 14, y + 42, f"{share:.0%}", 17, 700, "#FFFFFF" if white else "#111A24", "start")
            x += width + 3
    c.phrase(14, 288, [("44% of the questions", dict(weight=700)), (" are about ", {}), ("0.4% of the bottles", dict(weight=700)),
                       (". That's why we measure the error in bottles.", {})], 15.5)


@diagram(
    "leak", 960, 384, "One wrong date",
    "Bottles missed for each 100 in the first week. With the wrong date, the notebook shows 1.4, and "
    "on a real Monday the same model misses 18.6. With the right date it misses 13.6. A spreadsheet, "
    "with our first guess, misses 16.3.",
)
def leak(c):
    c.text(14, 28, "Bottles missed for each 100, one week ahead", 17, 650, align="start")
    bars = [
        ("With the wrong date, in the notebook", 1.4, "series coral", "too good, because the model has seen the answer"),
        ("With the wrong date, on a real Monday", 18.6, "series coral", "the same model, when nobody gives it the answer"),
        ("With the right date", 13.6, "series violet", "in the notebook and on a real Monday"),
    ]
    scale = 868 / 20
    guess = 14 + 16.3 * scale
    for place, (name, value, color, note) in enumerate(bars):
        y = 62 + place * 96
        width = value * scale
        c.text(14, y + 12, name, 16.5, 650, align="start")
        c.box(14, y + 24, width, 38, color, radius=5)
        c.text(14 + width + 12, y + 51, f"{value}", 23, 700, align="start")
        if width > 400:
            c.text(30, y + 49, note, 15.5, 600, "#FFFFFF" if not c.dark else "#111A24", "start")
        else:
            c.text(14 + width + 62, y + 50, note, 15.5, 500, "soft", "start")
    for y in range(74, 344, 10):
        c.box(guess, y, 1.5, 6, "ink", radius=0)
    c.text(guess, 366, "16.3 with a spreadsheet (our first guess)", 15, 600, "soft")


@diagram(
    "before-after", 960, 446, "The version of 2025 and this one",
    "Six pairs of bars. Loading five years of sales took 79.1 seconds, 120 seconds of CPU and 36.1 GB "
    "of RAM in 2025, and now it takes 7.5 seconds, 46 of CPU and 1.1 GB. Going from the sales to the "
    "training set took 19.5 seconds, 132 of CPU and 7.5 GB, and now it takes 11.1 seconds, 15 of CPU and "
    "1.2 GB.",
)
def before_after(c):
    rows = {(row["job"], row["version"]): row for row in read("benchmarks")}
    c.text(14, 28, "The same computer, with the versions of 2025 and with the new ones", 17, 650, align="start")
    for x, color, name in [(14, "series gray", "2025"), (90, "series blue", "Today")]:
        c.box(x, 46, 16, 16, color, radius=4)
        c.text(x + 24, 60, name, 15, 600, align="start")
    jobs = [("five_years", "Load five years of sales"), ("training_set", "From the sales to the training set")]
    metrics = [("seconds", "Time", "s", 1), ("cpu_seconds", "Work of the CPU", "s", 0), ("memory_gb", "RAM", "GB", 1)]
    for column, (key, title, unit, digits) in enumerate(metrics):
        left = 14 + column * 318
        c.box(left, 82, 296, 352, "card", radius=14)
        c.text(left + 20, 116, title, 19, 650, align="start")
        top = max(row[key] for row in rows.values())
        for place, (job, name) in enumerate(jobs):
            y = 154 + place * 148
            c.text(left + 20, y, name, 15, 500, "soft", "start")
            for number, (version, color) in enumerate([("october", "series gray"), ("today", "series blue")]):
                value = rows[job, version][key]
                width = max(170 * value / top, 4)
                c.box(left + 20, y + 16 + number * 46, width, 24, color, radius=4)
                c.text(left + 30 + width, y + 35 + number * 46, f"{value:.{1 if value < 10 else digits}f} {unit}", 18, 700, align="start")


@diagram(
    "code", 960, 470, "The model is the smallest box",
    "The 2,020 lines of code of our project as boxes, and the area of each box is its number of lines. "
    "Bringing and cleaning the sales, 428. Calculating the features, 209. Describing them in Feast, "
    "144. Filling and comparing the stores, 122. Tests, 308. Questions, exam and release, 172. "
    "Predicting and checking, 160. Settings and schedules, 451. The model, 26.",
)
def code(c):
    lines = {row["part"]: row["lines"] for row in read("code")}
    total = sum(lines.values())
    top, height, gap = 8, 408, 7
    scale = 944 * height / total  # the area of one line

    def box(x, y, width, tall, part, color, title, icon):
        c.box(x, y, width - gap, tall - gap, color, radius=10)
        ink = "ink" if color.endswith("soft") or color in ("card", "node") else "on color"
        # The box of the training has the one of the model in this corner, so its icon goes below
        icon_y = y + tall - gap - 32 if part == "training" else y + 32
        c.icon(icon, x + width - gap - 32, icon_y, 32, ink, line=1.6)
        c.text(x + 16, y + 40, f"{lines[part]:.0f}", 27, 700, ink, "start")
        for row, line in enumerate(title):
            c.text(x + 16, y + 63 + row * 20, line, 15, 600, ink, "start")

    # Each column is as wide as the lines that it has, and each box as tall as its share of the column
    columns = [
        [("sales", "coral", ["Bringing and", "cleaning the sales"], "cloud-down")],
        [("features", "blue", ["Calculating", "the features"], "transform"),
         ("definitions", "lime", ["Describing them", "in Feast"], "books"),
         ("stores", "lime", ["Filling and comparing", "the stores"], "bolt")],
        [("tests", "card", ["Tests"], "test-pipe"),
         ("training", "lavender", ["Questions, exam,", "and release"], "school")],
        [("settings", "node", ["Settings", "and schedules"], "settings"),
         ("prediction", "yellow", ["Predicting", "and checking"], "chart-line")],
    ]
    x = 8
    for column in columns:
        # The box of the model is inside of the training
        parts = {part: lines[part] + (lines["model"] if part == "training" else 0) for part, *_ in column}
        width, y = sum(parts.values()) * scale / height, top
        for part, color, title, icon in column:
            tall = parts[part] * scale / width
            box(x, y, width, tall, part, color, title, icon)
            if part == "training":
                side = (lines["model"] * scale) ** 0.5
                corner = x + width - gap - side, y
                c.box(corner[0] - gap, corner[1] - gap, side + gap * 2, side + gap, "page", radius=0)
                c.box(*corner, side, side - gap, "ink", radius=8)
                c.text(corner[0] + side / 2, corner[1] + 33, f"{lines['model']:.0f}", 24, 700, "page")
                c.text(corner[0] + side / 2, corner[1] + 52, "Model", 14.5, 600, "page")
            y += tall
        x += width
    c.text(480, 452, f"The {total:,.0f} lines of code of our project. The area of each box is its number of lines", 15.5, 500, "soft")


def mix(first, second, share):
    """
    A color between two others. With a share of 0 it is the first one, and with 1 the second one.
    """
    pairs = zip(*[[int(color[place:place + 2], 16) for place in (1, 3, 5)] for color in (first, second)])
    return "#" + "".join(f"{round(a + (b - a) * share):02X}" for a, b in pairs)


@diagram(
    "liquor-seasons", 960, 480, "The best months of each liquor",
    "A table with nine types of liquor and the twelve months, from 2022 to 2025. The color says how much "
    "Iowa buys on a normal day of that month, compared with the average month. Cream liqueurs go from "
    "0.68 in June and July to 1.72 in December, and they already sell 1.52 in October. Mezcal has its "
    "best month in May, with 1.29. Gin sells 1.20 in August, and tequila 1.15 in April. Whisky moves "
    "between 0.87 and 1.10.",
)
def liquor_seasons(c):
    rows = [row for row in read("liquor_seasons") if row["liquor_type"] != "Other"]
    rows.sort(key=lambda row: -max(value for key, value in row.items() if key != "liquor_type"))
    neutral, high, low = c.color("card"), c.color("series coral"), c.color("series blue")
    left, top, wide, tall = 122, 40, 69, 41
    for month, name in enumerate(MONTHS):
        c.text(left + (month + 0.5) * wide - 2, 26, name, 15.5, 600, "soft")
    for place, row in enumerate(rows):
        y = top + place * tall
        c.text(left - 14, y + 26, row["liquor_type"], 16.5, 650, align="end")
        for month in range(12):
            value = row[str(month + 1)]
            # The strongest color is 1.6 for the good months and 0.6 for the bad ones
            share = min(abs(value - 1) / (0.6 if value > 1 else 0.4), 1)
            c.box(left + month * wide, y, wide - 4, tall - 4, mix(neutral, high if value > 1 else low, share), radius=6)
            # We write only what stands out. The rest is close to 1
            if value >= 1.15 or value <= 0.8:
                strong = share > 0.55
                ink = ("#FFFFFF" if not c.dark else "#111A24") if strong else "ink"
                c.text(left + (month + 0.5) * wide - 2, y + 25, f"{value:.2f}", 15.5, 700, ink)
    y = top + len(rows) * tall + 30
    steps = 24
    for step in range(steps):
        value = -1 + 2 * step / (steps - 1)
        c.box(330 + step * 12.5, y - 11, 13, 14, mix(neutral, high if value > 0 else low, abs(value)), radius=0)
    c.text(316, y + 1, "0.6, a quiet month", 15, 500, "soft", "end")
    c.text(644, y + 1, "1.6 times the average month", 15, 500, "soft", "start")
