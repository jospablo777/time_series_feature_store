# How we measured

This folder has the measurements of the [tutorial](https://jospablo777.github.io/time_series_feature_store/tutorial.html) and of the [presentation](https://jospablo777.github.io/time_series_feature_store/), and the scripts to repeat them on your computer.

We measured in December 2026 on a MacBook Pro with an Apple M4 Pro of 14 cores, 24 GB of RAM and macOS 26, with other programs open. Your numbers will be different, and the order should be the same.

## The four pipelines

Each number is the median of three runs. They are in [results/pipelines.csv](results/pipelines.csv).

| Pipeline | Time | CPU time | Peak of RAM | Written to disk |
| --- | ---: | ---: | ---: | ---: |
| `socrata_iowa_liquor_pipeline` | 20.4 s | 146.6 s | 1.5 GB | 6.5 GB |
| `fill_feature_store` | 7.6 s | 9.5 s | 1.0 GB | 0.1 GB |
| `train_weekly_sales` | 20.4 s | 70.7 s | 1.5 GB | 0.1 GB |
| `predict_weekly_sales` | 4.8 s | 6.4 s | 0.7 GB | 2 MB |

```bash
cd data_movement_and_transformation
uv run python ../benchmarks/run.py
```

It needs the files of `data/raw`, so run the first pipeline before. The script works with a copy of the project in `benchmarks/work`, and your data and your models stay as they are. When you finish, delete that folder, because it takes 8 GB.

Some things to keep in mind when you read the numbers:

- The RAM is the memory of all the processes of a pipeline together, and it moves around 10% between runs.
- The download is not here, because the speed of your connection changes every day. With the real API and around 90 Mbps, the first pipeline takes 12 minutes.
- The script doesn't count the first turn. With a new environment, the first training takes 39 seconds, and after that it takes 20.
- The first pipeline writes 6.5 GB because MageML keeps the output of each block. The files with the sales take 0.9 GB.

## The version of October 2025 and this one

We measured the work between the sales and the training set, because both versions do it. They ran by turns, three times each, and the numbers are in [results/versions.csv](results/versions.csv).

| | October 2025 | Today |
| --- | ---: | ---: |
| Time | 19.5 s | 11.1 s |
| CPU time | 132.3 s | 14.6 s |
| Peak of RAM | 7.5 GB | 1.2 GB |
| Rows and columns of the training set | 281,106 × 76 | 227,032 × 27 |

These are the steps that we added up:

- In 2025, the pipeline `fill_feature_store`, the command `feast apply`, and the cells of the notebook `skforecast_forecast.ipynb` that asked Feast for the training set, one year at a time.
- Today, the pipeline `fill_feature_store` (it also updates the catalog, fills the online store, and compares both stores), and a single question to Feast.

[training_set.py](training_set.py) has the last step of both. We ran the comparison with this command:

```bash
cd data_movement_and_transformation
uv run python ../benchmarks/compare_2025.py ../../version_2025
```

You can read the script, and you will not be able to repeat it. The API that gave the data to the first version doesn't exist anymore, and we used the database that we had since October 2025. It was also useful to check the new data: from 2012 to August 2025, the new pipeline has the same 32,395,165 sales and the same bottles in every year.

The other comparison of the tutorial, the load of five years of sales, comes from the [benchmarks of our previous project](https://github.com/jospablo777/mage_duckdb_pipeline/tree/main/benchmarks). The first pipeline is almost the same one.

## The answers of the feature store

| Question | Time |
| --- | ---: |
| One customer today, in the online store | 1.4 ms |
| One customer in the past, in the offline store | 55 ms |
| The 227,032 questions of the training | 0.5 s, and around 1 s the first time |
| One customer today, through the server of Feast | 4.6 ms |
| Sending a new value to the online store, and reading it back | 4.1 ms |

The first three come from `stores.py`, and the last two from `server.py`. Run the pipeline `fill_feature_store` before:

```bash
cd feature_store
uv run python ../benchmarks/stores.py

cd ../data_movement_and_transformation
uv run python ../benchmarks/server.py
```

The folder [push_store](push_store) has a feature store with a single feature and a push source. If your sales arrive every minute, start by reading it.

## Any other command

```bash
cd data_movement_and_transformation
uv run python ../benchmarks/measure.py run.json -- mage run . liquor_seasons
```

The file `run.json` will have the time, the CPU, the RAM and the disk of the command, with the RAM every 50 ms and each message with its second.
