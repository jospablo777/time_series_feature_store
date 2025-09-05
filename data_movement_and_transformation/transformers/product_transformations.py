import polars as pl
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(data, *args, **kwargs):
    """
    Ingest data from the upstring parent block and creates new product related variables. 

    New variables: 
        liquor_type (Utf8): classifies the type of the liquor in a category (Whisky, Tequila, ...).
        is_premium (Boolean): if the bottle cost 30 USD or more, we considere it premium.
        bottle_size (Utf8): category by bottle size (small, medium, and large).

    Args:
        data (pl.DataFrame): The output from the upstream parent block

    Returns:
        data (pl.DataFrame): a data frame with new variables added.
    """
    cat = pl.col("category_name")
    vol = pl.col("bottle_volume_ml")
    data = data.with_columns(
        liquor_type = (
            pl.when(cat.str.contains("VODK",  literal=True).fill_null(False)).then(pl.lit("Vodka"))
            .when(cat.str.contains("WHISK", literal=True).fill_null(False)).then(pl.lit("Whisky"))
            .when(cat.str.contains("RUM",   literal=True).fill_null(False)).then(pl.lit("Rum"))
            .when(cat.str.contains("SCHN",  literal=True).fill_null(False)).then(pl.lit("Schnapps"))
            .when(cat.str.contains("TEQ",   literal=True).fill_null(False)).then(pl.lit("Tequila"))
            .when(
                cat.str.contains("BRANDIE", literal=True).fill_null(False)
                | cat.str.contains("BRANDY", literal=True).fill_null(False)
            ).then(pl.lit("Brandy"))
            .when(cat.str.contains("GIN",   literal=True).fill_null(False)).then(pl.lit("Gin"))
            .when(cat.str.contains("MEZC",  literal=True).fill_null(False)).then(pl.lit("Mezcal"))
            .when(
                cat.str.contains("CREM",  literal=True).fill_null(False)
                | cat.str.contains("CREAM", literal=True).fill_null(False)
            ).then(pl.lit("Cream"))
            .otherwise(pl.lit("Other"))
            .cast(pl.String) 
        ),

        is_premium = (pl.col("state_bottle_retail") >= 30),

        bottle_size = (
            pl.when(vol < 500).then(pl.lit("small"))
            .when(vol < 1000).then(pl.lit("medium"))  
            .otherwise(pl.lit("large"))
            .cast(pl.String) 
        ),
    )

    print("Product-related new variables, generated.")
    return data


@test
def test_output(output, *args) -> None:
    """
    Test the output exists.
    """
    assert output is not None, 'The output is undefined'

@test
def test_liquor_type_col(output, *args) -> None:
    """
    Test the new liquor_type column.
    """
    assert output.get_column("liquor_type") is not None, 'The column liquor_type is undefined'
    assert output.get_column("liquor_type").dtype == pl.String, "The new variable type doesn't match"

@test
def test_is_premium_col(output, *args) -> None:
    """
    Test the new is_premium column.
    """
    assert output.get_column("is_premium") is not None, 'The column is_premium is undefined'
    assert output.get_column("is_premium").dtype == pl.Boolean, "The new variable type doesn't match"

@test
def test_bottle_size_col(output, *args) -> None:
    """
    Test the new bottle_size column.
    """
    assert output.get_column("bottle_size") is not None, 'The column bottle_size is undefined'
    assert output.get_column("bottle_size").dtype == pl.String, "The new variable type doesn't match"
