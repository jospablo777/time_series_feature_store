"""
The drawings that only the presentation has: the cover, the map that says where we are, and some ideas
that are easier to tell step by step.
"""
from datetime import date

from canvas import diagram
from charts import Plot, read
from system import block, number, system

# The map of the system, once per part of the workshop
for part, title in [
    ("sales", "the ingestion"), ("features", "the pipeline of the features"), ("store", "the feature store"),
    ("training", "the training"), ("prediction", "the prediction"),
]:
    diagram(
        f"map-{part}", 1200, 690, f"We are in {title}",
        f"The drawing of our system. Everything fades out except {title}.",
    )(lambda c, part=part: system(c, part))


def sitting_bear(c, x, y, size):
    """
    Our teddy bear, sitting. x is its center and y is the floor.
    """
    c.box(x - size * 0.39, y - size * 0.76, size * 0.78, size * 0.78, "#B0784A", radius=round(size * 0.35))
    c.circle(x, y - size * 0.34, size * 0.23, "#E2B98C")
    c.bear(x, y - size * 1.1, size)


def bottles(c, x, y, size, colors=("coral", "blue", "lavender")):
    """
    A row of bottles. x is the left side and y is the floor.
    """
    for place, color in enumerate(colors):
        left = x + place * size * 0.75
        c.box(left + size * 0.17, y - size * 1.33, size * 0.19, size * 0.45, color, radius=round(size / 18))
        c.box(left, y - size, size * 0.53, size, color, radius=round(size / 7))


@diagram(
    "cover", 1120, 630, "Building a feature store",
    "The cover of the workshop. A teddy bear sits next to a small store, and behind them goes the line "
    "of the sales, with its two Christmas peaks and the forecast of the next one.",
)
def cover(c):
    c.box(0, 0, 1120, 630, "panel", radius=0)
    rows = [{**row, "day": date.fromisoformat(row["week"]).toordinal()} for row in read("example")]
    rows = [row for row in rows if row["day"] >= date(2024, 11, 25).toordinal()]
    sold = [(row["day"], row["bottles"]) for row in rows if row["bottles"] is not None]
    said = [(row["day"], row["forecast"]) for row in rows if row["forecast"] is not None]
    plot = Plot(c, 0, 372, 1120, 218, (rows[0]["day"], rows[-1]["day"]), (0, 2000))
    c.box(plot.x(said[0][0]), 372, 1120, 260, "#3A3350", radius=0)
    plot.area(sold, "blue", 0.2)
    plot.line(sold, "blue", 5)
    plot.line([sold[-1], *said], "lavender", 6)
    c.box(0, 590, 1120, 40, "#1E2A38", radius=0)

    # The store, with three bottles in its window, and its first customer
    c.store(866, 452, 268, "yellow")
    bottles(c, 792, 534, 36)
    sitting_bear(c, 717, 588, 74)


@diagram(
    "agenda", 960, 440, "The path of the workshop",
    "Eight stops. One, the problem: three teams and three numbers. Two, the idea: what a feature store "
    "is. Three, the sales: a small pipeline, live. Four, the features: windows, seasons and holidays. "
    "Five, Feast: definitions and two stores. Six, the training: traveling in time. Seven, the "
    "forecast: 2,664 numbers in 5 seconds. Eight, both together: MageML and Feast, and your turn.",
)
def agenda(c):
    stops = [
        ("message-question", "The problem", ["Three teams and", "three numbers"], "cream"),
        ("bulb", "The idea", ["What a feature", "store is"], "cream"),
        ("bottle", "The sales", ["A small pipeline,", "live"], "coral soft"),
        ("transform", "The features", ["Windows, seasons,", "and holidays"], "blue soft"),
        ("books", "Feast", ["Definitions,", "and two stores"], "lime soft"),
        ("school", "The training", ["We travel in time", "with a join"], "lavender soft"),
        ("chart-line", "The forecast", ["2,664 numbers", "in 5 seconds"], "yellow soft"),
        ("puzzle", "Both together", ["MageML and Feast,", "and your turn"], "node"),
    ]
    for place, (icon, title, lines, color) in enumerate(stops):
        x, y = 10 + place % 4 * 240, 10 + place // 4 * 222
        c.box(x, y, 220, 198, color, radius=16)
        number(c, x + 32, y + 34, str(place + 1))
        c.icon(icon, x + 178, y + 40, 48, line=1.5)
        c.text(x + 18, y + 104, title, 21, 700, align="start")
        for row, line in enumerate(lines):
            c.text(x + 18, y + 136 + row * 24, line, 17, 500, "soft", "start")
        if place % 4:
            c.arrow((x - 17, y + 99), (x - 4, y + 99), line=2.5)


