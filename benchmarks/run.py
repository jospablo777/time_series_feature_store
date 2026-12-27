"""
Runs our four pipelines several times, and writes down what each of them used.

    cd data_movement_and_transformation
    uv run python ../benchmarks/run.py              # three times each
    uv run python ../benchmarks/run.py --repeat 5   # or the times you want

It needs the files of data/raw, so run the pipeline socrata_iowa_liquor_pipeline before. Close the
programs you don't need, and keep around 15 GB of free disk. We work with a copy of the project in
benchmarks/work, so your data and your models stay as they are.
"""
import argparse
import csv
import os
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

from measure import measure

HERE = Path(__file__).parent
PROJECT = HERE.parent
WORK = HERE / "work"
COPY = WORK / "project"
MAGE_PROJECT = COPY / "data_movement_and_transformation"

PIPELINES = [
    "socrata_iowa_liquor_pipeline",
    "fill_feature_store",
    "train_weekly_sales",
    "predict_weekly_sales",
]
MEASURES = ["seconds", "cpu_seconds", "cores", "peak_memory_mb", "disk_written_mb"]


def prepare(environment):
    """
    Makes a copy of the project, with your raw files and with its two environments.
    """
    shutil.rmtree(COPY, ignore_errors=True)
    skip = shutil.ignore_patterns(
        ".git", ".venv", ".agents", ".mage", ".DS_Store", "__pycache__", "benchmarks",
        "communication", "data", "do_not_commit", "docs", "img", "ml_dev_and_experimentation",
        "mlflow.db", "mlruns", "*.pdf", "*.zip",
    )
    shutil.copytree(PROJECT, COPY, ignore=skip)
    # A hard link is another name for the same file, so the copy of the raw files takes no disk
    shutil.copytree(PROJECT / "data" / "raw", COPY / "data" / "raw", copy_function=os.link)
    for command in (["uv", "sync"], ["uv", "run", "mage", "workers", "prepare", "-p", "."]):
        subprocess.run(command, cwd=MAGE_PROJECT, env=environment, check=True)


def run(pipeline, environment):
    # The same command that you type
    command = ["uv", "run", "mage", "run", ".", pipeline]
    result = measure(command, cwd=MAGE_PROJECT, env=environment)
    if result["exit_code"] != 0:
        print("\n".join(text for _, text in result["lines"][-40:]))
        sys.exit(f"{pipeline} failed")
    return result


def main():
    parser = argparse.ArgumentParser(description="Measures our four pipelines.")
    parser.add_argument("--repeat", type=int, default=3)
    options = parser.parse_args()

    environment = {**os.environ, "MAGE_DATA_DIR": str(WORK / "mage_data")}
    environment.pop("VIRTUAL_ENV", None)  # this one is of your project, and the copy has its own
    prepare(environment)

    # The first turn reads the files from the disk, and the next ones find them in the RAM. It would
    # add a different number of seconds in each computer, so we don't count it.
    results = {pipeline: [] for pipeline in PIPELINES}
    for turn in range(options.repeat + 1):
        # Without the monthly files, the first pipeline has to do all its work again
        shutil.rmtree(COPY / "data" / "iowa_liquor_sales", ignore_errors=True)
        for pipeline in PIPELINES:
            time.sleep(3)
            result = run(pipeline, environment)
            if turn:
                results[pipeline].append(result)
            print(
                f"{pipeline}, {f'run {turn}' if turn else 'first turn'}: {result['seconds']} s, "
                f"{result['cpu_seconds']} s of CPU, {result['peak_memory_mb']:,} MB of RAM"
            )

    (HERE / "results").mkdir(exist_ok=True)
    with (HERE / "results" / "pipelines.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["pipeline", "run", *MEASURES])
        for pipeline, runs in results.items():
            for number, result in enumerate(runs, 1):
                writer.writerow([pipeline, number, *(result[name] for name in MEASURES)])

    print("\nThe medians")
    for pipeline, runs in results.items():
        seconds, cpu, _, memory, _ = (
            statistics.median(result[name] for result in runs) for name in MEASURES
        )
        print(f"{pipeline:30} {seconds:6.1f} s {cpu:7.1f} s of CPU {memory:7,.0f} MB of RAM")


if __name__ == "__main__":
    main()
