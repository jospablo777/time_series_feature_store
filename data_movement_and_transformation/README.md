# The pipelines

This folder is our [MageML](https://github.com/jospablo777/mage-ml) project. It has four pipelines that bring the sales, fill the feature store, train the model, and make the forecast. There is also a small one to learn. The [README of the project](../README.md) explains how to install everything, and the [tutorial](https://jospablo777.github.io/time_series_feature_store/tutorial.html) explains why each block is there.

```bash
uv run mage run . fill_feature_store                               # a pipeline
uv run mage run . liquor_seasons --var FIRST_YEAR=2024             # changing a variable
uv run mage run . fill_feature_store --block-uuid compare_stores   # only one block
uv run mage start .                                                # the user interface
```

Each block has a single task and its own tests, in functions with the `@test` decorator. If one of them fails, the pipeline stops there. You can see the variables of a pipeline, and what each one does, in its `metadata.yaml`.

## `socrata_iowa_liquor_pipeline`

It gets the sales. It comes from [our previous project](https://github.com/jospablo777/mage_duckdb_pipeline), with one more block, `store_brand`. Some names still talk about Socrata, the old API, so you can compare each block with its original version.

| Block | What it does |
| --- | --- |
| `get_schema_from_metadata` | Asks the API for the columns and their types |
| `soda_records_per_year` | Asks the API how many rows each year has |
| `check_local_db` | Counts the rows that you already have |
| `pull_data_from_socrata` | Compares both counts, and downloads the years that are missing or that changed |
| `product_transformations` | Adds the type of liquor, the price and the size of the bottle, and if it's premium |
| `store_brand` | Finds the brand of each store in its name |
| `sales_and_price_related_metrics` | Adds the profit margin of the state, and the price per liter and per gallon |
| `volume_based_features` | Adds the liters sold, and how many liters each dollar bought |
| `time_based_features` | Adds the day of the week, the quarter, and if it was a weekend |
| `enforce_table_schema` | Gives the data the columns and the types of our table |
| `export_polars_to_parquet` | Stores the sales in Parquet files, one per month |

## `fill_feature_store`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../communication/img/diagrams/dag-features-dark.svg">
  <img src="../communication/img/diagrams/dag-features-light.svg" alt="The graph of fill_feature_store. The sales and the calendar go by separate branches, and they meet in export_features. After it there are four more blocks, one after the other.">
</picture>

| Block | What it does |
| --- | --- |
| `get_weekly_data` | Adds up the bottles of each customer and liquor per week, with a zero in the weeks without orders |
| `export_weekly_sales` | Stores what each customer bought. It has the answers for the training |
| `compute_sales_history` | Calculates what we knew about each customer every Monday: averages, deviation, and prices |
| `compute_last_year_sales` | Looks for what they bought in the same season of last year |
| `get_holidays` | Calculates the holidays of Iowa, without asking any API |
| `add_drinking_holidays` | Adds St. Patrick's Day, Cinco de Mayo, and Halloween |
| `compute_weekly_calendar_features` | Counts the holidays of each week and of its neighbors |
| `export_features` | Writes the three tables of features in the offline store |
| `apply_feature_definitions` | Updates the catalog of Feast |
| `materialize_features` | Copies the last value of each feature to the online store |
| `get_weeks_to_forecast` | Lists the customers, the liquors, and the next eight weeks |
| `compare_stores` | Asks both stores for the same features, and stops if there is a difference |

## `train_weekly_sales`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../communication/img/diagrams/dag-training-dark.svg">
  <img src="../communication/img/diagrams/dag-training-light.svg" alt="The graph of train_weekly_sales. get_training_rows, split_by_time and get_training_set go one after the other. Then evaluate_model and compare_with_baselines, and register_model needs the training set and the results.">
</picture>

| Block | What it does |
| --- | --- |
| `get_training_rows` | Writes the questions of the training, with their answers |
| `split_by_time` | Keeps the last year for the exam |
| `get_training_set` | Asks Feast for the features that we knew on the day of each question |
| `evaluate_model` | Trains a model without the last year, and asks it about that year |
| `compare_with_baselines` | Counts the bottles that each method misses |
| `register_model` | Trains with all the questions, and stores the model in MLflow with its results |

When this pipeline ends, MageML reads [releases/weekly_sales.yaml](releases/weekly_sales.yaml). If the new model passes the rules, it is the one that `predict_weekly_sales` will use.

## `predict_weekly_sales`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../communication/img/diagrams/dag-prediction-dark.svg">
  <img src="../communication/img/diagrams/dag-prediction-light.svg" alt="The graph of predict_weekly_sales. get_champion feeds check_feature_definitions and get_online_features, which also needs get_weeks_to_forecast. After them, predict_sales, export_forecast and compare_with_reality.">
</picture>

| Block | What it does |
| --- | --- |
| `get_champion` | Asks MLflow which version of the model is in use |
| `check_feature_definitions` | Stops if somebody changed a feature since we trained that model |
| `get_weeks_to_forecast` | Lists the customers, the liquors, and the next eight weeks |
| `get_online_features` | Asks the online store for the features of today |
| `predict_sales` | Corrects our first guess with the model |
| `export_forecast` | Writes the forecast, in a file with the date of its data |
| `compare_with_reality` | Looks for our old forecasts, and counts the bottles that they missed |

## `liquor_seasons`

It has three blocks, one in SQL and two in Python, and it takes a second. Start here if you haven't used MageML before. It only needs the clean sales.

## The two environments

Our blocks use the environment of this folder, with pandas 3 and Polars 2. Feast needs pandas 2, so the five blocks that talk with it run in a worker, a separate environment that MageML opens for them. In their `metadata.yaml` they have this line:

```yaml
configuration:
  python_worker: feast
```

The worker is the folder [feature_store](../feature_store/README.md). Prepare it once, after you clone the project, and each time you change its packages:

```bash
uv run mage workers prepare -p .
```

To change a package of this folder, let `uv` do it, so `pyproject.toml` and `uv.lock` always agree:

```bash
uv add package-name                                  # adds a package
uv lock --upgrade-package package-name && uv sync    # updates one package
```

## Every day, without typing anything

Each pipeline has a `triggers.yaml` next to its `metadata.yaml`. They are off when you clone the project. Change their `status` to `active` and leave the server running:

```bash
uv run mage start .
```

The ingestion looks for new sales every day at 13:00 UTC. When it ends, the features start, and after them the prediction. The training runs on the 10th of each month.

## The pipelines of 2025

Here you will also find the nine pipelines of our first version, and their blocks: `example_1`, `holidays_us`, `long_weekends_us`, `prediction_dataset_weekly`, and the five that begin with `total_sales`. They need a database that we filled from the old API of Iowa, so they don't run anymore. If you are curious about them, read them in the [tag of 2025](https://github.com/jospablo777/time_series_feature_store/tree/data-day-2025), where everything is still in its place.
