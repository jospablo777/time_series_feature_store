"""
Our system: the four pipelines, the feature store between them, and the checks.
"""
from canvas import diagram


def number(c, x, y, text, color="ink", ink="page"):
    """
    A number inside a circle.
    """
    c.circle(x, y, 17, color)
    c.text(x, y + 6.5, text, 18, 700, ink)


@diagram(
    "system", 1200, 690, "Our system in one picture",
    "The Iowa Data Hub publishes the sales. MageML runs four pipelines, one after the other. The "
    "first one, ingestion, leaves 35.5 million sales in Parquet files: 20 seconds and 1.4 GB of RAM. "
    "The second one, features, takes 7 seconds and 1.1 GB, and fills the feature store, Feast, with "
    "three parts: the catalog, the offline store with the history and the online store with today. "
    "The third one, training, reads the offline store: 20 seconds and 1.6 GB. The fourth one, "
    "prediction, reads the online store: 5 seconds and 0.7 GB. The result is a forecast of 8 weeks "
    "for 333 series, and Purchasing decides what to buy.",
)
def system(c, focus=None):
    """
    The slides use the focus to say where we are. The parts that aren't in the focus fade out.
    """
    def out_of(*parts):
        return c.faded(focus is not None and focus not in parts)

    c.box(182, 12, 836, 666, "panel", radius=20)
    with out_of():
        c.mageml(228, 50, 32)
        c.text(260, 57, "MageML runs the four pipelines", 23, 650, "on panel", "start")

    def pipeline(x, y, color, position, name, logos, lines):
        c.box(x, y, 236, 196, color, radius=14)
        number(c, x + 32, y + 36, position, "on color", color)
        c.text(x + 60, y + 44, name, 24, 700, "on color", "start")
        for place, logo in enumerate(logos):
            c.logo(logo, x + 44 + place * 62, y + 98, 46 if logo != "polars" else 58, "on color")
        for row, line in enumerate(lines):
            c.text(x + 20, y + 150 + row * 27, line, 19, 600 if row == 0 else 500, "on color", "start")

    with out_of("sales"):
        c.box(12, 111, 140, 150, "node", radius=14)
        c.icon("cloud-down", 82, 159, 58, line=1.5)
        c.lines(82, 223, ["Iowa", "Data Hub"], 20, 1.15, weight=650)
        c.arrow((157, 186), (200, 186), line=3.5)
        pipeline(206, 88, "coral", "1", "Ingestion", ["python", "polars"], ["35.5 million sales", "20 s, 1.4 GB of RAM"])
    with out_of("sales", "features"):
        c.arrow((324, 290), (324, 376), color="on panel arrow", line=3.5)
        c.logo("apacheparquet", 353, 333, 32, "on panel")
        c.text(379, 339, "Parquet", 18, 600, "on panel", "start")
    with out_of("features"):
        pipeline(206, 382, "blue", "2", "Features", ["duckdb", "polars"], ["23 features", "7 s, 1.1 GB of RAM"])
        c.arrow((446, 500), (483, 500), color="on panel arrow", line=3.5)

    with out_of("store"):
        c.box(489, 88, 222, 490, "lime", radius=16)
        c.logo("feast", 533, 130, 46, "#0B4FA8")
        c.text(565, 139, "Feast", 27, 700, "on color", "start")
        parts = [
            (172, "history", "Offline store", "every Monday since 2012"),
            (306, "books", "Catalog", "what each one means"),
            (440, "bolt", "Online store", "the values of today"),
        ]
        for y, icon, name, note in parts:
            c.box(503, y, 194, 122, "white", radius=12)
            c.icon(icon, 600, y + 34, 38, line=1.7)
            c.text(600, y + 78, name, 21, 650)
            c.text(600, y + 103, note, 15, 500, "soft")

    with out_of("training"):
        c.arrow((715, 206), (752, 206), color="on panel arrow", line=3.5)
        pipeline(758, 88, "lavender", "3", "Training", ["python", "mlflow"], ["227,032 questions", "20 s, 1.6 GB of RAM"])
    with out_of("training", "prediction"):
        c.arrow((876, 290), (876, 376), color="on panel arrow", line=3.5)
        c.icon("trophy", 906, 333, 32, "on panel", line=1.7)
        c.text(931, 339, "model", 18, 600, "on panel", "start")
    with out_of("prediction"):
        c.arrow((715, 500), (752, 500), color="on panel arrow", line=3.5)
        pipeline(758, 382, "yellow", "4", "Prediction", ["python", "polars"], ["2,664 forecasts", "5 s, 0.7 GB of RAM"])
        c.arrow((998, 480), (1040, 480), line=3.5)
        c.box(1048, 396, 140, 168, "yellow soft", radius=14)
        c.icon("chart-line", 1118, 440, 58, line=1.6)
        c.lines(1118, 512, ["333 series,", "8 weeks", "ahead"], 18.5, 1.25, weight=600)
        c.arrow((1118, 388), (1118, 270), line=3.5)
        c.box(1048, 111, 140, 150, "node", radius=14)
        c.icon("basket", 1118, 157, 56, line=1.6)
        c.lines(1118, 223, ["Purchasing", "decides"], 19, 1.2, weight=650)

    with out_of():
        for x, icon, line in [(206, "test-pipe", "67 tests. If one fails, the rest waits"),
                              (610, "calendar-time", "Every morning it looks for new sales")]:
            c.icon(icon, x + 16, 633, 30, "on panel", line=1.7)
            c.text(x + 42, 640, line, 19, 500, "on panel", "start")