@diagram(
    "tools", 960, 400, "The tools of the workshop",
    "Six cards with a logo. MageML runs each step in order and tests the results. Feast keeps each "
    "feature with its date. DuckDB does the heavy calculations with SQL. Polars moves and checks the "
    "tables. LightGBM learns from the examples. MLflow keeps the versions of the model.",
)
def tools(c):
    cards = [
        ("mageml", "MageML", ["runs each step in order,", "and tests the results"], "lavender soft"),
        ("feast", "Feast", ["keeps each feature", "with its date"], "blue soft"),
        ("duckdb", "DuckDB", ["does the heavy calculations", "with SQL"], "yellow soft"),
        ("polars", "Polars", ["moves the tables,", "and checks them"], "coral soft"),
        ("binary-tree", "LightGBM", ["learns from the examples,", "with small trees"], "lime soft"),
        ("mlflow", "MLflow", ["keeps the versions", "of the model"], "card"),
    ]
    for place, (mark, name, lines, color) in enumerate(cards):
        x, y = 10 + place % 3 * 318, 10 + place // 3 * 196
        c.box(x, y, 304, 182, color, radius=16)
        if mark == "mageml":
            c.mageml(x + 48, y + 50, 42)
        elif mark == "binary-tree":
            c.icon(mark, x + 46, y + 50, 50, line=1.5)
        else:
            c.logo(mark, x + 46, y + 50, 58 if mark == "polars" else 48, "feast" if mark == "feast" else "ink")
        c.text(x + 88, y + 59, name, 25, 700, align="start")
        for row, line in enumerate(lines):
            c.text(x + 22, y + 118 + row * 26, line, 18, 500, "soft", "start")


@diagram(
    "dag-example", 960, 176, "Our first pipeline has three blocks",
    "get_bottles_per_month, a data loader in SQL, goes to compute_season, a transformer with Polars, "
    "and this one goes to export_liquor_seasons, a data exporter that writes a CSV file.",
)
def dag_example(c):
    steps = [
        ("get_bottles_per_month", "Data loader", "duckdb", "SQL reads the sales"),
        ("compute_season", "Transformer", "polars", "Polars compares the months"),
        ("export_liquor_seasons", "Data exporter", "python", "Python writes the file"),
    ]
    for place, (name, kind, logo, note) in enumerate(steps):
        x = 14 + place * 324
        block(c, x, 14, 284, name, kind)
        if place:
            c.arrow((x - 38, 41), (x - 8, 41), line=2.5)
        c.logo(logo, x + 27, 112, 34 if logo != "polars" else 42)
        c.text(x + 56, 118, note, 17, 600, align="start")
    c.text(480, 164, "Each block has one task, its own tests, and a result that you can open", 15.5, 500, "soft")


@diagram(
    "part-problem", 560, 460, "Three answers to the same question",
    "A teddy bear sits next to three bottles and thinks about three numbers: 578.0, 583.9 and 565.5.",
)
def part_problem(c):
    c.box(20, 420, 520, 8, "node", radius=4)
    sitting_bear(c, 190, 420, 150)
    bottles(c, 330, 420, 92)
    for x, y, radius in [(276, 214, 8), (300, 188, 12)]:
        c.circle(x, y, radius, "coral soft")
    c.box(226, 18, 314, 148, "coral soft", radius=40)
    c.text(383, 58, "bottles per week", 18, 600, "soft")
    c.text(310, 104, "578.0", 32, 700)
    c.text(452, 104, "583.9", 32, 700)
    c.text(383, 146, "565.5", 32, 700)


