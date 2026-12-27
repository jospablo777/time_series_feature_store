"""
The ideas of the tutorial. All of them use the same customer, so you can follow its numbers from the
sales to the forecast: Fareway, a chain of supermarkets, and the cream liqueurs it buys.
"""
import csv
from pathlib import Path

from canvas import diagram

CHART_DATA = Path(__file__).parent / "chart_data"


@diagram(
    "feature", 960, 400, "A teddy bear and a customer, with their features",
    "On the left, a teddy bear with three features: its price is 200 pesos, its color is brown and "
    "it was made in Mexico. On the right, Fareway and its cream liqueurs, with their features on "
    "two dates. On December 22, 2025: 653 bottles per week and 21.56 dollars per bottle. On "
    "November 30, 2026: 578 bottles and 21.12 dollars.",
)
def feature(c):
    c.box(10, 10, 400, 380, "cream", radius=16)
    c.text(34, 50, "A teddy bear", 22, 650, align="start")
    c.bear(124, 196, 158)
    for number, (name, value) in enumerate(
        [("price", "200 pesos"), ("color", "brown"), ("country", "Mexico")]
    ):
        y = 118 + number * 68
        c.box(228, y, 160, 56, "white", radius=10)
        c.text(244, y + 22, name, 14, 500, "soft", "start")
        c.text(244, y + 44, value, 18, 650, align="start")
    c.lines(210, 346, ["Next week it will still be brown,", "so one row is enough"], 16.5, color="soft")

    c.box(430, 10, 520, 380, "blue soft", radius=16)
    c.icon("building-store", 470, 44, 40, "ink", line=1.6)
    c.text(502, 50, "Fareway and its cream liqueurs", 22, 650, align="start")
    photos = [
        ("December 22, 2025", ["653", "$21.56", "13 of 13"], "node"),
        ("November 30, 2026", ["578", "$21.12", "13 of 13"], "yellow"),
    ]
    names = ["bottles per week", "price per bottle", "weeks with orders"]
    for number, (day, values, color) in enumerate(photos):
        x = 444 + number * 251
        c.box(x, 82, 241, 212, "white", radius=12)
        c.box(x, 82, 241, 40, color, radius=12)
        c.box(x, 104, 241, 18, color, radius=0)
        c.icon("calendar-event", x + 24, 102, 22, "on color" if color == "yellow" else "ink", line=1.8)
        c.text(x + 42, 108, day, 16, 650, "on color" if color == "yellow" else "ink", "start")
        for row, (name, value) in enumerate(zip(names, values)):
            y = 162 + row * 48
            c.text(x + 15, y, name, 15, 500, "soft", "start")
            c.text(x + 227, y + 1, value, 18, 650, align="end")
    c.lines(690, 346, ["These numbers change every week,", "so each value needs its date"], 16.5, color="soft")


@diagram(
    "anatomy", 960, 340, "The anatomy of a feature",
    "A table with three rows for Fareway and Cream, on November 16, 23 and 30, 2026. The columns "
    "store_brand and liquor_type say who, and they are the entities. The column event_timestamp "
    "says since when we know it. The columns bottles_avg_13w and bottle_price_13w say what we know, "
    "and they are the features.",
)
def anatomy(c):
    columns = [
        ("store_brand", 172, "coral"), ("liquor_type", 158, "coral"),
        ("event_timestamp", 208, "yellow"), ("bottles_avg_13w", 200, "blue"),
        ("bottle_price_13w", 202, "blue"),
    ]
    rows = [
        ("Fareway", "Cream", "2026-11-16", "488.2", "20.64"),
        ("Fareway", "Cream", "2026-11-23", "550.8", "21.07"),
        ("Fareway", "Cream", "2026-11-30", "578.0", "21.12"),
    ]
    groups = [
        (10, 330, "coral", "Who", "The entities"),
        (340, 208, "yellow", "Since when", "The event timestamp"),
        (548, 402, "blue", "What we know", "The features"),
    ]
    for x, width, color, question, name in groups:
        c.box(x + 4, 74, width - 8, 7, color, radius=3)
        c.text(x + width / 2, 32, question, 21, 650)
        c.text(x + width / 2, 58, name, 16, 500, "soft")
    x = 10
    for column, (name, width, color) in enumerate(columns):
        c.box(x + 4, 92, width - 8, 238, f"{color} soft", radius=10)
        c.text(x + width / 2, 122, name, 15, 700, family="code")
        for row, values in enumerate(rows):
            last = row == len(rows) - 1
            y = 170 + row * 54
            if last:
                c.box(x + 12, y - 26, width - 24, 40, color, radius=8)
            c.text(x + width / 2, y, values[column], 17, 700 if last else 500, "on color" if last else "ink")
        x += width


