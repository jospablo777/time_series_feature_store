"""
What you would add to our feature store if the sales arrived every minute: a feature view with a
push source. Each new value goes directly to the online store, without waiting for a pipeline.
"""
from datetime import timedelta
from pathlib import Path

import pandas as pd
from feast import Entity, FeatureView, Field, FileSource, PushSource
from feast.types import Float64
from feast.value_type import ValueType

# Feast also wants a table with the history. This one has a single row
HISTORY = Path(__file__).parent / "orders_today.parquet"
if not HISTORY.exists():
    pd.DataFrame({
        "store_brand": ["Fareway"],
        "event_timestamp": pd.to_datetime(["2026-11-30"], utc=True),
        "bottles_today": [0.0],
    }).to_parquet(HISTORY)

store_brand = Entity(name="store_brand", value_type=ValueType.STRING)

orders_today = FeatureView(
    name="orders_today",
    entities=[store_brand],
    ttl=timedelta(days=2),
    schema=[Field(name="bottles_today", dtype=Float64)],
    source=PushSource(
        name="orders_push",
        batch_source=FileSource(path=str(HISTORY), timestamp_field="event_timestamp"),
    ),
)
