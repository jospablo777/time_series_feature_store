import polars as pl
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform_price_and_sales(data, *args, **kwargs):
    """
    Ingest data from the upstring parent block and creates new 'price and sales' related variables. 

    New variables: 
        gov_profit_margin (Float64): captures the per-bottle profitability for the government.
        gov_retail_markup_percentage (Float64): similar to per-bottle profitability but at a percentage level.
        price_per_liter (Float64): value in dollars per Liter of the product in the given presentation.
        price_per_gallon (Float64): value in dollars per gallon of the product in the given presentation.

    Args:
        data (pl.DataFrame): The output from the upstream parent block

    Returns:
        data (pl.DataFrame): a data frame with new variables added.
    """
    ret   = pl.col("state_bottle_retail")
    cost  = pl.col("state_bottle_cost")
    volml = pl.col("bottle_volume_ml")

    margin = ret - cost

    data = data.with_columns(
        gov_profit_margin = margin,

        gov_retail_markup_percentage = (margin / cost) * 100.0,

        price_per_liter  = ret / (volml / 1000.0),       

        price_per_gallon = ret / (volml / 3785.411784), 
    )

    print("Sales and price related metrics, computed.")
    return data

@test
def test_output(output, *args) -> None:
    """
    Test the output exists.
    """
    assert output is not None, 'The output is undefined'

@test
def test_gov_profit_margin_col(output, *args) -> None:
    """
    Test the new gov_profit_margin column.
    """
    assert output.get_column("gov_profit_margin") is not None, 'The column gov_profit_margin is undefined'
    assert output.get_column("gov_profit_margin").dtype == pl.Float32, "The new variable type doesn't match"

@test
def test_gov_retail_markup_col(output, *args) -> None:
    """
    Test the new retail_markup_percentage column.
    """
    assert output.get_column("gov_retail_markup_percentage") is not None, 'The column gov_retail_markup_percentage is undefined'
    assert output.get_column("gov_retail_markup_percentage").dtype == pl.Float32, "The new variable type doesn't match"

@test
def test_price_per_liter_col(output, *args) -> None:
    """
    Test the new price_per_liter column.
    """
    assert output.get_column("price_per_liter") is not None, 'The column price_per_liter is undefined'
    assert output.get_column("price_per_liter").dtype == pl.Float32, "The new variable type doesn't match"

@test
def test_price_per_gallon_col(output, *args) -> None:
    """
    Test the new price_per_gallon column.
    """
    assert output.get_column("price_per_gallon") is not None, 'The column price_per_gallon is undefined'
    assert output.get_column("price_per_gallon").dtype == pl.Float32, "The new variable type doesn't match"
