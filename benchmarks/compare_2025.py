"""
Compares the version of October 2025 with this one. We measure the work between the sales and the
training set, because both versions do it.

    cd data_movement_and_transformation
    uv run python ../benchmarks/compare_2025.py ../../version_2025

The argument is a folder with the code of the tag data-day-2025, its two environments and its data.
You will not be able to repeat this one, because the API of that version doesn't exist anymore. We
kept its database of October 2025.
"""
import argparse
import csv
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

from measure import measure

HERE = Path(__file__).parent
PROJECT = HERE.parent
MEASURES = ["seconds", "cpu_seconds", "cores", "peak_memory_mb", "disk_written_mb"]


def steps_of(version, folder, result):
    """
    The steps between the sales and the training set: the name, the folder and the command of each.
    """
    mage = folder / "data_movement_and_transformation"
    feast = folder / "feature_store"
    training_set = [feast / ".venv/bin/python", HERE / "training_set.py", version, result]
    steps = [
        ("fill_feature_store", mage, [mage / ".venv/bin/mage", "run", ".", "fill_feature_store"]),
        ("training_set", feast, training_set),
    ]
    if version == "2025":
        # Now the pipeline does this too
        steps.insert(1, ("feast_apply", feast, [feast / ".venv/bin/feast", "apply"]))
    return steps


def main():
    parser = argparse.ArgumentParser(description="Compares the version of 2025 with this one.")
    parser.add_argument("folder_2025", type=Path)
    parser.add_argument("--repeat", type=int, default=3)
    options = parser.parse_args()

    rows, totals = [], {"2025": [], "now": []}
    with tempfile.TemporaryDirectory() as temporary:
        # We take turns. If something slows down the computer for a while, it affects both. The
        # first turn doesn't count, because it reads the files from the disk.
        for turn in range(options.repeat + 1):
            for version, folder in [("2025", options.folder_2025.resolve()), ("now", PROJECT)]:
                results = []
                for name, where, command in steps_of(version, folder, f"{temporary}/{version}.parquet"):
                    time.sleep(2)
                    environment = {
                        **os.environ,
                        "MAGE_DATA_DIR": f"{temporary}/mage_{version}",
                        # The Mage of 2025 sends statistics to its creators if you don't say no
                        "DISABLE_USAGE_STATISTICS": "1",
                    }
                    result = measure(command, cwd=where, env=environment)
                    if result["exit_code"] != 0:
                        print("\n".join(text for _, text in result["lines"][-40:]))
                        sys.exit(f"{name} of {version} failed")
                    results.append(result)
                    if turn:
                        rows.append([version, name, turn, *(result[measure] for measure in MEASURES)])
                if turn:
                    totals[version].append((
                        sum(result["seconds"] for result in results),
                        sum(result["cpu_seconds"] for result in results),
                        max(result["peak_memory_mb"] for result in results),
                    ))
                print(f"{version}, turn {turn}: {results[-1]['lines'][-1][1]}")

    (HERE / "results").mkdir(exist_ok=True)
    with (HERE / "results" / "versions.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["version", "step", "run", *MEASURES])
        writer.writerows(rows)

    print("\nThe medians, from the sales to the training set")
    for version, runs in totals.items():
        seconds, cpu, memory = (statistics.median(values) for values in zip(*runs))
        print(f"{version:5} {seconds:6.1f} s {cpu:7.1f} s of CPU {memory:7,.0f} MB of RAM")


if __name__ == "__main__":
    main()
