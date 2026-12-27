"""
Where the features live. Our MageML pipeline fill_feature_store writes these files, and Feast only
reads them.
"""
from pathlib import Path

from feast import FileSource

# Feast opens the files from the folder in which you run it, and we use it from two places: the
# terminal and the pipelines. With the full path, both find the same files.
OFFLINE_STORE = Path(__file__).resolve().parent.parent / "data" / "feature_store" / "offline"

sales_history_source = FileSource(
    name="sales_history_source",
    path=str(OFFLINE_STORE / "sales_history.parquet"),
    timestamp_field="event_timestamp",
    description="What each customer had bought until each Monday",
)

last_year_sales_source = FileSource(
    name="last_year_sales_source",
    path=str(OFFLINE_STORE / "last_year_sales.parquet"),
    timestamp_field="event_timestamp",
    description="What each customer bought in the same season of last year",
)

weekly_calendar_source = FileSource(
    name="weekly_calendar_source",
    path=str(OFFLINE_STORE / "weekly_calendar.parquet"),
    timestamp_field="event_timestamp",
    description="What the calendar says about each week",
)
