import logging
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from feast import FeatureStore
from utils.progress import report
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


# Feast prints a line each time it opens the registry. We only want to see the problems
logging.getLogger("feast").setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=DeprecationWarning)


@data_exporter
def load_online_store(*args, **kwargs):
    """
    Copies the latest value of each feature to the online store. Feast calls this materialize.

    The offline store has all the history, and it takes a second to answer. To predict we only need
    the last value of each customer, and we want it in milliseconds, so it goes to a small database.

    Feast has another command, materialize_incremental, that only copies what is new since the last
    run. New for Feast means "with a later date", and Iowa publishes the sales of a month after
    that month ended. When they arrive, their dates are older than our last run, and Feast would
    skip them. So we always copy the same window of days.

    Returns:
        pd.DataFrame: the window we copied of each feature view.
    """
    store = FeatureStore(repo_path=Path(kwargs["FEATURE_REPO"]).resolve())
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=kwargs["DAYS_TO_LOAD"])
    store.materialize(start_date=start, end_date=end)

    views = [view.name for view in store.list_feature_views()]
    report(f"{', '.join(views)}: the last {kwargs['DAYS_TO_LOAD']} days are online.", **kwargs)
    return pd.DataFrame({"feature_view": views, "start": start, "end": end})


@test
def test_all_views_are_online(windows, *args) -> None:
    """
    Our three views with files are in the online store. first_guess doesn't need to, because Feast
    calculates it when we ask.
    """
    expected = {"sales_history", "last_year_sales", "weekly_calendar"}
    missing = expected - set(windows["feature_view"])
    assert not missing, f"These feature views are not online: {sorted(missing)}"
