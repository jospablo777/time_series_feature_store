# The feature store

Here we say what each feature means. The values are in files that the pipeline `fill_feature_store` writes, and [Feast](https://feast.dev/) uses the definitions of this folder to find them.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../communication/img/diagrams/definitions-dark.svg">
  <img src="../communication/img/diagrams/definitions-light.svg" alt="Three Parquet files feed three feature views: sales_history, last_year_sales and weekly_calendar. The on-demand view first_guess takes the first two and calculates 7 features when somebody asks. The service weekly_sales_v1 has 13 features for the model.">
</picture>

| File | What it has |
| --- | --- |
| [entities.py](entities.py) | Who the features are about: a brand of stores, a type of liquor, and a week |
| [data_sources.py](data_sources.py) | The files with the values, and the column with the date |
| [feature_views.py](feature_views.py) | The 23 features, each one with its meaning, and the formula of our first guess |
| [feature_services.py](feature_services.py) | The list of features that our model uses, `weekly_sales_v1` |
| [feature_store.yaml](feature_store.yaml) | Where the catalog, the offline store, and the online store are |
| [pyproject.toml](pyproject.toml) | The environment of Feast, with pandas 2. MageML uses it as a worker |

The stores are files in `data/feature_store`, so you don't need any server or account. The first time, run the pipelines as the [README of the project](../README.md) explains.

## Look around

```bash
cd feature_store
uv run feast feature-views list      # the views, in the terminal
uv run feast ui --port 8889          # the catalog, in your browser
uv run feast serve --port 6566       # a server, for the applications that need features
```

You don't have to run `feast apply` or `feast materialize`. The pipeline `fill_feature_store` does both each time it runs.

## Add a feature

Let's say that you want the average of 26 weeks.

1. Calculate it in the block that has the other averages, [compute_sales_history.sql](../data_movement_and_transformation/transformers/compute_sales_history.sql). You need one line in the `SELECT` and another one in the `WINDOW`:

    ```sql
    avg(bottles) OVER last_26 AS bottles_avg_26w,
    ```

    ```sql
    last_26 AS (PARTITION BY store_brand, liquor_type ORDER BY week ROWS 25 PRECEDING),
    ```

2. Describe it in the schema of `sales_history`, in [feature_views.py](feature_views.py). A test of the pipeline stops if a feature has no description:

    ```python
    Field(name="bottles_avg_26w", dtype=Float64, description="Bottles per week, average of 26 weeks"),
    ```

3. Create a second list in [feature_services.py](feature_services.py), `weekly_sales_v2`, with the features of the first one and the new one. Don't change `weekly_sales_v1`, because the model in use still needs it.

4. Fill the store, and train a model with the new list:

    ```bash
    cd ../data_movement_and_transformation
    uv run mage run . fill_feature_store
    uv run mage run . train_weekly_sales --var FEATURE_SERVICE=weekly_sales_v2
    ```

If the new model passes the [rules](../data_movement_and_transformation/releases/weekly_sales.yaml), the next forecast will use it, and it will ask for `weekly_sales_v2` by itself. We tried this one, and it didn't help: the error went from 13.55 to 13.59. If you want to go back, run `uv run mage release-rollback . weekly_sales`.

Three things to remember when you choose the date of a feature:

- The `event_timestamp` is the first day on which you could have calculated the value. Our weeks end on Sunday, so their features have the date of the next Monday.
- The `ttl` says how old a value can be. After that time, Feast answers with an empty value.
- Write the dates in UTC.

## The definitions of 2025

The folders `data_sources`, `feature_views`, and `feature_services`, with an "s" and without `.py`, are from our first version. Feast doesn't read them, because they are in [.feastignore](.feastignore).