@diagram(
    "two-questions", 960, 440, "Two questions, two stores",
    "Training asks about the past: what did we know about Fareway on December 22, 2025? The offline "
    "store keeps the values of each Monday and answers 652.7 bottles per week, in 51 milliseconds. "
    "Prediction asks about today, and the online store only keeps the last value: 578.0, in 1.3 "
    "milliseconds.",
)
def two_questions(c):
    def panel(x, color, title, question, store, note, time):
        c.box(x, 10, 462, 420, f"{color} soft", radius=16)
        c.text(x + 24, 46, title, 20, 650, align="start")
        c.box(x + 20, 62, 422, 62, "white", radius=12)
        c.icon("message-question", x + 50, 93, 32, line=1.7)
        c.lines(x + 252, 93, question, 16, 1.3)
        c.text(x + 24, 384, store, 19, 700, align="start")
        c.text(x + 24, 410, note, 15.5, 500, "soft", "start")
        c.text(x + 442, 388, time, 27, 700, align="end")
        c.text(x + 442, 410, "per answer", 15, 500, "soft", "end")

    panel(
        10, "lavender", "Training asks about the past",
        ["What did we know about Fareway", "on December 22, 2025?"],
        "Offline store", "the value of each Monday, in Parquet", "51 ms",
    )
    mondays = [("Dec 8", ""), ("Dec 15", ""), ("Dec 22", "652.7"), ("Dec 29", ""), ("Jan 5", "")]
    for place, (day, value) in enumerate(mondays):
        x = 34 + place * 84
        asked = value != ""
        c.box(x, 158 if asked else 178, 78, 172 if asked else 132, "lavender" if asked else "node", radius=12)
        ink = "on color" if asked else "soft"
        c.text(x + 39, 190 if asked else 208, day, 15.5, 650, ink)
        if asked:
            c.text(x + 39, 250, value, 22, 700, ink)
            c.lines(x + 39, 290, ["bottles", "per week"], 14, 1.25, weight=600, color=ink)
        else:
            for row in range(3):
                c.box(x + 16, 228 + row * 20, 46, 7, "series gray", radius=3)

    panel(
        488, "yellow", "Prediction asks about today",
        ["What do we know about", "Fareway today?"],
        "Online store", "only the last value, in SQLite", "1.3 ms",
    )
    c.box(594, 158, 250, 172, "yellow", radius=14)
    c.icon("bolt", 640, 244, 58, "on color", line=1.6)
    c.text(746, 204, "Nov 30, 2026", 16.5, 650, "on color")
    c.text(746, 256, "578.0", 34, 700, "on color")
    c.text(746, 288, "bottles per week", 15.5, 600, "on color")


@diagram(
    "workers", 960, 470, "Two environments in the same pipeline",
    "On the left, the environment of the project, with pandas 3.1, Polars 2.2, DuckDB 2.0, LightGBM "
    "and MLflow. On the right, the worker of Feast, with pandas 2.3, DuckDB 1.5 and Feast 0.69, and "
    "a limit of 2 GB of RAM. MageML sends the table of a block to the worker and brings the result "
    "back.",
)
def workers(c):
    def environment(x, color, title, note, packages, blocks, icon):
        c.box(x, 10, 372, 372, f"{color} soft", radius=16)
        c.icon(icon, x + 36, 46, 34, line=1.6)
        c.text(x + 62, 46, title, 18, 650, align="start")
        c.text(x + 62, 67, note, 14.5, 500, "soft", "start")
        left, y = x + 20, 104
        for package in packages:
            width = c.measure(package, 15, 600) + 24
            if left + width > x + 356:
                left, y = x + 20, y + 38
            c.pill(left, y, package, color, 15, "on color", "start")
            left += width + 8
        for place, block in enumerate(blocks):
            y = 176 + place * 40
            c.box(x + 20, y, 332, 33, "white", radius=8)
            c.text(x + 36, y + 22, block, 14.5, 600, align="start", family="code")

    environment(
        10, "blue", "The environment of the project", "31 of the 36 blocks",
        ["pandas 3.1", "Polars 2.2", "DuckDB 2.0", "LightGBM 4.7", "MLflow 3.19"],
        ["compute_sales_history", "export_features", "split_by_time", "evaluate_model", "predict_sales"], "stack-2",
    )
    environment(
        578, "lime", "The worker of Feast", "5 blocks, and 2 GB of RAM at most",
        ["Feast 0.69", "pandas 2.3", "DuckDB 1.5"],
        ["apply_feature_definitions", "materialize_features", "compare_stores", "get_training_set",
         "get_online_features"], "package",
    )
    for y, icon, line in [(170, "table", "the questions"), (270, "table", "and their features")]:
        c.icon(icon, 480, y, 40, line=1.6)
        c.text(480, y + 42, line, 15, 600, "soft")
    c.arrow((396, 170), (448, 170), head=False)
    c.arrow((512, 170), (566, 170))
    c.arrow((564, 270), (512, 270), head=False)
    c.arrow((448, 270), (394, 270))
    c.box(10, 396, 940, 64, "card", radius=12)
    c.icon("bulb", 44, 428, 34, line=1.6)
    c.lines(
        500, 428,
        ["Feast still needs pandas 2, and our project already uses pandas 3. With a worker, each part has the",
         "version it needs, and MageML carries the tables between them."], 16,
    )


