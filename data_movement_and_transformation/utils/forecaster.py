"""
Our model, in three functions. We use them to train, to evaluate and to predict, so the three moments
work in the same way.
"""
import lightgbm as lgb

# These columns travel with our data, and the model can't use them. The first two say which week it is
# (the model already has the calendar), and the other two are the answer and who can see it.
NOT_FOR_THE_MODEL = ["week", "event_timestamp", "bottles", "split"]

PARAMETERS = {
    # The error we count is the number of bottles between the forecast and the reality
    "objective": "l1",
    "learning_rate": 0.05,
    "num_leaves": 63,
    # A leaf needs 100 examples, so the model can't learn by heart what one customer did one week
    "min_data_in_leaf": 100,
    # Each tree sees 70% of the features and 80% of the rows, and the trees end up being different
    "feature_fraction": 0.7,
    "bagging_fraction": 0.8,
    "bagging_freq": 1,
    # With the same data we want the same model, today and next year
    "seed": 7,
    "deterministic": True,
    "force_col_wise": True,
    "verbose": -1,
}
TREES = 300


def model_inputs(data):
    """
    Keeps the columns the model can use.

    LightGBM works with categories, so the brand and the type of liquor go as they are. In 2025 we
    created 52 columns of zeros and ones to say the same.

    Args:
        data (pd.DataFrame): the rows, with their features.

    Returns:
        pd.DataFrame: one column per input of the model.
    """
    inputs = data.drop(columns=NOT_FOR_THE_MODEL, errors="ignore")
    return inputs.astype({"store_brand": "category", "liquor_type": "category"})


def train_model(data):
    """
    Trains one model for all the customers and all the weeks ahead.

    The model doesn't learn bottles, it learns corrections. If our first guess was 100 bottles and
    they bought 120, the answer is 1.2. What it learns from Hy-Vee, with 41,000 bottles of vodka per
    week, also works for a small shop. We tried to learn the bottles directly, and the model missed
    14.2 of each 100. With the corrections it misses 13.5.

    Args:
        data (pd.DataFrame): the rows, with their features and the bottles they really bought.

    Returns:
        lgb.Booster: the trained model.
    """
    correction = data["bottles"] / data["first_guess"]
    rows = lgb.Dataset(model_inputs(data), label=correction)
    return lgb.train(PARAMETERS, rows, num_boost_round=TREES)


def forecast_bottles(model, data):
    """
    Corrects our first guess with what the model learned.

    Args:
        model (lgb.Booster): the trained model.
        data (pd.DataFrame): the rows, with their features.

    Returns:
        pd.Series: the bottles we expect in each row.
    """
    # The model remembers the names of its inputs and their order
    correction = model.predict(model_inputs(data)[model.feature_name()])
    return (data["first_guess"] * correction).clip(lower=0)


def wape(real, forecast):
    """
    How many bottles we miss for each 100 bottles sold (weighted absolute percentage error).

    The average of the percentages looks simpler, but a week with one bottle and a forecast of three
    is an error of 200%, and it would hide what happens with the customers that buy thousands.

    Args:
        real (pd.Series): the bottles they bought.
        forecast (pd.Series): the bottles we said.

    Returns:
        float: a percentage. Zero is a perfect forecast.
    """
    return float(100 * (real - forecast).abs().sum() / real.abs().sum())
