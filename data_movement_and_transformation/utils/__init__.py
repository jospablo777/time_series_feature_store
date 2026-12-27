import os
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"

# We set some environment variables here because our blocks import something from this package first.
# If you prefer other values, export the variables in your terminal: setdefault() keeps yours.

# A Parquet file is divided into groups of rows. While Polars copies a file, it reads up to 512
# groups ahead of what it has written, and with fifteen years of sales that takes 3.6 GB of RAM.
# With 4 groups, the same copy takes 0.5 GB and just as long.
os.environ.setdefault("POLARS_ROW_GROUP_PREFETCH_SIZE", "4")

# MLflow keeps here our experiments and our models. It's only a file, so you don't need a server
os.environ.setdefault("MLFLOW_TRACKING_URI", f"sqlite:///{DATA}/mlflow.db")

# MageML keeps the processes of our Feast worker open, because the next block starts faster in them.
# After a big join, that process would hold 1.2 GB while we train the model. With this limit, a
# worker that ends its block with more than 800 MB is closed.
os.environ.setdefault("MAGE_WARM_WORKER_MAX_RSS_BYTES", str(800 * 1024**2))
