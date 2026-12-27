import logging
import warnings
from pathlib import Path

import pandas as pd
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
def ask_online_store(weeks, champion, *args, **kwargs):
    """
    Asks the online store for the features of the weeks we have to forecast.

    The offline store has the whole history, and to answer it has to search in it. The online store
    only has the last value of each feature, stored by its key, and it answers in milliseconds.

    New variables:
        known_until (Datetime): the date of the sales behind the features.

    Args:
        weeks (pd.DataFrame): what we have to forecast.
        champion (pd.DataFrame): the model in use, with the name of its feature service.

    Returns:
        pd.DataFrame: the same rows, with one more column per feature.
    """
    store = FeatureStore(repo_path=Path(kwargs["FEATURE_REPO"]).resolve())
    service = store.get_feature_service(champion.loc[0, "feature_service"])
    keys = ["store_brand", "liquor_type", "week"]

    # With include_event_timestamps, Feast adds the date of each value in columns that end with __ts
    answer = (
        store.get_online_features(service, weeks[keys].to_dict("records"))
        .to_df(include_event_timestamps=True)
    )
    answer["known_until"] = pd.to_datetime(answer["bottle_price_13w__ts"], unit="s", utc=True)

    features = [
        feature.name
        for view in service.feature_view_projections
        for feature in view.features
    ]
    data = weeks.merge(
        answer[[*keys, "known_until", *features]], on=keys, validate="one_to_one"
    )
    report(f"{len(data):,} rows with their {len(features)} features.", **kwargs)
    return data


@test
def test_sales_are_the_last_ones(data, *args) -> None:
    """
    The online store has the sales of our last week. If somebody calculated the features and didn't
    load them there, we would forecast with the sales of another month, without any error.
    """
    old = data[data["known_until"] != data["event_timestamp"]]
    assert old.empty, (
        f"{len(old)} rows come from {old['known_until'].min()}, and our sales end on "
        f"{data['event_timestamp'].max()}. Run fill_feature_store again."
    )


@test
def test_all_have_a_first_guess(data, *args) -> None:
    """
    We multiply by the first guess, so all the rows need one.
    """
    missing = data["first_guess"].isna().sum()
    assert missing == 0, f"The online store has no sales for {missing} rows"
