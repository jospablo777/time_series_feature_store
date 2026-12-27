import polars as pl
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Each brand, with the pattern we look for in the name of the store. The \b means "here starts or
# ends a word", \s+ is one or more spaces, and a ? makes the character before it optional.
#
# Polars checks the patterns in order and stays with the first one that matches.
BRANDS = {
    "Smokin' Joe's": r"SMOKIN[ '\-]*JOE'?S",
    "Casey's": r"\bCASEY'?S\b",
    # Maverik bought Kum & Go in 2023, and in July 2025 the stores of Iowa began to change their
    # name. For us they are the same customer. With two brands, Kum & Go would vanish one day, and
    # Maverik would be born without a past to learn from.
    "Maverik": r"\bMAVERIK\b|KUM\s*&\s*GO",
    "Hy-Vee": r"\bHY-?VEE\b",
    "Fareway": r"\bFAREWAY\b",
    "Kwik": r"KWIK",
    "Yesway": r"\bYESWAY\b",
    "QuikTrip": r"\bQUIK\s*TRIP\b",
    "Walmart": r"\bWAL.?MART\b",
    "Sam's Club": r"SAM'?S\s*CLUB",
    "Target": r"\bTARGET\b|SUPER\s*TARGET",
    "Costco": r"\bCOSTCO\b",
    "Walgreens": r"\bWALGREENS\b",
    "CVS": r"\bCVS\b",
    "Circle K": r"\bCIRCLE\s*K\b",
    "Big 10 Mart": r"\bBIG\s*10\s*MART\b",
    "7-Eleven": r"7[-\s]*ELEVEN",
    "Tobacco Outlet Plus": r"TOBACCO\s+OUTLET\s+PLUS",
    "Central City Liquor": r"CENTRAL\s*CITY",
    "Benz Distributing": r"BENZ\s+DISTRIBUTING",
    "Cyclone Liquors": r"CYCLONE\s+LIQUORS",
    "Wilkie Liquors": r"WILKIE\s+LIQUORS",
    "Happy's Wine & Spirits": r"HAPPY'?S\s+WINE\s+&\s+SPIRITS",
    "Charlie's Wine & Spirits": r"CHARLIE'S\s+WINE\s+AND\s+SPIRITS",
    "Quick Shop": r"QUICK\s+SHOP",
    "Okoboji Avenue Liquor": r"OKOBOJI\s+AVENUE\s+LIQUOR",
    "Lot-A-Spirits": r"LOT-?A-?SPIRITS",
    "I-80 Liquor": r"I-?80\s+LIQUOR",
    "JD Spirits": r"J D SPIRITS",
    "Keokuk Spirits": r"KEOKUK\s+SPIRITS",
    "Bootleggin' Barzini's": r"BOOTLEGGIN",
    "Pit Stop Liquors": r"PIT\s+STOP\s+LIQUORS",
    "Sid's Beverage Shop": r"SID'S\s+BEVERAGE",
    "Cork and Bottle": r"CORK\s+AND\s+BOTTLE",
    "Lake Liquors": r"LAKE\s+LIQUORS",
    "B & C Liquor": r"B AND C LIQUOR",
    "Lickety Liquor": r"LICKETY\s+LIQUOR",
    "Iowa Street Market": r"IOWA STREET MARKET",
    "Great Pastimes": r"GREAT\s+PASTIMES",
    "Round Window Liquor": r"ROUND\s+WINDOW",
    "Celtics Beverage Co": r"CELTICS\s+BEVERAGE",
}


@transformer
def transform(data, *args, **kwargs):
    """
    Finds the brand of each store in its name.

    Iowa has more than 3,500 stores in this data, and many of them sell a few bottles a week. That
    is too little to forecast one by one. With the brand we group them into 42 customers, and that
    is the level we forecast.

    New variables:
        store_brand (String): the brand of the store. The stores without a brand in our list go
                              together under "Other".

    Args:
        data (pl.LazyFrame): the output from the upstream parent block.

    Returns:
        pl.LazyFrame: the same rows, with the new variable added.
    """
    name = pl.col("store_name").str

    # when() works like the CASE of SQL. We start with a condition that is never true, so the loop
    # can add one WHEN for each brand. Without the loop we would write 41 almost equal lines.
    brand = pl.when(False).then(None)
    for store_brand, pattern in BRANDS.items():
        brand = brand.when(name.contains(pattern)).then(pl.lit(store_brand))

    report("Finding the brand of each store.", **kwargs)
    return data.with_columns(brand.otherwise(pl.lit("Other")).alias("store_brand"))


@test
def test_store_brand_col(output, *args) -> None:
    """
    The new store_brand column is text.
    """
    dtype = output.collect_schema()["store_brand"]
    assert dtype == pl.String, f"store_brand should be String, got {dtype}"


@test
def test_brands_are_known(output, *args) -> None:
    """
    The brand is part of the key of our feature store. A null, or a brand out of our list, would
    become a series that no model knows.
    """
    found = output.select(pl.col("store_brand").unique()).collect().to_series().to_list()
    unknown = set(found) - {*BRANDS, "Other"}
    assert not unknown, f"Unknown store brands: {sorted(map(str, unknown))}"