@diagram(
    "part-idea", 560, 460, "A store for features",
    "A small store with three bottles in its window. On its left, the past, and on its right, today.",
)
def part_idea(c):
    c.box(20, 420, 520, 8, "node", radius=4)
    c.store(280, 278, 300, "lime")
    bottles(c, 197, 370, 41)
    for x, icon, name, color in [(66, "history", "the past", "lavender soft"), (494, "bolt", "today", "yellow soft")]:
        c.circle(x, 210, 46, color)
        c.icon(icon, x, 210, 52, line=1.6)
        c.text(x, 290, name, 19, 650)
    c.box(170, 24, 220, 52, "lime", radius=26)
    c.text(280, 57, "one definition", 20, 700, "on color")


@diagram(
    "part-together", 560, 460, "Two pieces of the same puzzle",
    "Two pieces of a puzzle that fit together. One has the logo of MageML, and the other one the logo of Feast.",
)
def part_together(c):
    top, side, middle, knob = 110, 230, 280, 38
    # The left piece has a knob on its right side, and the other piece has the hole for it
    y = top + side / 2
    knob_line = f"V{y - 26}C{middle + 8} {y - 26} {middle + 6} {y - knob} {middle + knob} {y - knob}a{knob} {knob} 0 0 1 0 {2 * knob}C{middle + 6} {y + knob} {middle + 8} {y + 26} {middle} {y + 26}V{top + side}"
    back_line = f"V{y + 26}C{middle + 8} {y + 26} {middle + 6} {y + knob} {middle + knob} {y + knob}a{knob} {knob} 0 0 0 0 {-2 * knob}C{middle + 6} {y - knob} {middle + 8} {y - 26} {middle} {y - 26}V{top}"
    c.path(f"M{middle} {top}H{middle + side - 18}a18 18 0 0 1 18 18V{top + side - 18}a18 18 0 0 1 -18 18H{middle}{back_line}z", "blue soft", stroke="page", line=7)
    c.path(f"M{middle - side + 18} {top}H{middle}{knob_line}H{middle - side + 18}a18 18 0 0 1 -18 -18V{top + 18}a18 18 0 0 1 18 -18z", "lavender soft", stroke="page", line=7)
    c.mageml(middle - side / 2 - 4, y - 14, 74)
    c.text(middle - side / 2 - 4, y + 66, "MageML", 24, 700)
    c.logo("feast", middle + side / 2 + 26, y - 14, 88, "feast")
    c.text(middle + side / 2 + 26, y + 66, "Feast", 24, 700)
    c.text(middle - side / 2 - 4, top + side + 40, "calculates and tests", 18, 500, "soft")
    c.text(middle + side / 2, top + side + 40, "keeps and answers", 18, 500, "soft")


def join(c, step):
    """
    The point-in-time join, in four steps. Each one adds something to the one before.
    """
    mondays = [("Oct 26", "426.5"), ("Nov 2", "424.7"), ("Nov 9", "451.4"), ("Nov 16", "488.2"),
               ("Nov 23", "550.8"), ("Nov 30", "578.0")]
    asked, left, wide, line = 3, 92, 152, 226
    c.text(14, 34, "bottles_avg_13w of Fareway, cream liqueurs, in 2026", 17.5, 700, align="start", family="code")
    c.box(14, line - 1.5, 932, 3, "arrow", radius=1)
    for place, (day, value) in enumerate(mondays):
        x = left + place * wide
        future, old, answer = place > asked and step > 1, place < asked and step > 2, place == asked and step > 3
        with c.faded(old, 0.35):
            c.box(x - 66, 66, 132, 100, "blue" if answer else "node" if future else "blue soft", radius=14)
            if future:
                c.icon("lock", x, 106, 34, "soft", line=1.8)
                c.text(x, 150, value, 18, 600, "soft")
            else:
                c.text(x, 126, value, 30, 700, "on color" if answer else "ink")
            c.arrow((x, 166), (x, 214), head=False, line=2)
            c.text(x, line + 34, day, 17, 650, "soft" if future else "ink")
        c.circle(x, line, 8, "series gray" if future or old else "arrow")

    x = left + asked * wide
    c.circle(x, line, 10, "coral")
    c.arrow((x, 294), (x, 272), color="coral")
    c.box(x - 258, 298, 516, 64, "coral soft", radius=14)
    c.icon("message-question", x - 224, 330, 38, line=1.6)
    c.text(x - 194, 325, "On Monday, November 16, we ask", 16, 500, "soft", "start")
    c.text(x - 194, 349, "“How many bottles do they buy per week?”", 17.5, 650, align="start")

    message = [
        "Every Monday we save what we know. Now somebody asks a question",
        "These two values came later. That day, nobody had seen them",
        "These three were right in their day, and there is a newer one",
        "The answer is the last value until that day. Feast does this 227,032 times, in about a second",
    ][step - 1]
    c.box(14, 384, 932, 50, "lime" if step == 4 else "card", radius=12)
    number(c, 42, 409, str(step), "on color" if step == 4 else "ink", "lime" if step == 4 else "page")
    c.text(72, 415, message, 17, 600, "on color" if step == 4 else "ink", "start")


