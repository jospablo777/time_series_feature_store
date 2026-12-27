import pandas as pd
from utils.forecaster import forecast_bottles, train_model
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def take_the_exam(data, *args, **kwargs):
    """
    Trains a model with the past, and asks it about the year it has never seen.

    New variables:
        model (Float64): the bottles that the model expects.
        last_week, first_guess (Float64): the bottles that two simple methods expect. If the model
            can't beat them, we don't need a model.

    Args:
        data (pd.DataFrame): the questions, with their features and answers.

    Returns:
        pd.DataFrame: the questions of the exam, with the real answer and the three forecasts.
    """
    study = data[data["split"] == "train"]
    exam = data[data["split"] == "test"]

    report(f"Training with {len(study):,} rows.", **kwargs)
    model = train_model(study)

    return pd.DataFrame({
        "store_brand": exam["store_brand"],
        "liquor_type": exam["liquor_type"],
        "week": exam["week"],
        "horizon": exam["horizon"],
        "bottles": exam["bottles"],
        "last_week": exam["last_week_vs_guess"] * exam["first_guess"],
        "first_guess": exam["first_guess"],
        "model": forecast_bottles(model, exam),
    }).reset_index(drop=True)


@test
def test_no_missing_forecasts(output, *args) -> None:
    """
    The model answered all the questions.
    """
    missing = output["model"].isna().sum()
    assert missing == 0, f"The model left {missing} questions without an answer"
