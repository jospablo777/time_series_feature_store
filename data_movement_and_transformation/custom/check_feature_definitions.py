import mlflow
import pandas as pd
from utils.progress import report

from mage_ai.feature_stores import parity
if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@custom
def compare_definitions(champion, *args, **kwargs):
    """
    Checks that the features are still the ones our model studied.

    Imagine that tomorrow somebody changes first_guess from 13 weeks to 8. All the pipelines keep
    running, nobody sees an error, and our model corrects a number it doesn't know. When we trained
    it, we stored a description of its features (their types, their sources and their code), and
    here we compare it with the ones of today.

    Args:
        champion (pd.DataFrame): the version of the model in use.

    Returns:
        pd.DataFrame: one row per difference. An empty table is good news.
    """
    run_id, service = champion.loc[0, ["run_id", "feature_service"]]
    studied = mlflow.artifacts.load_dict(f"runs:/{run_id}/features.json")
    today = parity.signature(parity.registry(kwargs["repo_path"]), service)

    differences = parity.compare(studied, today)["differences"]
    report(
        f"{len(today['features'])} features compared, and {len(differences)} differences.",
        **kwargs,
    )
    return pd.DataFrame({"difference": differences}, dtype="str")


@test
def test_same_features(differences, *args) -> None:
    """
    With one difference we stop. The solution is to train again with the new definitions.
    """
    assert differences.empty, (
        f"The features changed since we trained the model: {differences['difference'].tolist()}. "
        "Run train_weekly_sales, and the next forecast will use a model that knows them."
    )