@diagram(
    "three-averages", 960, 420, "Three teams, three averages",
    "On the left, three teams calculate the bottles per week that Fareway bought in the last three "
    "months. Purchasing takes 13 complete weeks and gets 578.0. Marketing counts from September 1 "
    "and gets 583.9. The app also counts the week that has just started and gets 565.5. On the "
    "right, a feature store has one definition, bottles_avg_13w, and the three teams read 578.0.",
)
def three_averages(c):
    c.box(10, 10, 462, 400, "coral soft", radius=16)
    c.text(34, 48, "Everybody calculates their own", 20, 650, align="start")
    teams = [
        ("Purchasing", "13 complete weeks", "578.0"),
        ("Marketing", "since September 1", "583.9"),
        ("The app", "13 weeks, with the open one", "565.5"),
    ]
    icons = ["basket", "chart-histogram", "device-laptop"]
    for number, ((team, how, value), icon) in enumerate(zip(teams, icons)):
        y = 72 + number * 88
        c.box(30, y, 422, 76, "white", radius=12)
        c.icon(icon, 68, y + 38, 40, "ink", line=1.5)
        c.text(104, y + 33, team, 18, 650, align="start")
        c.text(104, y + 56, how, 15, 500, "soft", "start")
        c.text(436, y + 47, value, 25, 700, "series coral", "end")
    c.lines(241, 370, ["Bottles per week in the last three months. The three", "sums are correct, and nobody can compare them."], 16, color="soft")

    c.box(488, 10, 462, 400, "lime soft", radius=16)
    c.text(512, 48, "One definition for everybody", 20, 650, align="start")
    c.store(719, 158, 136, "lime")
    c.box(600, 240, 238, 60, "lime", radius=12)
    c.text(719, 264, "bottles_avg_13w", 15.5, 700, "on color", family="code")
    c.text(719, 288, "578.0", 21, 700, "on color")
    for number, ((team, _, _), icon) in enumerate(zip(teams, icons)):
        x = 586 + number * 133
        c.arrow((x, 306), (x, 330), line=2.5)
        c.icon(icon, x, 356, 34, "ink", line=1.6)
        c.text(x, 394, team, 15.5, 600)


