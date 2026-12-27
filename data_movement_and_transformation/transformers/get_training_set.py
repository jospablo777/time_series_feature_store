import logging
import warnings
from pathlib import Path

from feast import FeatureStore
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Feast prints a line each time it opens the registry. We only want to see the problems
logging.getLogger("feast").setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=DeprecationWarning)


@transformer
def join_features(rows, *args, **kwargs):
    """
    Adds the features to each question, with the values we knew on the day of the question.

    This is the reason to have a feature store. For a question of March 2, Feast looks for the last
    value of each feature until March 2, and ignores everything that came after. It is called a
    point-in-time join, and here it happens 200 thousand times.

    Args:
        rows (pd.DataFrame): the questions, with their event_timestamp.

    Returns:
        pd.DataFrame: the same rows, with one more column per feature.
    """
    store = FeatureStore(repo_path=Path(kwargs["FEATURE_REPO"]).resolve())
    service = store.get_feature_service(kwargs["FEATURE_SERVICE"])
    data = store.get_historical_features(entity_df=rows, features=service).to_df()

    # If all the features of a question are older than their ttl, some offline stores of Feast leave
    # the question out, without any message.
    assert len(data) == len(rows), f"Feast lost {len(rows) - len(data):,} questions"

    # Feast can return the rows in any order. Our model takes samples of the rows by their position,
    # so with another order we would get another model.
    data = data.sort_values(
        ["event_timestamp", "store_brand", "liquor_type", "horizon"], ignore_index=True
    )

    # Feast also returns the columns it needed to calculate first_guess. The online store won't
    # give them to us when we predict, so we only take the features of our service.
    features = [
        feature.name
        for view in service.feature_view_projections
        for feature in view.features
    ]
    report(f"{len(data):,} questions with their {len(features)} features.", **kwargs)
    return data[[*rows.columns, *features]]


@test
def test_all_have_a_first_guess(data, *args) -> None:
    """
    We divide by the first guess, so all the rows need one, and it can't be zero.
    """
    wrong = (~(data["first_guess"] >= 1)).sum()
    assert wrong == 0, f"{wrong} rows have no first guess, or one below a bottle"


@test
def test_calendar_is_complete(data, *args) -> None:
    """
    The calendar covers all the weeks of our questions.
    """
    missing = data.loc[data["week_of_year"].isna(), "week"].unique().tolist()
    assert not missing, f"These weeks have no calendar: {missing}"
