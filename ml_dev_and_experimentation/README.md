# Notebooks to try ideas

Here you can play with the features of our store without touching the pipelines. The three notebooks use the same questions and the same exam as the model in production, so you can compare your idea with it.

First run the pipelines `socrata_iowa_liquor_pipeline` and `fill_feature_store`, as the [README of the project](../README.md) explains, because the notebooks read what they write. After that:

```bash
cd ml_dev_and_experimentation
uv sync
uv run jupyter lab
```

Start with the first notebook. It writes the file `data/exam.parquet`, and the other two read it.

| Notebook | What you will see | Time | RAM |
| --- | --- | --- | --- |
| [point_in_time_join.ipynb](notebooks/point_in_time_join.ipynb) | How Feast answers with what we knew on each date, and what happens when a date is wrong by one week | 21 s | 1.2 GB |
| [mlforecast_forecast.ipynb](notebooks/mlforecast_forecast.ipynb) | The same exam with MLForecast, a library that calculates its own features | 10 s | 0.5 GB |
| [skforecast_forecast.ipynb](notebooks/skforecast_forecast.ipynb) | The same exam with skforecast, with intervals, and how many of their promises they keep | 28 s | 0.6 GB |

We measured the time and the RAM on a MacBook Pro with 24 GB, running each notebook from the terminal with `uv run jupyter execute`.

This folder has its own environment, with pandas 2, because in December 2026 Feast and MLForecast don't work with pandas 3 yet. The versions of October 2025, with CatBoost, are in the tag [data-day-2025](https://github.com/jospablo777/time_series_feature_store/tree/data-day-2025/ml_dev_and_experimentation/notebooks).