@diagram(
    "windows", 960, 440, "Four windows over the same sales",
    "The bottles of cream liqueur that Fareway bought in each of the last 52 weeks. The last week "
    "had 581 bottles, the average of the last 4 is 769, the average of the last 13 is 578 and the "
    "average of the 52 is 464.",
)
def windows(c):
    with open(CHART_DATA / "example.csv") as file:
        weeks = [row for row in csv.DictReader(file) if row["bottles"]][-52:]
    bottles = [float(week["bottles"]) for week in weeks]
    left, base, step = 14, 268, 17.9
    scale = 200 / max(bottles)
    for number, value in enumerate(bottles):
        ago = len(bottles) - number
        color = "coral" if ago == 1 else "yellow" if ago <= 4 else "blue" if ago <= 13 else "series gray"
        c.box(left + number * step, base - value * scale, step - 4, value * scale, color, radius=3)
    c.box(left, base, step * 52 - 4, 2, "arrow", radius=0)
    c.text(left, 30, "Bottles of cream liqueur that Fareway bought, week by week", 18, 650, align="start")
    christmas = max(range(52), key=lambda number: bottles[number])
    c.text(left + christmas * step + 22, base - 186, "Christmas: 1,826", 15.5, 600, align="start")

    right = left + 52 * step - 4
    spans = [
        (1, "coral", "the last week", "581"), (4, "yellow", "4 weeks", "769"),
        (13, "blue", "13 weeks", "578"), (52, "series gray", "52 weeks", "464"),
    ]
    for number, (weeks_back, color, name, value) in enumerate(spans):
        y = 292 + number * 36
        start = right - weeks_back * step + 4
        c.box(start, y, right - start, 8, color, radius=4)
        if weeks_back < 52:
            c.phrase(start - 14, y + 10, [(f"{name}  ", dict(color="soft")), (value, dict(weight=700))], 17, "end")
        else:
            c.phrase(left, y + 32, [(f"{name}  ", dict(color="soft")), (value, dict(weight=700))], 17)


@diagram(
    "when-we-know", 960, 400, "The day we know a week",
    "The week of November 16, day by day: 215, 103, 226, 64 and 477 bottles, and nothing on the "
    "weekend. The total, 1,085, is only known on Monday the 23rd, so that is its date. If we write "
    "the 16th, the feature store gives that total to somebody who asks on the 16th, when nobody "
    "could know it.",
)
def when_we_know(c):
    days = [("Mon", 16, 215), ("Tue", 17, 103), ("Wed", 18, 226), ("Thu", 19, 64), ("Fri", 20, 477),
            ("Sat", 21, 0), ("Sun", 22, 0)]
    c.text(14, 34, "Bottles of cream liqueur, Fareway, November 2026", 18, 650, align="start")
    for number, (name, day, bottles) in enumerate(days):
        x = 14 + number * 104
        c.box(x, 56, 96, 122, "blue soft", radius=12)
        c.text(x + 48, 82, f"{name} {day}", 16, 600, "soft")
        height = 58 * bottles / 477
        c.box(x + 28, 156 - height, 40, height + 2, "blue", radius=3)
        c.text(x + 48, 173, str(bottles) if bottles else "-", 14.5, 650)
    c.box(752, 56, 196, 122, "lime", radius=12)
    c.text(850, 82, "Mon 23", 16, 650, "on color")
    c.text(850, 128, "1,085", 34, 700, "on color")
    c.text(850, 158, "now we know the week", 15.5, 600, "on color")

    # The right date and the wrong one, each under its day
    c.arrow((850, 226), (850, 190), color="green")
    c.box(510, 234, 438, 152, "lime soft", radius=12)
    c.check(540, 264, 30)
    c.text(566, 270, "event_timestamp = 2026-11-23", 16, 700, align="start", family="code")
    c.lines(729, 332, ["Whoever asks on the 16th gets the week before.", "Whoever asks on the 23rd gets 1,085."], 16)

    c.arrow((62, 226), (62, 190), color="red")
    c.box(14, 234, 478, 152, "coral soft", radius=12)
    c.circle(44, 264, 15, "red")
    c.icon("x", 44, 264, 21, "white", line=3)
    c.text(70, 270, "event_timestamp = 2026-11-16", 16, 700, align="start", family="code")
    c.lines(253, 332, ["Whoever asks on the 16th gets 1,085: the answer", "of a week that has just started."], 16)