BLOCKS = {
    "Data loader": ("#4877FF", "white", "download"),
    "Custom": ("#00A9C0", "white", "box"),
    "Transformer": ("#7D55EC", "white", "transform"),
    "Data exporter": ("#FFCC19", "#172243", "upload"),
}


def block(c, x, y, width, name, kind, worker=False):
    """
    A block with the colors it has in the editor of MageML. The ones that run in the worker carry
    the logo of Feast.
    """
    color, ink, icon = BLOCKS[kind]
    c.box(x, y, width, 54, "white", radius=8, stroke=color)
    c.box(x + 9, y + 9, 36, 36, color, radius=6)
    c.icon(icon, x + 27, y + 27, 24, ink if ink != "white" else "#FFFFFF", line=1.8)
    c.text(x + 55, y + 24, name, 13.5, 600, "ink", "start", "code")
    c.text(x + 55, y + 42, kind, 13, 500, "soft", "start")
    if worker:
        c.logo("feast", x + width - 20, y + 38, 19, "feast")


def legend(c, x, y, text="It runs in the worker of Feast"):
    c.logo("feast", x, y - 5, 20, "feast")
    c.text(x + 18, y, text, 15, 500, "soft", "start")


@diagram(
    "dag-features", 960, 560, "The blocks of fill_feature_store",
    "get_weekly_data feeds export_weekly_sales, compute_sales_history and compute_last_year_sales. "
    "get_holidays, add_drinking_holidays and compute_weekly_calendar_features go one after the "
    "other. The features meet in export_features, and then come, in the worker of Feast, "
    "apply_feature_definitions and materialize_features, then get_weeks_to_forecast, and in the "
    "worker again compare_stores.",
)
def dag_features(c):
    c.text(14, 28, "What they bought", 17, 650, "soft", "start")
    block(c, 14, 44, 266, "get_weekly_data", "Data loader")
    block(c, 342, 44, 290, "export_weekly_sales", "Data exporter")
    block(c, 342, 114, 290, "compute_sales_history", "Transformer")
    block(c, 342, 184, 290, "compute_last_year_sales", "Transformer")
    c.arrow((280, 71), (334, 71), line=2.5)
    for y in (141, 211):
        c.arrow((280, 71), (306, 71), (306, y), (334, y), line=2.5)

    c.text(14, 276, "What the calendar says", 17, 650, "soft", "start")
    block(c, 14, 292, 266, "get_holidays", "Data loader")
    block(c, 14, 378, 266, "add_drinking_holidays", "Transformer")
    block(c, 14, 464, 324, "compute_weekly_calendar_features", "Transformer")
    c.arrow((147, 346), (147, 370), line=2.5)
    c.arrow((147, 432), (147, 456), line=2.5)

    c.text(680, 158, "The feature store", 17, 650, "soft", "start")
    chain = [
        ("export_features", "Data exporter", False), ("apply_feature_definitions", "Custom", True),
        ("materialize_features", "Data exporter", True), ("get_weeks_to_forecast", "Data loader", False),
        ("compare_stores", "Custom", True),
    ]
    for place, (name, kind, worker) in enumerate(chain):
        y = 174 + place * 76
        block(c, 680, y, 270, name, kind, worker)
        if place:
            c.arrow((815, y - 20), (815, y - 4), line=2.5)
    c.arrow((632, 141), (656, 141), (656, 201), (672, 201), line=2.5, head=False)
    c.arrow((632, 211), (656, 211), (656, 201), (672, 201), line=2.5, head=False, corner=4)
    c.arrow((338, 491), (656, 491), (656, 201), (672, 201), line=2.5)
    legend(c, 356, 548)