for step, description in enumerate([
    "Six Mondays of 2026 with their value of bottles_avg_13w: 426.5, 424.7, 451.4, 488.2, 550.8 and 578.0. On "
    "Monday, November 16, somebody asks how many bottles Fareway buys per week.",
    "The values of November 23 and 30 are locked, because on November 16 nobody had seen them.",
    "The values of October 26, November 2 and November 9 fade out, because there is a newer one.",
    "The answer is the value of November 16, 488.2.",
], start=1):
    diagram(f"join-{step}", 960, 440, f"The point-in-time join, step {step}", description)(
        lambda c, step=step: join(c, step)
    )


@diagram(
    "relay", 960, 470, "The life of a feature, between two tools",
    "A path with nine stops that goes between two lanes. MageML calculates the features and tests them. "
    "Feast writes them in the catalog and loads the last values. MageML compares both stores. Feast "
    "joins the questions with their dates. MageML trains the model. Feast answers with today. MageML "
    "compares the forecast with the reality.",
)
def relay(c):
    c.box(10, 10, 940, 218, "lavender soft", radius=18)
    c.box(10, 242, 940, 218, "blue soft", radius=18)
    c.mageml(50, 46, 32)
    c.phrase(84, 54, [("MageML", dict(weight=700)), ("  calculates, tests, and decides when", dict(color="soft"))], 19)
    c.logo("feast", 48, 424, 36, "feast")
    c.phrase(84, 431, [("Feast", dict(weight=700)), ("  keeps the values, joins by date, and answers", dict(color="soft"))], 19)
    steps = [
        ("m", "transform", ["Calculates", "features"]), ("m", "test-pipe", ["Tests", "them"]),
        ("f", "books", ["Writes the", "catalog"]), ("f", "bolt", ["Loads the", "last values"]),
        ("m", "arrows-diff", ["Compares", "the stores"]), ("f", "history", ["Joins them", "by date"]),
        ("m", "school", ["Trains", "the model"]), ("f", "message-question", ["Answers", "with today"]),
        ("m", "clipboard-check", ["Checks the", "forecast"]),
    ]
    wide = 103
    places = [(66 + place * wide, 146 if who == "m" else 324) for place, (who, *_) in enumerate(steps)]
    # The path goes behind the cards
    for (x1, y1), (x2, y2) in zip(places, places[1:]):
        if y1 == y2:
            c.arrow((x1 + 46, y1), (x2 - 48, y2), line=2.5, head=False)
        else:
            # A stop receives its arrow on the left side, and the next one leaves from the right
            edge = 58 if y2 > y1 else -58
            out, into = x1 + 20, x2 - 20
            c.arrow((out, y1 + edge), (out, 235), (into, 235), (into, y2 - edge - (6 if edge > 0 else -6)), line=3, corner=14)
    for place, ((who, icon, lines), (x, y)) in enumerate(zip(steps, places)):
        c.box(x - 46, y - 58, 92, 116, "white", radius=14)
        c.circle(x - 34, y - 46, 13, "lavender" if who == "m" else "feast")
        c.text(x - 34, y - 41, str(place + 1), 14.5, 700, "on color" if who == "m" else "#FFFFFF")
        c.icon(icon, x + 4, y - 18, 40, line=1.6)
        c.lines(x, y + 32, lines, 14, 1.25, weight=600)