@diagram(
    "empty-weeks", 960, 400, "The weeks that are not in the data",
    "A small shop, Okoboji Avenue Liquor, bought cream liqueurs in 8 of the last 13 weeks. The raw "
    "data has 8 rows, and their average is 14.5 bottles. With the five empty weeks as zeros, the "
    "average is 8.9.",
)
def empty_weeks(c):
    weeks = [12, 12, 7, 0, 0, 19, 24, 18, 0, 18, 0, 6, 0]
    step, left = 57, 14

    def row(y, title, zeros, average, color, note):
        c.text(left, y - 14, title, 18, 650, align="start")
        for number, bottles in enumerate(weeks):
            x = left + number * step
            if bottles:
                c.box(x, y, 50, 82, "blue", radius=9)
                c.text(x + 25, y + 51, str(bottles), 21, 700, "on color")
            elif zeros:
                c.box(x, y, 50, 82, "yellow", radius=9)
                c.text(x + 25, y + 51, "0", 21, 700, "on color")
            else:
                c.box(x + 1, y + 1, 48, 80, None, radius=9, stroke="series gray", dash="4 5", line=1.6)
        c.box(764, y - 12, 184, 106, color, radius=12)
        c.text(856, y + 38, average, 38, 700)
        c.text(856, y + 72, note, 15.5, 500, "soft")

    row(52, "What the raw data has: a row when there was an order", False, "14.5", "coral soft", "average of 8 rows")
    row(206, "What happened: thirteen weeks", True, "8.9", "lime soft", "average of 13 weeks")
    c.box(14, 316, 934, 72, "card", radius=12)
    c.icon("bulb", 48, 352, 36, "ink", line=1.6)
    c.lines(
        510, 352,
        ["A database doesn't store what didn't happen. For a forecast, a week without orders is an",
         "answer: zero. One of every six weeks in our data is like that."], 16.5,
    )


@diagram(
    "first-guess", 960, 330, "From an average to a forecast",
    "Fareway bought 578 bottles of cream liqueur per week in the last 13 weeks. We multiply by 1.62, "
    "the season: last year, Christmas week sold 62 percent more than the weeks around it. That is "
    "our first guess, 935 bottles. The model corrects it by 1.42 and says 1,324.",
)
def first_guess(c):
    c.box(10, 10, 576, 310, "lime soft", radius=16)
    c.logo("feast", 42, 42, 30, "feast")
    c.text(66, 49, "Feast calculates the first guess", 18.5, 650, align="start")
    c.box(600, 10, 350, 310, "lavender soft", radius=16)
    c.icon("school", 634, 42, 34, "ink", line=1.6)
    c.text(660, 49, "The model corrects it", 18.5, 650, align="start")

    cards = [
        (26, "578", "blue", ["bottles per week,", "average of the", "last 13 weeks"]),
        (212, "1.62", "blue", ["the season: how this", "week did last year,", "against its neighbors"]),
        (402, "935", "lime", ["our first guess, like", "a person with a", "spreadsheet"]),
        (616, "1.42", "lavender", ["the correction that", "the model learned", "from 6 years"]),
        (780, "1,324", "yellow", ["the bottles we", "expect for", "Christmas week"]),
    ]
    widths = [156, 160, 166, 134, 154]
    for (x, value, color, lines), width in zip(cards, widths):
        c.box(x, 78, width, 96, color, radius=14)
        c.text(x + width / 2, 140, value, 38, 700, "on color")
        c.lines(x + width / 2, 226, lines, 15.5, weight=500, color="ink")
    for x, sign in [(197, "x"), (387, "="), (592, "x"), (765, "=")]:
        c.text(x, 137, "×" if sign == "x" else "=", 28, 650, "ink")
    c.phrase(
        298, 296, [("Two features, one formula, for training and for predicting", dict(weight=500, color="soft"))],
        15.5, "middle",
    )
    c.text(775, 296, "One model for the 333 series", 15.5, 500, "soft")