@diagram(
    "dag-training", 960, 262, "The blocks of train_weekly_sales",
    "get_training_rows, split_by_time, get_training_set in the worker of Feast, evaluate_model, "
    "compare_with_baselines and register_model, one after the other. register_model also receives "
    "the table of get_training_set.",
)
def dag_training(c):
    top = [("get_training_rows", "Data loader", False), ("split_by_time", "Transformer", False),
           ("get_training_set", "Transformer", True)]
    bottom = [("evaluate_model", "Transformer", False), ("compare_with_baselines", "Transformer", False),
              ("register_model", "Data exporter", False)]
    for place, (name, kind, worker) in enumerate(top):
        x = 14 + place * 322
        block(c, x, 14, 286, name, kind, worker)
        if place:
            c.arrow((x - 36, 41), (x - 8, 41), line=2.5)
    for place, (name, kind, worker) in enumerate(bottom):
        x = 14 + place * 322
        block(c, x, 152, 286, name, kind, worker)
        if place:
            c.arrow((x - 36, 179), (x - 8, 179), line=2.5)
    c.arrow((801, 68), (801, 110), (157, 110), (157, 144), line=2.5)
    c.arrow((801, 68), (801, 144), line=2.5)
    legend(c, 28, 248)


@diagram(
    "dag-prediction", 960, 330, "The blocks of predict_weekly_sales",
    "get_champion feeds check_feature_definitions and get_online_features, which also needs "
    "get_weeks_to_forecast and runs in the worker of Feast. Both go to predict_sales, and then come "
    "export_forecast and compare_with_reality.",
)
def dag_prediction(c):
    block(c, 14, 14, 276, "get_champion", "Data loader")
    block(c, 14, 134, 276, "get_weeks_to_forecast", "Data loader")
    block(c, 344, 14, 280, "check_feature_definitions", "Custom")
    block(c, 344, 134, 280, "get_online_features", "Transformer", True)
    c.arrow((290, 41), (336, 41), line=2.5)
    c.arrow((290, 41), (314, 41), (314, 152), (336, 152), line=2.5)
    c.arrow((290, 170), (336, 170), line=2.5)
    block(c, 682, 74, 264, "predict_sales", "Transformer")
    c.arrow((624, 41), (652, 41), (652, 92), (674, 92), line=2.5)
    c.arrow((624, 161), (652, 161), (652, 110), (674, 110), line=2.5)
    block(c, 682, 164, 264, "export_forecast", "Data exporter")
    block(c, 682, 254, 264, "compare_with_reality", "Custom")
    c.arrow((814, 128), (814, 156), line=2.5)
    c.arrow((814, 218), (814, 246), line=2.5)
    legend(c, 28, 290)


@diagram(
    "release", 960, 470, "A new model has to win its place",
    "The champion is version 2, and it missed 13.5 of each 100 bottles. The challenger is version 3. "
    "It has to pass three rules: miss 16 of each 100 or fewer and no more than half a point above "
    "the champion, beat the first guess by 10 percent or more, and take an exam of 20,000 questions "
    "or more. If it passes, it becomes the champion. If it fails, the champion stays.",
)
def release(c):
    c.box(10, 10, 240, 196, "yellow soft", radius=16)
    c.icon("trophy", 130, 62, 66, line=1.5)
    c.text(130, 126, "The champion", 19, 650)
    c.text(130, 152, "version 2", 16, 500, "soft")
    c.text(130, 184, "misses 13.5 of 100", 16.5, 600)
    c.box(10, 264, 240, 196, "lavender soft", radius=16)
    c.icon("school", 130, 316, 66, line=1.5)
    c.text(130, 380, "The challenger", 19, 650)
    c.text(130, 406, "version 3", 16, 500, "soft")
    c.text(130, 438, "just finished its exam", 16.5, 600)
    c.arrow((254, 362), (286, 362), (286, 238), (314, 238))

    c.box(322, 10, 380, 450, "card", radius=16)
    c.icon("list-check", 356, 46, 34, line=1.7)
    c.text(382, 52, "releases/weekly_sales.yaml", 16, 700, align="start", family="code")
    rules = [
        ("wape", "It misses 16 of each 100 bottles or fewer,", "at most half a point above the champion"),
        ("improvement", "It beats the first guess by 10% or more.", "Without that, we don't need a model"),
        ("exam_rows", "Its exam had 20,000 questions or more.", "A short exam says little"),
    ]
    for place, (name, line, note) in enumerate(rules):
        y = 82 + place * 122
        c.box(338, y, 348, 110, "white", radius=12)
        c.check(366, y + 30, 28)
        c.text(390, y + 36, name, 16.5, 700, align="start", family="code")
        c.text(354, y + 68, line, 15, 600, align="start")
        c.text(354, y + 91, note, 13.8, 500, "soft", "start")

    c.arrow((706, 120), (742, 120), color="green")
    c.box(750, 34, 200, 176, "lime", radius=16)
    c.icon("circle-check", 850, 78, 52, "on color", line=1.8)
    c.text(850, 130, "It passes the three", 17, 700, "on color")
    c.lines(850, 172, ["It is the new champion,", "and predicts tomorrow"], 15.5, 1.35, weight=500, color="on color")
    c.arrow((706, 350), (742, 350), color="red")
    c.box(750, 264, 200, 176, "coral soft", radius=16)
    c.icon("hand-stop", 850, 308, 52, line=1.6)
    c.text(850, 360, "It fails one", 17, 700)
    c.lines(850, 402, ["The champion stays, and", "nobody has to run"], 15.5, 1.35)


