from datetime import timedelta
from feast import FeatureView, Field
from feast.types import  Float32, String
from entities import store_brand, liquor_type
from data_sources.raw_sales_sources import (raw_sales_monthly_source, 
                                            raw_sales_weekly_source, 
                                            total_sales_by_store_monthly_source,
                                            total_sales_by_store_weekly_source,
                                            total_sales_by_liquor_monthly_source,
                                            total_sales_by_liquor_weekly_source)



raw_sales_monthly_fv = FeatureView(
    name="raw_sales_monthly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="sale_bottles_m",             dtype=Float32),
        Field(name="sale_dollars_m",             dtype=Float32),
        Field(name="sale_liters_m",              dtype=Float32),
        Field(name="retail_price_m_mean",        dtype=Float32),
        Field(name="gov_profit_margin_m_mean",   dtype=Float32),
    ],
    online=True,
    source=raw_sales_monthly_source,
    tags={"grain": "monthly", "family": "raw_sales"},
)

raw_sales_weekly_fv = FeatureView(
    name="raw_sales_weekly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="unique_id",                  dtype=String),
        Field(name="sale_bottles_w",             dtype=Float32),
        Field(name="sale_dollars_w",             dtype=Float32),
        Field(name="sale_liters_w",              dtype=Float32),
        Field(name="retail_price_w_mean",        dtype=Float32),
        Field(name="gov_profit_margin_w_mean",   dtype=Float32),
    ],
    online=True,
    source=raw_sales_weekly_source,
    tags={"grain": "weekly", "family": "raw_sales"},
)


# ------------------------------------------
# Specific to store brands
total_sales_by_store_monthly_fv = FeatureView(
    name="total_sales_by_store_monthly_fv",
    entities=[store_brand],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="sale_bottles_m",             dtype=Float32),
        Field(name="sale_dollars_m",             dtype=Float32),
        Field(name="sale_liters_m",              dtype=Float32),
        Field(name="retail_price_m_mean",        dtype=Float32),
        Field(name="gov_profit_margin_m_mean",   dtype=Float32),
    ],
    online=True,
    source=total_sales_by_store_monthly_source,
    tags={"grain": "monthly", "family": "raw_sales"},
)

total_sales_by_store_weekly_fv = FeatureView(
    name="total_sales_by_store_weekly_fv",
    entities=[store_brand],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="sale_bottles_w",             dtype=Float32),
        Field(name="sale_dollars_w",             dtype=Float32),
        Field(name="sale_liters_w",              dtype=Float32),
        Field(name="retail_price_w_mean",        dtype=Float32),
        Field(name="gov_profit_margin_w_mean",   dtype=Float32),
    ],
    online=True,
    source=total_sales_by_store_weekly_source,
    tags={"grain": "weekly", "family": "raw_sales"},
)

# ------------------------------------------
# Specific to liquor types
total_sales_by_liquor_monthly_fv = FeatureView(
    name="total_sales_by_liquor_monthly_fv",
    entities=[liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="sale_bottles_m",             dtype=Float32),
        Field(name="sale_dollars_m",             dtype=Float32),
        Field(name="sale_liters_m",              dtype=Float32),
        Field(name="retail_price_m_mean",        dtype=Float32),
        Field(name="gov_profit_margin_m_mean",   dtype=Float32),
    ],
    online=True,
    source=total_sales_by_liquor_monthly_source,
    tags={"grain": "monthly", "family": "raw_sales"},
)

total_sales_by_liquor_weekly_fv = FeatureView(
    name="total_sales_by_liquor_weekly_fv",
    entities=[liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="sale_bottles_w",             dtype=Float32),
        Field(name="sale_dollars_w",             dtype=Float32),
        Field(name="sale_liters_w",              dtype=Float32),
        Field(name="retail_price_w_mean",        dtype=Float32),
        Field(name="gov_profit_margin_w_mean",   dtype=Float32),
    ],
    online=True,
    source=total_sales_by_liquor_weekly_source,
    tags={"grain": "weekly", "family": "raw_sales"},
)