@diagram(
    "point-in-time", 960, 500, "The point-in-time join",
    "A line of time with six Mondays, from October 26 to November 30, 2026. Each Monday has a photo "
    "with the average of 13 weeks that we knew that day: 426.5, 424.7, 451.4, 488.2, 550.8 and "
    "578.0. A question asked on Monday, November 16 gets 488.2, the photo of that day. The two "
    "photos that came after are locked. A question asked on Wednesday, November 11 gets 451.4, the "
    "last photo before it.",
)
def point_in_time(c):
    photos = [("Oct 26", "426.5"), ("Nov 2", "424.7"), ("Nov 9", "451.4"), ("Nov 16", "488.2"),
              ("Nov 23", "550.8"), ("Nov 30", "578.0")]
    step, left, line = 152, 92, 214
    c.text(14, 34, "bottles_avg_13w of Fareway, cream liqueurs, in 2026", 17, 700, align="start", family="code")
    # What came after the second question
    c.box(left + 3 * step + 72, 56, 960 - (left + 3 * step + 72) - 10, 176, "card", radius=12)
    c.text(left + 4.5 * step - 2, 80, "nobody knew this on November 16", 15.5, 600, "soft")
    for number, (day, value) in enumerate(photos):
        x = left + number * step
        known = number <= 3
        used = number in (2, 3)
        c.box(x - 62, 96, 124, 82, ("blue" if used else "blue soft") if known else "node", radius=12)
        ink = "on color" if used else "ink" if known else "soft"
        if known:
            c.text(x, 147, value, 25, 700, ink)
        else:
            c.icon("lock", x - 34, 137, 26, ink, line=1.8)
            c.text(x + 14, 145, value, 21, 600, ink)
        c.arrow((x, 178), (x, 204), head=False, line=2)
        c.circle(x, line, 7, "arrow" if known else "series gray")
        c.text(x, line + 32, day, 16, 650, "ink" if known else "soft")
    c.box(14, line - 1.5, 932, 3, "arrow", radius=1)

    # The two questions
    wednesday = left + 2 * step + step * 2 / 7
    monday = left + 3 * step
    c.circle(wednesday, line, 7, "coral")
    for x, start, width, date, lines, answer in [
        (wednesday, 14, 446, "Wednesday, November 11", ["“How many bottles do they buy per week?”"], "451.4"),
        (monday, 480, 468, "Monday, November 16", ["“How many will they buy in two weeks?”"], "488.2"),
    ]:
        c.arrow((x, 296), (x, 262 if x == monday else 226), color="coral")
        c.box(start, 300, width, 128, "coral soft", radius=12)
        c.icon("message-question", start + 34, 336, 36, "ink", line=1.6)
        c.text(start + 62, 330, "We ask on", 14.5, 500, "soft", "start")
        c.text(start + 62, 352, date, 17.5, 650, align="start")
        c.lines(start + width / 2, 384, lines, 16)
        c.phrase(
            start + width / 2, 414,
            [("the last photo until that day:  ", dict(color="soft")), (answer, dict(weight=700))], 16, "middle",
        )
    c.box(14, 444, 934, 46, "lime soft", radius=12)
    c.logo("feast", 42, 467, 28, "feast")
    c.phrase(
        66, 473,
        [("Feast looks for that photo ", {}), ("227,032 times", dict(weight=700)),
         (", once per question, and takes about one second.", {})], 17,
    )