@diagram(
    "fingerprint", 960, 470, "We save how the features of a model were calculated",
    "When we train, we take a fingerprint of the 13 features and save it with the model. Before we "
    "predict, we take it again and compare. If they are the same, the prediction continues. In our "
    "test we changed a 2 for an 8 in the formula of first_guess, and the prediction stopped with "
    "the message: first_guess, its transformation code changed.",
)
def fingerprint(c):
    c.box(10, 10, 462, 262, "lavender soft", radius=16)
    c.icon("school", 44, 44, 34, line=1.6)
    c.text(70, 50, "When we train", 20, 650, align="start")
    c.box(488, 10, 462, 262, "yellow soft", radius=16)
    c.icon("chart-line", 522, 44, 34, line=1.6)
    c.text(548, 50, "When we predict", 20, 650, align="start")

    def formula(x, value, color):
        c.box(x, 74, 422, 74, "white", radius=10)
        for y, before, after in [(104, "season = (last_year_avg_3w + ", ") /"), (132, "         (last_year_avg_13w + ", ")")]:
            c.text(x + 18, y, before, 14.5, 600, align="start", family="code")
            place = x + 18 + c.measure(before, 14.5, 600, "code")
            width = c.measure(value, 14.5, 700, "code")
            c.box(place - 4, y - 14, width + 8, 19, color, radius=5)
            c.text(place, y, value, 14.5, 700, "on color", "start", "code")
            c.text(place + width + 4, y, after, 14.5, 600, align="start", family="code")

    formula(30, "2", "lime")
    formula(508, "8", "coral")
    for x, code, color, note in [(30, "f64785bb", "lime", "it goes with the model to MLflow"),
                                 (508, "5e122a42", "coral", "from today's definitions")]:
        c.icon("fingerprint", x + 40, 206, 62, line=1.4)
        c.pill(x + 90, 192, code, color, 17, "on color", "start", family="code")
        c.text(x + 92, 230, note, 15.5, 500, "soft", "start")

    c.arrow((241, 278), (241, 312), (396, 312), (396, 330))
    c.arrow((719, 278), (719, 312), (564, 312), (564, 330))
    c.box(290, 338, 380, 122, "coral soft", radius=16, stroke="red", line=2.5)
    c.icon("hand-stop", 330, 398, 50, "red", line=1.7)
    c.text(364, 380, "They are different, so it stops", 17.5, 700, align="start")
    c.lines(503, 418, ["first_guess: its transformation", "code changed"], 14.5, 1.4, weight=600, family="code")
    c.box(10, 338, 264, 122, "lime soft", radius=16)
    c.check(44, 372, 30)
    c.text(68, 378, "If they are the same", 16.5, 650, align="start")
    c.lines(142, 420, ["the prediction continues, as", "it does every day"], 15.5, color="soft")
    c.box(686, 338, 264, 122, "card", radius=16)
    c.icon("bulb", 720, 372, 32, line=1.6)
    c.text(744, 378, "Without this", 16.5, 650, align="start")
    c.lines(818, 420, ["we would get a wrong forecast", "and no error at all"], 15.5, color="soft")


@diagram(
    "chain", 960, 380, "The pipelines start each other",
    "Every day at 1 in the afternoon, UTC, the ingestion asks Iowa if there are new sales. When it "
    "finishes, the features start, and then the prediction. On a day without news they take 42 "
    "seconds in total. On the "
    "10th of each month, the training runs, and the release rules decide if the new model becomes "
    "the champion.",
)
def chain(c):
    c.box(10, 10, 940, 206, "card", radius=16)
    c.icon("calendar-time", 46, 48, 38, line=1.6)
    c.text(74, 46, "Every day", 20, 650, align="start")
    c.text(74, 68, "13:00 UTC, 7 in the morning in Iowa", 15, 500, "soft", "start")
    c.phrase(930, 50, [("42 seconds", dict(weight=700)), (" in total, when Iowa has no news", dict(color="soft"))], 16, "end")
    steps = [
        ("1", "Ingestion", "coral", "looks for new sales", "6 s"),
        ("2", "Features", "blue", "after the sales", "11 s"),
        ("4", "Prediction", "yellow", "after the features", "9 s"),
    ]
    for place, (position, name, color, note, time) in enumerate(steps):
        x = 30 + place * 306
        c.box(x, 92, 270, 104, color, radius=14)
        number(c, x + 32, 128, position, "on color", color)
        c.text(x + 60, 135, name, 21, 700, "on color", "start")
        c.text(x + 20, 176, note, 15.5, 500, "on color", "start")
        c.text(x + 252, 176, time, 15.5, 700, "on color", "end")
        if place:
            c.arrow((x - 32, 144), (x - 6, 144))
    c.box(10, 232, 940, 138, "lavender soft", radius=16)
    c.icon("calendar-month", 46, 270, 38, line=1.6)
    c.text(74, 268, "On the 10th", 20, 650, align="start")
    c.text(74, 290, "Iowa publishes in the first days", 15, 500, "soft", "start")
    c.text(74, 310, "of each month", 15, 500, "soft", "start")
    c.box(336, 250, 270, 102, "lavender", radius=14)
    number(c, 368, 286, "3", "on color", "lavender")
    c.text(396, 293, "Training", 21, 700, "on color", "start")
    c.text(356, 334, "a new challenger", 15.5, 500, "on color", "start")
    c.text(588, 334, "20 s", 15.5, 700, "on color", "end")
    c.arrow((610, 301), (636, 301))
    c.box(642, 250, 290, 102, "white", radius=14)
    c.icon("trophy", 680, 301, 42, line=1.6)
    c.lines(816, 301, ["The release rules decide", "if it is the new champion"], 15.5, weight=600)
    c.arrow((790, 246), (790, 202), dash="2 8", line=3)


