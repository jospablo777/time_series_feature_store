"""
Measures the server of Feast like an application would use it: how long one answer takes, and how
long a new value needs until we can read it.

    cd data_movement_and_transformation
    uv run python ../benchmarks/server.py

The first part uses our store, so run the pipeline fill_feature_store before. The second one makes a
copy of push_store in a temporary folder, because a push would change the values of ours.
"""
import os
import shutil
import signal
import statistics
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import polars as pl
from mage_ai.feature_stores.feast import FeastClient

HERE = Path(__file__).parent
FEATURE_STORE = HERE.parent / "feature_store"
FEAST = FEATURE_STORE / ".venv" / "bin" / "feast"


@contextmanager
def server(folder, port):
    """
    Starts the server of a feature store, waits until it answers, and stops it at the end.
    """
    address = f"http://127.0.0.1:{port}"
    process = subprocess.Popen(
        [FEAST, "serve", "--port", str(port)], cwd=folder, start_new_session=True,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(f"{address}/health")
                break
            except urllib.error.URLError:
                time.sleep(0.3)
        else:
            raise TimeoutError("The server of Feast didn't start")
        with FeastClient(address) as client:
            yield client
    finally:
        # The server has other processes under it, and this stops all of them
        os.killpg(process.pid, signal.SIGTERM)
        process.wait()


def median_time(action, times):
    action(0)  # the first one opens the connection, so it doesn't count
    results = []
    for number in range(1, times + 1):
        start = time.perf_counter()
        action(number)
        results.append(1000 * (time.perf_counter() - start))
    return statistics.median(results)


def main():
    with server(FEATURE_STORE, 6577) as client:
        customer = {"store_brand": ["Fareway"], "liquor_type": ["Cream"], "week": ["2026-12-21"]}
        answer = median_time(
            lambda _: client.get_online_features(customer, feature_service="weekly_sales_v1"), 200
        )
    print(f"The 13 features of one customer, through HTTP  {answer:6.1f} ms")

    with tempfile.TemporaryDirectory() as temporary:
        store = Path(temporary) / "push_store"
        shutil.copytree(HERE / "push_store", store)
        subprocess.run([FEAST, "apply"], cwd=store, check=True, capture_output=True)

        with server(store, 6578) as client:
            def push_and_read(number):
                client.push("orders_push", pl.DataFrame({
                    "store_brand": ["Fareway"],
                    "event_timestamp": [datetime.now(timezone.utc)],
                    "bottles_today": [float(number)],
                }))
                result = client.get_online_features(
                    {"store_brand": ["Fareway"]}, features=["orders_today:bottles_today"],
                    output="dict",
                )
                assert result["bottles_today"] == [float(number)], "We read an old value"

            pushed = median_time(push_and_read, 100)
    print(f"Sending a new value, and reading it back       {pushed:6.1f} ms")


if __name__ == "__main__":
    main()
