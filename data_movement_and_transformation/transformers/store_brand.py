import polars as pl
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(data, *args, **kwargs):
    """
    Ingest data from the upstring parent block and creates new 'price and sales' related variables. 

    New variables: 
        store_brand (Utf8): classifies the main brand of the store.

    Args:
        data (pl.DataFrame): The output from the upstream parent block

    Returns:
        data (pl.DataFrame): a data frame with new variables added.
    """
    data = data.with_columns(
        pl.when(pl.col("name").str.contains(r"SMOKIN[ '\-]*JOE'?S"))                      .then("Smokin' Joe's")
        .when(pl.col("name").str.contains(r"\bCASEY'?S\b|GOODSTOP BY CASEY'?S"))          .then("Casey's")
        .when(pl.col("name").str.contains(r"KUM\s*&\s*GO"))                               .then("Kum & Go")
        .when(pl.col("name").str.contains(r"\bHY-?VEE\b"))                                .then("Hy-Vee")
        .when(pl.col("name").str.contains(r"\bFAREWAY\b"))                                .then("Fareway")
        .when(pl.col("name").str.contains(r"KWIK\s*STAR"))                                .then("Kwik Star")
        .when(pl.col("name").str.contains(r"KWIK\s*SHOP"))                                .then("Kwik Shop")
        .when(pl.col("name").str.contains(r"KWIK\s*STOP|KWIK\s*SPIRITS"))                 .then("Kwik Stop")
        .when(pl.col("name").str.contains(r"\bYESWAY\b"))                                 .then("Yesway")
        .when(pl.col("name").str.contains(r"\bQUIK\s*TRIP\b"))                            .then("QuikTrip")
        .when(pl.col("name").str.contains(r"\bWAL.?MART\b"))                              .then("Walmart")
        .when(pl.col("name").str.contains(r"SAM'?S\s*CLUB"))                              .then("Sam's Club")
        .when(pl.col("name").str.contains(r"\bTARGET\b|SUPER\s*TARGET"))                  .then("Target")
        .when(pl.col("name").str.contains(r"\bCOSTCO\b"))                                 .then("Costco")
        .when(pl.col("name").str.contains(r"\bWALGREENS\b"))                              .then("Walgreens")
        .when(pl.col("name").str.contains(r"\bCVS(\s*/\s*PHARMACY)?\b"))                  .then("CVS")
        .when(pl.col("name").str.contains(r"\bCIRCLE\s*K\b"))                             .then("Circle K")
        .when(pl.col("name").str.contains(r"\bBIG\s*10\s*MART\b"))                        .then("Big 10 Mart")
        .when(pl.col("name").str.contains(r"7[-\s]*ELEVEN"))                              .then("7-Eleven")
        .when(pl.col("name").str.contains(r"TOBACCO\s+OUTLET\s+PLUS"))                    .then("Tobacco Outlet Plus")
        .otherwise("Other")
        .alias("store_brand")
    )

    print("Store brand classification, done.")
    return data


@test
def test_output(output, *args) -> None:
    """
    Test the output exists.
    """
    assert output is not None, 'The output is undefined'

@test
def test_store_brand_col(output, *args) -> None:
    """
    Test the new liquor_type column.
    """
    assert output.get_column("store_brand") is not None, 'The column store_brand is undefined'
    assert output.get_column("store_brand").dtype is pl.Utf8, "The new variable type doesn't match"