@diagram(
    "terminal", 960, 414, "The prediction in the terminal",
    "A terminal with the output of the prediction. Version 3 of the model missed 13.5 of each 100 "
    "bottles in its exam. 13 features compared and 0 differences. 2,664 rows with their 13 "
    "features. We expect 584,009 bottles in the first week. The weeks of our forecasts haven't "
    "ended yet, so there is nothing to compare. 9 tests in 7 blocks, all passed.",
)
def terminal(c):
    c.box(2, 2, 956, 410, "screen", radius=12, stroke="screen edge")
    for x, color in [(28, "#FF6F61"), (50, "#FFD966"), (72, "#A8D44C")]:
        c.circle(x, 26, 7, color)
    c.text(480, 31, "uv run mage run . predict_weekly_sales", 14, 500, "screen soft", family="code")

    column = 8.4  # the width of a letter of our code font with size 14

    def write(row, *pieces):
        x = 24
        for text, color, weight in pieces:
            c.text(x, 72 + row * 24, text, 14, weight, color, "start", "code")
            x += column * len(text)

    messages = [
        ("1/7", "get_champion", "Version 3 of weekly_sales. In its exam it missed 13.5 of each 100 bottles."),
        ("2/7", "check_feature_definitions", "13 features compared, and 0 differences."),
        ("3/7", "get_weeks_to_forecast", "333 series, from the week of 2026-11-30 to 2027-01-18."),
        ("4/7", "get_online_features", "2,664 rows with their 13 features."),
        ("5/7", "predict_sales", "We expect 584,009 bottles in the first week."),
        ("6/7", "export_forecast", "2,664 forecasts in 2026-11-30.parquet."),
        ("7/7", "compare_with_reality", "The weeks of our forecasts haven't ended yet."),
    ]
    for row, (position, name, text) in enumerate(messages):
        write(row, (f"{position} ", "screen cyan", 700), (f"{name}  ", "screen text", 700), (text, "screen text", 400))
    write(8, ("Block                       Seconds  Tests", "screen soft", 500))
    for row, (name, seconds, tests) in enumerate([
        ("get_online_features", "1.84", "2/2"), ("predict_sales", "0.52", "2/2"), ("compare_with_reality", "0.01", "1/1"),
    ]):
        write(9 + row, (f"{name:<28}{seconds:>7}  ", "screen text", 400), (f"{tests} passed", "screen green", 700))
    write(13, ("9 tests in 7 blocks, all passed.", "screen green", 700), ("  Pipeline run completed.", "screen text", 400))


@diagram(
    "folders", 960, 430, "What is in each folder",
    "data_movement_and_transformation has the four MageML pipelines. feature_store has the "
    "definitions of Feast. ml_dev_and_experimentation has the notebooks. data has the files that "
    "the pipelines write. communication has this tutorial and the presentation, and benchmarks has "
    "our measurements.",
)
def folders(c):
    items = [
        ("coral", "data_movement_and_transformation", "The four pipelines of MageML, and their blocks", "mageml"),
        ("lime", "feature_store", "What each feature means. It is also the worker of Feast", "feast"),
        ("lavender", "ml_dev_and_experimentation", "Notebooks to try ideas with the same features", "jupyter"),
        ("yellow", "data", "What the pipelines write: sales, features and forecasts", "apacheparquet"),
        ("blue", "communication", "This tutorial, the presentation and their drawings", "presentation"),
        ("card", "benchmarks", "How we measured the seconds and the RAM", "gauge"),
    ]
    c.icon("folder-open", 34, 30, 34, line=1.6)
    c.text(60, 37, "time_series_feature_store", 18, 700, align="start", family="code")
    c.arrow((34, 52), (34, 397), line=2, head=False)
    for place, (color, name, note, mark) in enumerate(items):
        y = 62 + place * 61
        c.arrow((34, y + 26), (62, y + 26), line=2, head=False)
        c.box(66, y, 882, 52, f"{color} soft" if color != "card" else "card", radius=10)
        if mark == "mageml":
            c.mageml(98, y + 26, 22)
        elif mark in ("feast", "jupyter", "apacheparquet"):
            c.logo(mark, 98, y + 26, 28, "feast" if mark == "feast" else "ink")
        else:
            c.icon(mark, 98, y + 26, 30, line=1.6)
        c.text(126, y + 32, name, 15.5, 700, align="start", family="code")
        c.text(446, y + 32, note, 15.5, 500, "soft", "start")


