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
    nm = pl.col("name")

    data = data.with_columns(
        store_brand = (
            pl.when(nm.str.contains(r"SMOKIN[ '\-]*JOE'?S").fill_null(False)).then(pl.lit("Smokin' Joe's"))
            .when(nm.str.contains(r"\bCASEY'?S\b|GOODSTOP BY CASEY'?S").fill_null(False)).then(pl.lit("Casey's"))
            .when(nm.str.contains(r"KUM\s*&\s*GO").fill_null(False)).then(pl.lit("Kum & Go"))
            .when(nm.str.contains(r"\bHY-?VEE\b").fill_null(False)).then(pl.lit("Hy-Vee"))
            .when(nm.str.contains(r"\bFAREWAY\b").fill_null(False)).then(pl.lit("Fareway"))
            .when(nm.str.contains(r"KWIK").fill_null(False)).then(pl.lit("Kwik"))
            .when(nm.str.contains(r"\bYESWAY\b").fill_null(False)).then(pl.lit("Yesway"))
            .when(nm.str.contains(r"\bQUIK\s*TRIP\b").fill_null(False)).then(pl.lit("QuikTrip"))
            .when(nm.str.contains(r"\bWAL.?MART\b").fill_null(False)).then(pl.lit("Walmart"))
            .when(nm.str.contains(r"SAM'?S\s*CLUB").fill_null(False)).then(pl.lit("Sam's Club"))
            .when(nm.str.contains(r"\bTARGET\b|SUPER\s*TARGET").fill_null(False)).then(pl.lit("Target"))
            .when(nm.str.contains(r"\bCOSTCO\b").fill_null(False)).then(pl.lit("Costco"))
            .when(nm.str.contains(r"\bWALGREENS\b").fill_null(False)).then(pl.lit("Walgreens"))
            .when(nm.str.contains(r"\bCVS(\s*/\s*PHARMACY)?\b").fill_null(False)).then(pl.lit("CVS"))
            .when(nm.str.contains(r"\bCIRCLE\s*K\b").fill_null(False)).then(pl.lit("Circle K"))
            .when(nm.str.contains(r"\bBIG\s*10\s*MART\b").fill_null(False)).then(pl.lit("Big 10 Mart"))
            .when(nm.str.contains(r"7[-\s]*ELEVEN").fill_null(False)).then(pl.lit("7-Eleven"))
            .when(nm.str.contains(r"TOBACCO\s+OUTLET\s+PLUS").fill_null(False)).then(pl.lit("Tobacco Outlet Plus"))
            .when(nm.str.contains(r"CENTRAL\s*CITY").fill_null(False)).then(pl.lit("Central City Liquor"))
            .when(nm.str.contains(r"BENZ\s+DISTRIBUTING").fill_null(False)).then(pl.lit("Benz Distributing"))
            .when(nm.str.contains(r"CYCLONE\s+LIQUORS").fill_null(False)).then(pl.lit("Cyclone Liquors"))
            .when(nm.str.contains(r"WILKIE\s+LIQUORS").fill_null(False)).then(pl.lit("Wilkie Liquors"))
            .when(nm.str.contains(r"HAPPY'?S\s+WINE\s+&\s+SPIRITS").fill_null(False)).then(pl.lit("Happy's Wine & Spirits"))
            .when(nm.str.contains(r"CHARLIE'S\s+WINE\s+AND\s+SPIRITS").fill_null(False)).then(pl.lit("Charlie's Wine & Spirits"))
            .when(nm.str.contains(r"QUICK\s+SHOP").fill_null(False)).then(pl.lit("Quick Shop"))
            .when(nm.str.contains(r"OKOBOJI\s+AVENUE\s+LIQUOR").fill_null(False)).then(pl.lit("Okoboji Avenue Liquor"))
            .when(nm.str.contains(r"LOT-?A-?SPIRITS").fill_null(False)).then(pl.lit("Lot-A-Spirits"))
            .when(nm.str.contains(r"I-?80\s+LIQUOR").fill_null(False)).then(pl.lit("I-80 Liquor"))
            .when(nm.str.contains(r"J D SPIRITS").fill_null(False)).then(pl.lit("JD Spirits"))
            .when(nm.str.contains(r"KEOKUK\s+SPIRITS").fill_null(False)).then(pl.lit("Keokuk Spirits"))
            .when(nm.str.contains(r"BOOTLEGGIN").fill_null(False)).then(pl.lit("Bootleggin' Barzini's"))
            .when(nm.str.contains(r"PIT\s+STOP\s+LIQUORS").fill_null(False)).then(pl.lit("Pit Stop Liquors"))
            .when(nm.str.contains(r"SID'S\s+BEVERAGE").fill_null(False)).then(pl.lit("Sid's Beverage Shop"))
            .when(nm.str.contains(r"CORK\s+AND\s+BOTTLE").fill_null(False)).then(pl.lit("Cork and Bottle"))
            .when(nm.str.contains(r"LAKE\s+LIQUORS").fill_null(False)).then(pl.lit("Lake Liquors"))
            .when(nm.str.contains(r"B AND C LIQUOR").fill_null(False)).then(pl.lit("B & C Liquor"))
            .when(nm.str.contains(r"LICKETY\s+LIQUOR").fill_null(False)).then(pl.lit("Lickety Liquor"))
            .when(nm.str.contains(r"IOWA STREET MARKET").fill_null(False)).then(pl.lit("Iowa Street Market"))
            .when(nm.str.contains(r"GREAT\s+PASTIMES").fill_null(False)).then(pl.lit("Great Pastimes"))
            .when(nm.str.contains(r"ROUND\s+WINDOW").fill_null(False)).then(pl.lit("Round Window Liquor"))
            .when(nm.str.contains(r"CELTICS\s+BEVERAGE").fill_null(False)).then(pl.lit("Celtics Beverage Co"))
            .otherwise(pl.lit("Other"))
        ).cast(pl.String)  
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
    assert output.get_column("store_brand").dtype == pl.String, "The new variable type doesn't match"