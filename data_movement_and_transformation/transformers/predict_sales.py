from utils.forecaster import forecast_bottles
from utils.progress import report

from mage_ai.pipeline_services.models import load_model
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def predict(data, champion, *args, **kwargs):
    """
    Asks our model how many bottles each customer will buy.

    New variables:
        forecast (Float64): the bottles we expect.
        model_version (Int64): the version of the model that said it.

    Args:
        data (pd.DataFrame): what we have to forecast, with its features.
        champion (pd.DataFrame): the version of the model in use.

    Returns:
        pd.DataFrame: one row per customer, liquor type and week.
    """
    name, version = champion.loc[0, ["model", "version"]]
    model = load_model(name, uri=f"models:/{name}/{version}", flavor="native")

    data["forecast"] = forecast_bottles(model, data)
    data["model_version"] = version

    next_week = data.loc[data["horizon"] == 1, "forecast"].sum()
    report(f"We expect {next_week:,.0f} bottles in the first week.", **kwargs)
    return data[[
        "store_brand", "liquor_type", "week", "horizon", "known_until",
        "forecast", "first_guess", "model_version",
    ]]


@test
def test_all_have_a_forecast(output, *args) -> None:
    """
    Each row has a number of bottles, and it isn't negative.
    """
    wrong = (~(output["forecast"] >= 0)).sum()
    assert wrong == 0, f"{wrong} rows have no forecast, or a negative one"


@test
def test_not_far_from_the_first_guess(output, *args) -> None:
    """
    The model corrects our first guess. If the total is less than half or more than double, the
    model received something it doesn't know.
    """
    ratio = output["forecast"].sum() / output["first_guess"].sum()
    assert 0.5 < ratio < 2, f"The forecast is {ratio:.1f} times our first guess"