@diagram(
    "mageml-feast", 960, 830, "What MageML does, what Feast does",
    "Nine moments in the life of a feature, and who takes care of each one. MageML calculates the "
    "features from 35.5 million sales and tests them. Feast writes their definitions in the catalog "
    "and loads the last values into the online store. MageML compares both stores. Feast joins the "
    "227,032 questions with what we knew that day. MageML trains, saves the fingerprint of the "
    "features and applies the release rules. Feast answers with the values of today. MageML "
    "compares the forecast with the reality when the week ends.",
)
def mageml_feast(c):
    c.box(10, 10, 452, 60, "lavender soft", radius=14)
    c.mageml(50, 40, 30)
    c.text(82, 36, "MageML", 20, 700, align="start")
    c.text(82, 57, "calculates, tests, decides when", 15, 500, "soft", "start")
    c.box(498, 10, 452, 60, "blue soft", radius=14)
    c.logo("feast", 534, 40, 34, "feast")
    c.text(564, 36, "Feast", 20, 700, align="start")
    c.text(564, 57, "keeps values, joins by date, answers", 15, 500, "soft", "start")

    steps = [
        ("m", "transform", "Calculates the features", "35.5 million sales become three small tables"),
        ("m", "test-pipe", "Tests them", "17 tests. A wrong value stops here"),
        ("f", "books", "Writes the definitions in the catalog", "feast apply: 23 features, each with its meaning"),
        ("f", "bolt", "Loads the last values", "materialize: from Parquet to the online store, 1 s"),
        ("m", "arrows-diff", "Compares both stores", "13 features in 2,664 rows, and 0 differences"),
        ("f", "history", "Joins each question with its date", "227,032 questions, with what we knew that day"),
        ("m", "school", "Trains, and saves the fingerprint", "The release rules decide if the model can work"),
        ("f", "message-question", "Answers with the values of today", "1.3 ms per customer, with the same formula"),
        ("m", "clipboard-check", "Compares with the reality", "Weeks later, we see how many bottles we missed"),
    ]
    top, step = 86, 82
    c.box(478.5, top, 3, step * len(steps) - 8, "node", radius=1)
    for place, (who, icon, title, note) in enumerate(steps):
        y = top + place * step
        middle = y + 36
        mine = who == "m"
        x = 10 if mine else 516
        c.box(x, y, 434, 72, "white" if c.dark else "card", radius=12)
        c.box(x if mine else x + 428, y + 12, 6, 48, "lavender" if mine else "feast", radius=3)
        c.icon(icon, x + 44, middle, 36, line=1.6)
        c.text(x + 76, y + 31, title, 17, 650, align="start")
        c.text(x + 76, y + 54, note, 14, 500, "soft", "start")
        c.box(446 if mine else 494, middle - 1.5, 20, 3, "node", radius=1)
        number(c, 480, middle, str(place + 1), "lavender" if mine else "feast", "on color" if mine else "#FFFFFF")


@diagram(
    "opportunities", 960, 610, "Where this system can grow",
    "In the center, what we have today: a forecast each month, 8 weeks ahead. Around it, six ideas. "
    "Answers for an app, with feast serve: 4.2 milliseconds per customer. Sales that arrive every "
    "minute, with a stream and push: 3.8 milliseconds. One map for both tools, with OpenLineage: the "
    "blocks, the views and the service. A watch over each feature, with feast monitor: 0.6 seconds. Corrections of old "
    "data, with a second date. Bigger stores, changing one file.",
)
def opportunities(c):
    ideas = [
        (10, 10, "coral", "device-laptop", "Answers for an app", "4.2 ms", ["feast serve gives the features to", "an application, one by one"]),
        (330, 10, "blue", "broadcast", "Sales every minute", "3.8 ms", ["a stream of MageML pushes each", "sale to the online store"]),
        (650, 10, "lavender", "map-2", "One map for both tools", "1 page", ["the blocks, the views and the", "service, with OpenLineage"]),
        (10, 416, "yellow", "gauge", "A watch on each feature", "0.6 s", ["feast monitor counts how the", "values are distributed"]),
        (330, 416, "lime", "history", "Corrections of old data", "2 dates", ["when it happened, and when", "we wrote it"]),
        (650, 416, "coral", "database", "Bigger stores", "1 file", ["feature_store.yaml changes, and", "the definitions stay"]),
    ]
    c.box(250, 226, 460, 158, "panel", radius=18)
    c.mageml(294, 272, 34)
    c.logo("feast", 352, 272, 40, "#4C9BFF")
    c.text(384, 268, "What we have today", 20, 700, "on panel", "start")
    c.text(384, 292, "four pipelines and a feature store", 15.5, 500, "on panel", "start")
    c.lines(480, 342, ["Once a month, 8 weeks ahead, for 333 series,", "on a laptop and with less than 2 GB of RAM"], 16, 1.4, color="on panel")
    for x, y, color, icon, title, value, lines in ideas:
        above = y < 200
        c.box(x, y, 300, 184, f"{color} soft", radius=16)
        c.icon(icon, x + 38, y + 38, 38, line=1.6)
        c.text(x + 66, y + 45, title, 17.5, 650, align="start")
        c.text(x + 150, y + 104, value, 34, 700)
        c.lines(x + 150, y + 145, lines, 15, 1.35, color="soft")
        edge = y + 184 if above else y
        center = x + 150
        near = min(max(center, 300), 660)
        c.arrow((near, 222 if above else 388), (near, edge + 6 if above else edge - 6), line=2.5, dash="2 8")


