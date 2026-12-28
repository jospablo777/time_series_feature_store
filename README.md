# Building a feature store for time series forecasting with MageML and Feast

Welcome to our feature store workshop. We take the liquor sales of Iowa, turn them into features, keep those features in a store, and forecast how many bottles each customer will buy in the next eight weeks. That's 35.5 million sales and four pipelines, and everything runs on a normal laptop with less than 2 GB of RAM.

You can follow it in two ways:

- [The presentation](https://jospablo777.github.io/time_series_feature_store/), with the ideas and many drawings
- [The tutorial](https://jospablo777.github.io/time_series_feature_store/tutorial.html), with the explanation of each step and [a chart that you can move](https://jospablo777.github.io/time_series_feature_store/tutorial.html#one-wrong-date)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="communication/img/diagrams/system-dark.svg">
  <img src="communication/img/diagrams/system-light.svg" alt="The system. MageML runs four pipelines around Feast, the feature store. The ingestion downloads the sales from the Iowa Data Hub, the features pipeline fills the store, the training reads its history, and the prediction reads its last values. The result is a forecast of eight weeks for 333 series.">
</picture>

> [!NOTE]
> We presented the first version at the [Data Day](https://sg.com.mx/dataday/) of Monterrey, Mexico, on October 21, 2025. In December 2026 we designed the system again, for three reasons:
>
> 1. The State of Iowa [moved its data](https://dom.iowa.gov/news/2026-05-19/iowa-open-data-moving-google) to the new [Iowa Data Hub](https://data.iowa.gov/), and our pipelines couldn't find it anymore.
> 2. We moved the project from Mage to [MageML](https://github.com/jospablo777/mage-ml), a modern platform based on Mage that works with the current versions of Python, Polars, and pandas.
> 3. The first version asked too much from your computer. Going from the sales to the training set took 19.5 seconds, 132 seconds of processor, and 7.5 GB of RAM. Now it takes 11.1 seconds, 15 of processor, and 1.2 GB.
>
> The first version is still there for you: [the code](https://github.com/jospablo777/time_series_feature_store/tree/data-day-2025) and [the slides](Feature_store_workshop-Data_Day_MTY_2025.pdf), in Spanish.

## What you'll learn

- What entities, data sources, feature views, and feature services are in Feast.
- How to calculate features from time series without using the future by accident.
- How to train a model with what you knew on each date, and predict with the same features.
- How to let a file with rules decide if a new model takes the place of the old one.
- What MageML and Feast can do together.

## The tools

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="communication/img/diagrams/tools-dark.svg">
  <img src="communication/img/diagrams/tools-light.svg" alt="Six cards with a logo. MageML runs each step in order and tests the results. Feast keeps each feature with its date. DuckDB does the heavy calculations with SQL. Polars moves and checks the tables. LightGBM learns from the examples. MLflow keeps the versions of the model.">
</picture>

We maintain MageML, so don't take us for neutral judges. If this is your first time with it, start with [our previous tutorial](https://jospablo777.github.io/mage_duckdb_pipeline/data_pipeline_mage.html). It explains the first pipeline of this project, block by block.

## Get started

You need macOS or Linux, 10 GB of free disk, and [uv](https://docs.astral.sh/uv/). This command installs uv:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then clone the repository and install the project:

```bash
git clone https://github.com/jospablo777/time_series_feature_store.git
cd time_series_feature_store/data_movement_and_transformation
uv sync                                          # installs the project
uv run mage workers prepare -p .                 # installs the environment of Feast
```

And run the four pipelines, in this order:

```bash
uv run mage run . socrata_iowa_liquor_pipeline   # downloads and cleans the sales
uv run mage run . fill_feature_store             # calculates the features
uv run mage run . train_weekly_sales             # trains the model, and gives it an exam
uv run mage run . predict_weekly_sales           # forecasts the next eight weeks
```

The first one downloads 7 GB. With our connection of 90 Mbps it takes 12 minutes. If something interrupts it, use the same command again, and it continues with the years that are missing. For a shorter download, add `--var FIRST_YEAR=2022`: it's a third of the sales, and it's enough for the whole workshop.

The forecast will be in `data/forecasts`. Congrats!

## The pipelines

| Pipeline | What it does | Blocks | Tests | Time | RAM |
| --- | --- | ---: | ---: | ---: | ---: |
| `socrata_iowa_liquor_pipeline` | Downloads the sales, cleans them, and writes a Parquet file per month | 11 | 32 | 20 s, plus the download | 1.5 GB |
| `fill_feature_store` | Calculates 23 features, tests them, and fills both stores | 12 | 17 | 8 s | 1.0 GB |
| `train_weekly_sales` | Trains the model with what we knew on each date, and evaluates it with the last year | 6 | 9 | 20 s | 1.5 GB |
| `predict_weekly_sales` | Forecasts eight weeks, and checks our old forecasts | 7 | 9 | 5 s | 0.7 GB |

Our model misses 13.5 of each 100 bottles. Repeating the last week misses 21, and the formula that a person would use in a spreadsheet misses 16.7.

There is also `liquor_seasons`, a small pipeline with three blocks to learn how MageML works. It looks for the best month of each type of liquor, and it takes a second:

```bash
uv run mage run . liquor_seasons
```

## Ask the feature store

A feature store can tell you what you knew on any date. Try it in the folder `feature_store`, with `uv run python`:

```python
import pandas as pd
from feast import FeatureStore

store = FeatureStore(".")
answer = store.get_historical_features(
    entity_df=pd.DataFrame({
        "store_brand": "Fareway",
        "liquor_type": "Cream",
        "event_timestamp": pd.to_datetime(["2025-12-22", "2026-07-06", "2026-11-30"], utc=True),
    }),
    features=["sales_history:bottles_last_week", "sales_history:bottles_avg_13w"],
).to_df().sort_values("event_timestamp")

print(answer[["event_timestamp", "bottles_last_week", "bottles_avg_13w"]].round(1))
```

```text
            event_timestamp  bottles_last_week  bottles_avg_13w
1 2025-12-22 00:00:00+00:00              916.0            652.7
0 2026-07-06 00:00:00+00:00              273.0            344.5
2 2026-11-30 00:00:00+00:00              581.0            578.0
```

As you can see, cream liqueurs are for Christmas.

## See it in your browser

MageML has a user interface. There you can edit the blocks, run them one by one, and read the logs of every run. From the main folder of the project:

```bash
cd data_movement_and_transformation
uv run mage start .
```

It opens in <http://localhost:6789>. The first time, sign in with the email `admin@admin.com` and the password `admin`, and change them in the settings.

Feast has another one, where you can look for a feature and read what it means, who takes care of it, and where it comes from. In another terminal, and from the main folder too:

```bash
cd feature_store
uv run feast ui --port 8889
```

## What we gained with the update

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="communication/img/diagrams/before-after-dark.svg">
  <img src="communication/img/diagrams/before-after-light.svg" alt="Loading five years of sales took 79.1 seconds, 120 seconds of CPU and 36.1 GB of RAM in 2025, and now it takes 7.5 seconds, 46 of CPU and 1.1 GB. Going from the sales to the training set took 19.5 seconds, 132 of CPU and 7.5 GB, and now it takes 11.1 seconds, 15 of CPU and 1.2 GB.">
</picture>

The folder [benchmarks](benchmarks/README.md) has all the numbers, and the scripts to repeat them on your computer.

## Useful commands

Run them in the folder `data_movement_and_transformation`:

```bash
# See the graph of a pipeline
uv run mage pipelines graph . fill_feature_store

# See your runs, and what a block returned
uv run mage runs list .
uv run mage outputs show . fill_feature_store compare_stores

# See which model is in use, and go back to the one before
uv run mage release-status . weekly_sales
uv run mage release-rollback . weekly_sales

# Read the catalog of features in the terminal
uv run mage feature-store registry .

# See how much disk MageML uses, and remove what is no longer needed
uv run mage storage show --project .
uv run mage storage clean --project .
```

MageML keeps the output of each block in `~/.mage_data`. After the first load, that is around 5 GB.

To run the pipelines every day without typing anything, change `status` to `active` in their `triggers.yaml` files, and leave `mage start` running. The tutorial [explains how](https://jospablo777.github.io/time_series_feature_store/tutorial.html#let-it-work-alone).

## Project structure

```text
time_series_feature_store/
├── data_movement_and_transformation/   # Our MageML project
│   ├── pipelines/                      # The blocks of each pipeline, and its schedule
│   ├── data_loaders/                   # Blocks that bring data
│   ├── transformers/                   # Blocks that transform it, in SQL or Python
│   ├── data_exporters/                 # Blocks that store the results
│   ├── custom/                         # Blocks that check something, or talk with Feast
│   ├── releases/                       # The rules that a new model has to pass
│   └── utils/                          # Code that our blocks share, like the model
├── feature_store/                      # What each feature means
├── ml_dev_and_experimentation/         # Notebooks to try ideas
├── benchmarks/                         # How we measured the time and the RAM
├── communication/                      # The source of the website and its drawings
├── docs/                               # The website, made from the folder above
└── data/                               # What the pipelines write. Git ignores it
    ├── raw/                            # The files of Iowa, one per year
    ├── iowa_liquor_sales/              # The clean sales, one file per month
    ├── weekly_sales.parquet            # The bottles of each customer per week
    ├── feature_store/                  # The two stores and the catalog of Feast
    ├── forecasts/                      # Our forecasts, one file per date
    └── work.duckdb                     # Where the SQL blocks leave their tables
```

Each folder with code has its own README:

- [data_movement_and_transformation](data_movement_and_transformation/README.md) has the blocks of each pipeline, and its variables.
- [feature_store](feature_store/README.md) explains how to add a feature.
- [ml_dev_and_experimentation](ml_dev_and_experimentation/README.md) has the notebooks, and what you will find in each one.
- [communication](communication/README.md) explains how to render the website and how to change a drawing.

## Limitations

- We tested the system on macOS, and the first version also ran on Ubuntu 24.04. We haven't tried it on Windows.
- Feature stores aren't traditionally used for forecasting. Hence, this use case could be controversial.
- The model doesn't know about new products, promotions, or a strike of truck drivers. If something like that comes, call a person.

If a pipeline stops, the tutorial has [a list of the usual problems](https://jospablo777.github.io/time_series_feature_store/tutorial.html#if-something-fails).

## License

The code has the [MIT license](LICENSE). The fonts, the icons, the logos, and the teddy bear of the drawings keep their own licenses, and [this list](communication/README.md#licenses) has all of them. The data belongs to the State of Iowa, which publishes it in the [Iowa Data Hub](https://data.iowa.gov/catalog/dataset/1051) with the license [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Citation

As always, there is no need to cite, yet it would mean a lot if you did 😃. Feel free to use this code and project structure in your personal or work projects!

## Acknowledgements

- To the people of the Data Day, for the invitation, and to everybody who came to the workshop in Monterrey.
- To the people behind Mage, Feast, DuckDB, Polars, LightGBM, and MLflow, who share their work with all of us.
- To the State of Iowa, for keeping its data open.

## Contact

- LinkedIn: [José Pablo Barrantes](https://www.linkedin.com/in/jose-barrantes/)
- BlueSky: [doggofan77.bsky.social](https://bsky.app/profile/doggofan77.bsky.social)
