from datetime import timedelta
from feast import FeatureView, Field
from feast.types import Bool
from entities import store_brand, liquor_type
from data_sources.dummy_sources import liquor_dummies_source, store_brand_dummies_source


liquor_type_dummies_fv = FeatureView(
    name="liquor_type_dummies_fv",
    entities=[liquor_type],
    ttl=None,  # Static identity features; avoid huge TTLs. Use None so PIT join always uses latest.
    
    # FeatureView-level metadata 
    description=(
        "One-hot encoding of the liquor_type entity. Deterministic from the entity key; "
        "useful for models that expect numeric-only inputs. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "family": "dummy",
        "level": "liquor_type",
        "encoding": "one_hot",
        "scope": "future_known",
        "sensitivity": "public",
        "domain": "demand_forecasting",
        "cardinality": "10",
        "sparsity": "1-of-K",
        "entity_attribute": "true",
    },

    # Feature-level schema with metadata
    schema=[
        # One-hot flags (exactly one True per liquor_type)
        Field(name="liquor_type_Brandy",   dtype=Bool,
              description="1 if liquor_type == 'Brandy', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Cream",    dtype=Bool,
              description="1 if liquor_type == 'Cream', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Gin",      dtype=Bool,
              description="1 if liquor_type == 'Gin', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Mezcal",   dtype=Bool,
              description="1 if liquor_type == 'Mezcal', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Other",    dtype=Bool,
              description="1 if liquor_type is unclassified/other, else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Rum",      dtype=Bool,
              description="1 if liquor_type == 'Rum', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Schnapps", dtype=Bool,
              description="1 if liquor_type == 'Schnapps', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Tequila",  dtype=Bool,
              description="1 if liquor_type == 'Tequila', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Vodka",    dtype=Bool,
              description="1 if liquor_type == 'Vodka', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="liquor_type_Whisky",   dtype=Bool,
              description="1 if liquor_type == 'Whisky', else 0.",
              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
    ],
    online=True,
    source=liquor_dummies_source,
)


store_brand_dummies_fv = FeatureView(
    name="store_brand_dummies_fv",
    entities=[store_brand],
    ttl=None,  # Static identity features; avoid huge TTLs. Deterministic from entity key.

    # FeatureView-level metadata 
    description=(
        "One-hot encoding of the store_brand entity. Deterministic from the entity key; "
        "useful for models that expect numeric-only inputs. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "family": "dummy",
        "level": "store_brand",
        "encoding": "one_hot",
        "scope": "future_known",
        "sensitivity": "public",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "cardinality": "40+",
        "sparsity": "1-of-K",
        "entity_attribute": "true",
    },

    # Feature-level schema with metadata
    schema=[
        # One-hot flags (exactly one True per store brand; 'other' covers uncatalogued brands)
        Field(name="store_brand_7eleven",               dtype=Bool, description="1 if store_brand == '7-Eleven', else 0.",                  tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_b__c_liquor",           dtype=Bool, description="1 if store_brand == 'B & C Liquor', else 0.",              tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_benz_distributing",     dtype=Bool, description="1 if store_brand == 'Benz Distributing', else 0.",         tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_big_10_mart",           dtype=Bool, description="1 if store_brand == 'Big 10 Mart', else 0.",               tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_bootleggin_barzinis",   dtype=Bool, description="1 if store_brand == \"Bootleggin' Barzini's\", else 0.",   tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_cvs",                   dtype=Bool, description="1 if store_brand == 'CVS', else 0.",                        tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_caseys",                dtype=Bool, description="1 if store_brand == \"Casey's\", else 0.",                  tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_celtics_beverage_co",   dtype=Bool, description="1 if store_brand == 'Celtics Beverage Co', else 0.",       tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_central_city_liquor",   dtype=Bool, description="1 if store_brand == 'Central City Liquor', else 0.",       tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_charlies_wine__spirits",dtype=Bool, description="1 if store_brand == \"Charlie's Wine & Spirits\", else 0.",tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_circle_k",              dtype=Bool, description="1 if store_brand == 'Circle K', else 0.",                   tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_cork_and_bottle",       dtype=Bool, description="1 if store_brand == 'Cork and Bottle', else 0.",           tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_costco",                dtype=Bool, description="1 if store_brand == 'Costco', else 0.",                     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_cyclone_liquors",       dtype=Bool, description="1 if store_brand == 'Cyclone Liquors', else 0.",           tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_fareway",               dtype=Bool, description="1 if store_brand == 'Fareway', else 0.",                    tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_great_pastimes",        dtype=Bool, description="1 if store_brand == 'Great Pastimes', else 0.",            tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_happys_wine__spirits",  dtype=Bool, description="1 if store_brand == \"Happy's Wine & Spirits\", else 0.",  tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_hyvee",                 dtype=Bool, description="1 if store_brand == 'Hy-Vee', else 0.",                     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_i80_liquor",            dtype=Bool, description="1 if store_brand == 'I-80 Liquor', else 0.",                tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_iowa_street_market",    dtype=Bool, description="1 if store_brand == 'Iowa Street Market', else 0.",         tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_jd_spirits",            dtype=Bool, description="1 if store_brand == 'JD Spirits', else 0.",                 tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_keokuk_spirits",        dtype=Bool, description="1 if store_brand == 'Keokuk Spirits', else 0.",            tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_kum__go",               dtype=Bool, description="1 if store_brand == 'Kum & Go', else 0.",                   tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_kwik",                  dtype=Bool, description="1 if store_brand == 'Kwik', else 0.",                       tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_lake_liquors",          dtype=Bool, description="1 if store_brand == 'Lake Liquors', else 0.",               tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_lickety_liquor",        dtype=Bool, description="1 if store_brand == 'Lickety Liquor', else 0.",            tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_lotaspirits",           dtype=Bool, description="1 if store_brand == 'LotaSpirits', else 0.",                tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_okoboji_avenue_liquor", dtype=Bool, description="1 if store_brand == 'Okoboji Avenue Liquor', else 0.",     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_other",                 dtype=Bool, description="1 if store_brand is not in the known catalog, else 0.",     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0", "catch_all": "true"}),
        Field(name="store_brand_pit_stop_liquors",      dtype=Bool, description="1 if store_brand == 'Pit Stop Liquors', else 0.",          tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_quick_shop",            dtype=Bool, description="1 if store_brand == 'Quick Shop', else 0.",                 tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_quiktrip",              dtype=Bool, description="1 if store_brand == 'QuikTrip', else 0.",                   tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_round_window_liquor",   dtype=Bool, description="1 if store_brand == 'Round Window Liquor', else 0.",       tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_sams_club",             dtype=Bool, description="1 if store_brand == 'Sam's Club', else 0.",                 tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_sids_beverage_shop",    dtype=Bool, description="1 if store_brand == 'Sid's Beverage Shop', else 0.",        tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_smokin_joes",           dtype=Bool, description="1 if store_brand == \"Smokin' Joes\", else 0.",             tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_target",                dtype=Bool, description="1 if store_brand == 'Target', else 0.",                     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_tobacco_outlet_plus",   dtype=Bool, description="1 if store_brand == 'Tobacco Outlet Plus', else 0.",       tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_walgreens",             dtype=Bool, description="1 if store_brand == 'Walgreens', else 0.",                  tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_walmart",               dtype=Bool, description="1 if store_brand == 'Walmart', else 0.",                    tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_wilkie_liquors",        dtype=Bool, description="1 if store_brand == 'Wilkie Liquors', else 0.",             tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
        Field(name="store_brand_yesway",                dtype=Bool, description="1 if store_brand == 'Yesway', else 0.",                     tags={"role": "one_hot", "known_in_advance": "true", "null_policy": "0"}),
    ],
    online=True,
    source=store_brand_dummies_source,
)
