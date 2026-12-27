import logging
import warnings
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from feast import FeatureStore
from utils.progress import report
if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


# Feast tells us each time it opens the registry. We only want to hear about problems
logging.getLogger("feast").setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=DeprecationWarning)


@custom
def compare_stores(weeks, *args, **kwargs):
    """
    Asks both stores for the same features and compares the answers.

    Our model learns with the offline store and predicts with the online one. If their values are
    different, the model works with numbers it has never seen, and nobody gets an error message. In
    machine learning this is called training-serving skew, and here is where we would catch it.

    Args:
        weeks (pd.DataFrame): what we have to forecast.

    Returns:
        pd.DataFrame: one row per feature, with how many values are different.
    """
    store = FeatureStore(repo_path=Path(kwargs["FEATURE_REPO"]).resolve())
    service = store.get_feature_service(kwargs["FEATURE_SERVICE"])
    keys = ["store_brand", "liquor_type", "week"]
    rows = weeks[keys]

    # The online store always answers with the latest value it has
    online = store.get_online_features(service, rows.to_dict("records")).to_df()

    # The offline store has the whole history, so we have to say from which date we ask
    offline = store.get_historical_features(
        rows.assign(event_timestamp=datetime.now(timezone.utc)), service
    ).to_df()

    # The rows can come in any order, and we are going to compare them one by one
    online = online.set_index(keys).sort_index()
    offline = offline.set_index(keys).sort_index()

    summary = []
    for feature in online.columns:
        a, b = online[feature], offline[feature]
        equal = (a == b) | (a.isna() & b.isna())
        summary.append({"feature": feature, "rows": len(a), "different": int((~equal).sum())})
    summary = pd.DataFrame(summary)

    report(
        f"{len(summary)} features compared in {len(rows):,} rows, and "
        f"{summary['different'].sum()} values are different.",
        **kwargs,
    )
    return summary


@test
def test_both_stores_agree(summary, *args) -> None:
    """
    Not even one value can be different.
    """
    wrong = summary[summary["different"] > 0]
    assert wrong.empty, f"The stores have different values in: {wrong.to_dict('records')}"


@test
def test_compared_all_features(summary, *args) -> None:
    """
    An empty comparison finds no differences, so we check that there was something to compare.
    """
    assert len(summary) > 0 and (summary["rows"] > 0).all(), "There was nothing to compare"
