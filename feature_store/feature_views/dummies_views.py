from datetime import timedelta
from feast import FeatureView, Field
from feast.types import Bool
from entities import store_brand, liquor_type
from data_sources.dummy_sources import liquor_dummies_source, store_brand_dummies_source


liquor_type_dummies_fv = FeatureView(
    name="liquor_type_dummies_fv",
    entities=[liquor_type],
    ttl=timedelta(days=365*50), # 50 years. Be careful here, this is an antipattern
    schema=[
        Field(name="liquor_type_Brandy",     dtype=Bool),
        Field(name="liquor_type_Cream",      dtype=Bool),
        Field(name="liquor_type_Gin",        dtype=Bool),
        Field(name="liquor_type_Mezcal",     dtype=Bool),
        Field(name="liquor_type_Other",      dtype=Bool),
        Field(name="liquor_type_Rum",        dtype=Bool),
        Field(name="liquor_type_Schnapps",   dtype=Bool),
        Field(name="liquor_type_Tequila",    dtype=Bool),
        Field(name="liquor_type_Vodka",      dtype=Bool),
        Field(name="liquor_type_Whisky",     dtype=Bool), 
    ],
    online=True,
    source=liquor_dummies_source,
    tags={"family": "dummy", "level": "liquor_type"},
)


store_brand_dummies_fv = FeatureView(
    name="store_brand_dummies_fv",
    entities=[store_brand],
    ttl=timedelta(days=365 * 50),   # static-ish features; consider materialize with a wide window
    schema=[
        Field(name="store_brand_7eleven",                dtype=Bool),
        Field(name="store_brand_b__c_liquor",            dtype=Bool),
        Field(name="store_brand_benz_distributing",      dtype=Bool),
        Field(name="store_brand_big_10_mart",            dtype=Bool),
        Field(name="store_brand_bootleggin_barzinis",    dtype=Bool),
        Field(name="store_brand_cvs",                    dtype=Bool),
        Field(name="store_brand_caseys",                 dtype=Bool),
        Field(name="store_brand_celtics_beverage_co",    dtype=Bool),
        Field(name="store_brand_central_city_liquor",    dtype=Bool),
        Field(name="store_brand_charlies_wine__spirits", dtype=Bool),
        Field(name="store_brand_circle_k",               dtype=Bool),
        Field(name="store_brand_cork_and_bottle",        dtype=Bool),
        Field(name="store_brand_costco",                 dtype=Bool),
        Field(name="store_brand_cyclone_liquors",        dtype=Bool),
        Field(name="store_brand_fareway",                dtype=Bool),
        Field(name="store_brand_great_pastimes",         dtype=Bool),
        Field(name="store_brand_happys_wine__spirits",   dtype=Bool),
        Field(name="store_brand_hyvee",                  dtype=Bool),
        Field(name="store_brand_i80_liquor",             dtype=Bool),
        Field(name="store_brand_iowa_street_market",     dtype=Bool),
        Field(name="store_brand_jd_spirits",             dtype=Bool),
        Field(name="store_brand_keokuk_spirits",         dtype=Bool),
        Field(name="store_brand_kum__go",                dtype=Bool),
        Field(name="store_brand_kwik",                   dtype=Bool),
        Field(name="store_brand_lake_liquors",           dtype=Bool),
        Field(name="store_brand_lickety_liquor",         dtype=Bool),
        Field(name="store_brand_lotaspirits",            dtype=Bool),
        Field(name="store_brand_okoboji_avenue_liquor",  dtype=Bool),
        Field(name="store_brand_other",                  dtype=Bool),
        Field(name="store_brand_pit_stop_liquors",       dtype=Bool),
        Field(name="store_brand_quick_shop",             dtype=Bool),
        Field(name="store_brand_quiktrip",               dtype=Bool),
        Field(name="store_brand_round_window_liquor",    dtype=Bool),
        Field(name="store_brand_sams_club",              dtype=Bool),
        Field(name="store_brand_sids_beverage_shop",     dtype=Bool),
        Field(name="store_brand_smokin_joes",            dtype=Bool),
        Field(name="store_brand_target",                 dtype=Bool),
        Field(name="store_brand_tobacco_outlet_plus",    dtype=Bool),
        Field(name="store_brand_walgreens",              dtype=Bool),
        Field(name="store_brand_walmart",                dtype=Bool),
        Field(name="store_brand_wilkie_liquors",         dtype=Bool),
        Field(name="store_brand_yesway",                 dtype=Bool),
    ],
    online=True,
    source=store_brand_dummies_source,
    tags={"family": "dummy", "level": "store_brand"},
)