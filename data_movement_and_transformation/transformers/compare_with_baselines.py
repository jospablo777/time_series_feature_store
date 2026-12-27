import pandas as pd
from utils.forecaster import wape
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

METHODS = ["last_week", "first_guess", "model"]


@transformer
def compare(exam, *args, **kwargs):
    """
    Corrects the exam: how many bottles each method misses, for each 100 bottles sold.

    Args:
        exam (pd.DataFrame): the real answers, and the forecast of each method.

    Returns:
        pd.DataFrame: the error of each method, one row per week ahead. The row with horizon 0 has
                      the whole exam.
    """
    errors = pd.DataFrame([
        {"horizon": horizon, **{method: wape(rows["bottles"], rows[method]) for method in METHODS}}
        for horizon, rows in [(0, exam), *exam.groupby("horizon")]
    ])
    total = errors.iloc[0]
    report(
        f"Error of the exam: {total['last_week']:.1f}% saying the same as last week, "
        f"{total['first_guess']:.1f}% with our first guess, {total['model']:.1f}% with the model.",
        **kwargs,
    )
    return errors


@test
def test_the_model_is_worth_it(errors, *args) -> None:
    """
    The model has to be better than our first guess in each of the weeks ahead.
    """
    worse = errors.loc[errors["model"] >= errors["first_guess"], "horizon"].tolist()
    assert not worse, f"The first guess is better in these weeks ahead: {worse}"
