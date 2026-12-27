"""
Measures how long Feast needs to answer about one customer today, about one customer in the past,
and about all the questions of the training.

    cd feature_store
    uv run python ../benchmarks/stores.py

Run the pipeline fill_feature_store before.
"""
import logging
import statistics
import time
import warnings

import pandas as pd
from feast import FeatureStore

import training_set

logging.getLogger("feast").setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=DeprecationWarning)


def median_time(question, times):
    """
    Asks the same several times and returns the milliseconds of the answer in the middle. The first
    one doesn't count, because it opens the files.
    """
    question()
    results = []
    for _ in range(times):
        start = time.perf_counter()
        question()
        results.append(1000 * (time.perf_counter() - start))
    return statistics.median(results)


def main():
    store = FeatureStore(repo_path=".")
    service = store.get_feature_service("weekly_sales_v1")
    fareway = {"store_brand": "Fareway", "liquor_type": "Cream"}

    today = [{**fareway, "week": "2026-12-21"}]
    past = pd.DataFrame([{
        **fareway,
        "week": "2025-12-22",
        "event_timestamp": pd.Timestamp("2025-12-22", tz="UTC"),
    }])

    online = median_time(lambda: store.get_online_features(service, today).to_dict(), 200)
    print(f"One customer today, in the online store      {online:9.1f} ms")

    offline = median_time(lambda: store.get_historical_features(past, service).to_df(), 30)
    print(f"One customer in the past, in the offline one {offline:9.1f} ms")

    training = median_time(training_set.now, 5)
    print(f"The {len(training_set.now()):,} questions of the training     {training:9.1f} ms")


if __name__ == "__main__":
    main()