@diagram(
    "exam", 960, 366, "The exam is about a year that the model hasn't seen",
    "A line of time from November 2020 to November 2026. The model studies the questions of 65 "
    "Mondays, 190,520 in total. Half of the questions of the last of those Mondays, 1,384, got their "
    "answers during the exam, and nobody uses them. The last year is the exam: 14 Mondays and "
    "35,128 questions.",
)
def exam(c):
    left, right, line = 20, 940, 150
    mondays = 79
    step = (right - left) / (mondays - 1)
    # Half of the questions of the Monday between the two boxes belong to neither of them
    c.box(10, 86, left + 63.5 * step - 10, 92, "blue soft", radius=12)
    c.box(left + 64.5 * step, 86, right + 12 - left - 64.5 * step, 92, "yellow soft", radius=12)
    for number in range(mondays):
        x = left + number * step
        color = "blue" if number < 64 else "series gray" if number == 64 else "yellow"
        c.circle(x, line - 18, 4.6, color)
    for year in range(2021, 2027):
        # The first Monday is November 30, 2020, and there is one every four weeks
        x = left + (4.6 + (year - 2021) * 52.18) / 4 * step
        c.box(x, line - 4, 2, 12, "arrow", radius=0)
        c.text(x + 8, line + 10, str(year), 15, 600, "soft", "start")
    c.text(24, 34, "The model studies", 19, 650, align="start")
    c.phrase(24, 62, [("190,520", dict(weight=700)), (" questions, asked on 65 Mondays", {})], 17)
    c.text(936, 34, "The exam", 19, 650, align="end")
    c.phrase(936, 62, [("35,128", dict(weight=700)), (" questions, 14 Mondays", {})], 17, "end")

    x = left + 64 * step
    c.arrow((x, 206), (x, 146), line=2)
    c.box(400, 210, 548, 146, "card", radius=12)
    c.icon("hourglass", 434, 246, 34, "ink", line=1.6)
    c.text(462, 252, "Neither of the two: 1,384 questions", 17, 650, align="start")
    c.lines(
        674, 308,
        ["On October 27 we asked about eight weeks, and four of them", "ended during the exam. On its first day, nobody had",
         "those answers yet."], 15.5, color="soft",
    )
    c.box(10, 210, 374, 146, "coral soft", radius=12)
    c.icon("arrows-diff", 44, 246, 34, "ink", line=1.6)
    c.text(72, 252, "With random rows", 17, 650, align="start")
    c.lines(
        197, 308,
        ["The model would study the second week of", "May, and the exam would ask about the first.",
         "That's cheating."], 15.5, color="soft",
    )


@diagram(
    "late-data", 960, 440, "The data that arrives late",
    "Iowa publishes the sales of November on December 5. An incremental load that already ran on "
    "December 1 only looks for dates after that day, so the rows of November never enter: 1,242 of "
    "25,254 in our experiment. With a window of the last 450 days, all of them enter.",
)
def late_data(c):
    left, right = 180, 936

    def timeline(y, name, lines, window_start, good):
        c.box(10, y, 940, 178, "lime soft" if good else "coral soft", radius=14)
        c.text(30, y + 36, name, 16.5, 700, align="start", family="code")
        c.text(930, y + 36, lines, 16.5, 650, "ink", "end")
        axis = y + 124
        c.box(window_start, y + 58, right - window_start - 2, 84, "lime" if good else "node", radius=8)
        c.box(30, axis + 18, right - 30, 3, "arrow", radius=1)
        ink = "on color" if good else "soft"
        c.text(
            window_start + 14, y + 82, "it looks here: the last 450 days" if good else "it looks here", 15.5, 650, ink,
            "start",
        )
        for number in range(5):
            x = 330 + number * 62
            c.box(x, y + 96, 50, 36, "blue" if good else "coral", radius=8)
            c.text(x + 25, y + 120, f"Nov {2 + number * 7}", 13.5, 650, "on color")
        c.box(712, y + 58, 2.5, 84, "ink", radius=0)
        c.text(704, axis + 42, "Dec 1, last load", 14.5, 600, "ink", "end")
        c.icon("truck-delivery", 832, y + 112, 38, "on color" if good else "ink", line=1.6)
        c.text(832, axis + 42, "Dec 5, they arrive", 14.5, 600)

    timeline(10, "materialize_incremental", "The weeks of November never enter", 716, False)
    timeline(206, "materialize", "All of them enter", 200, True)
    c.lines(
        480, 414,
        ["Each value has the date on which we would have known it. The incremental load looks at that date, so it",
         "doesn't see the rows that arrive later with an old one."], 15.5, color="soft",
    )