@diagram(
    "definitions", 960, 520, "What we define in Feast, and how it fits together",
    "Three Parquet files are the sources. Each one goes to a feature view: sales_history, with 7 "
    "features of a brand and a liquor; last_year_sales, with 3 features of a brand, a liquor and a "
    "week; and weekly_calendar, with 6 features of a week. The view first_guess has no file: it takes "
    "the first two and calculates 7 features when somebody asks. The service weekly_sales_v1 has 13 "
    "features: the 7 of first_guess, 2 of sales_history and 4 of weekly_calendar. Our model asks for "
    "that service when it learns and when it predicts.",
)
def definitions(c):
    titles = [
        (10, "Sources", "where the values are"), (226, "Feature views", "what they are about"),
        (508, "On demand", "when somebody asks"), (736, "Feature service", "the list of a model"),
    ]
    for x, title, note in titles:
        c.text(x, 28, title, 19, 650, align="start")
        c.text(x, 50, note, 15, 500, "soft", "start")

    entity = {"brand": "building-store", "liquor": "bottle", "week": "calendar-event"}
    views = [
        (72, "sales_history", "7 features", ["brand", "liquor"]),
        (212, "last_year_sales", "3 features", ["brand", "liquor", "week"]),
        (352, "weekly_calendar", "6 features", ["week"]),
    ]
    for y, name, features, who in views:
        c.box(10, y + 22, 168, 76, "coral soft", radius=12)
        c.logo("apacheparquet", 94, y + 46, 28)
        c.text(94, y + 84, name, 14.5, 600, family="code")
        c.arrow((182, y + 60), (218, y + 60))
        c.box(226, y, 234, 120, "blue soft", radius=14)
        c.text(240, y + 32, name, 16, 700, align="start", family="code")
        c.text(240, y + 56, features, 15, 500, "soft", "start")
        x = 238
        for one in who:
            width = c.measure(one, 13, 600) + 31
            c.box(x, y + 74, width, 28, "coral", radius=14)
            c.icon(entity[one], x + 14, y + 88, 17, "on color", line=1.9)
            c.text(x + 24, y + 92.5, one, 13, 600, "on color", "start")
            x += width + 4

    c.box(508, 172, 184, 130, "lime", radius=14)
    c.text(524, 206, "first_guess", 16, 700, "on color", "start", "code")
    c.text(524, 230, "7 features", 15, 500, "on color", "start")
    c.lines(600, 266, ["the guess, the season,", "and five comparisons"], 14.5, 1.35, color="on color")
    c.arrow((464, 172), (484, 172), (484, 214), (502, 214))
    c.arrow((464, 292), (484, 292), (484, 260), (502, 260))

    c.box(736, 72, 214, 400, "yellow", radius=14)
    c.icon("list-check", 766, 99, 28, "on color", line=1.8)
    c.text(786, 105, "weekly_sales_v1", 15.5, 700, "on color", "start", "code")
    for y, number_of, name in [(147, "2", "sales_history"), (240, "7", "first_guess"), (412, "4", "weekly_calendar")]:
        c.circle(766, y - 3, 15, "on color")
        c.text(766, y + 3, number_of, 16, 700, "yellow")
        c.text(790, y + 2, name, 14.5, 600, "on color", "start", "code")
    c.box(752, 278, 182, 96, "white", radius=12)
    c.text(843, 320, "13 features", 21, 700)
    c.text(843, 348, "to train and to predict", 14.5, 500, "soft")
    c.arrow((464, 144), (728, 144))
    c.arrow((696, 237), (728, 237))
    c.arrow((464, 409), (728, 409))
    c.text(480, 508, "The entities say who: a brand, a type of liquor, and the week that we want to forecast", 15.5, 500, "soft")
