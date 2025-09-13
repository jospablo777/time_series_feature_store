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
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata
    description=(
        "Observed monthly aggregates from transaction-level sales (per store_brand x liquor_type). "
        "Used as base targets/exogenous signals for forecasting. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "monthly",
        "family": "raw_sales",
        "scope": "observed",             # not known in advance
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "calendar_month",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="sale_bottles_m", dtype=Float32,
            description="Total bottles sold in the month.",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_m", dtype=Float32,
            description="Total sales amount (USD) in the month.",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_m", dtype=Float32,
            description="Total liters sold in the month.",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_m_mean", dtype=Float32,
            description="Average retail price during the month.",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_m_mean", dtype=Float32,
            description="Average government profit margin during the month.",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=raw_sales_monthly_source,
)


raw_sales_weekly_fv = FeatureView(
    name="raw_sales_weekly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata
    description=(
        "Observed weekly aggregates from transaction-level sales (per store_brand x liquor_type). "
        "Monday-anchored weeks. Used as base targets/exogenous signals. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "weekly",
        "family": "raw_sales",
        "scope": "observed",
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "W-MON",
        "anchor": "W-MON",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="unique_id", dtype=String,
            description="Series identifier used by training pipelines (e.g., forecasting libs).",
            tags={"role": "series_id", "usage": "training_only", "known_in_advance": "false"}
        ),
        Field(
            name="sale_bottles_w", dtype=Float32,
            description="Total bottles sold in the week.",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_w", dtype=Float32,
            description="Total sales amount (USD) in the week.",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_w", dtype=Float32,
            description="Total liters sold in the week.",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_w_mean", dtype=Float32,
            description="Average retail price during the week.",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_w_mean", dtype=Float32,
            description="Average government profit margin during the week.",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=raw_sales_weekly_source,
)


# ------------------------------------------
# Specific to store brands
total_sales_by_store_monthly_fv = FeatureView(
    name="total_sales_by_store_monthly_fv",
    entities=[store_brand],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata 
    description=(
        "Observed monthly sales aggregates per store_brand, aggregated over all liquor types. "
        "Used as base exogenous signals/targets for forecasting. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "monthly",
        "family": "raw_sales",
        "scope": "observed",               # not known in advance
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "calendar_month",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
        "aggregated_over": "liquor_type",  # totals across all types
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="sale_bottles_m", dtype=Float32,
            description="Total bottles sold in the month (all liquor types).",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_m", dtype=Float32,
            description="Total sales amount (USD) in the month (all liquor types).",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_m", dtype=Float32,
            description="Total liters sold in the month (all liquor types).",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_m_mean", dtype=Float32,
            description="Average retail price during the month (store-level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_m_mean", dtype=Float32,
            description="Average government profit margin during the month (store-level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=total_sales_by_store_monthly_source,
)


total_sales_by_store_weekly_fv = FeatureView(
    name="total_sales_by_store_weekly_fv",
    entities=[store_brand],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata 
    description=(
        "Observed weekly sales aggregates per store_brand, aggregated over all liquor types. "
        "Monday-anchored weeks. Used as base exogenous signals/targets. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "weekly",
        "family": "raw_sales",
        "scope": "observed",
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "W-MON",
        "anchor": "W-MON",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
        "aggregated_over": "liquor_type",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="sale_bottles_w", dtype=Float32,
            description="Total bottles sold in the week (all liquor types).",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_w", dtype=Float32,
            description="Total sales amount (USD) in the week (all liquor types).",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_w", dtype=Float32,
            description="Total liters sold in the week (all liquor types).",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_w_mean", dtype=Float32,
            description="Average retail price during the week (store-level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_w_mean", dtype=Float32,
            description="Average government profit margin during the week (store-level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=total_sales_by_store_weekly_source,
)


# ------------------------------------------
# Specific to liquor types
total_sales_by_liquor_monthly_fv = FeatureView(
    name="total_sales_by_liquor_monthly_fv",
    entities=[liquor_type],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata 
    description=(
        "Observed monthly sales aggregates per liquor_type, aggregated over all store brands. "
        "Used as base exogenous signals/targets for forecasting. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "monthly",
        "family": "raw_sales",
        "scope": "observed",               # not known in advance
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "calendar_month",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
        "aggregated_over": "store_brand",  # totals across all stores
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="sale_bottles_m", dtype=Float32,
            description="Total bottles sold in the month (all stores).",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_m", dtype=Float32,
            description="Total sales amount (USD) in the month (all stores).",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_m", dtype=Float32,
            description="Total liters sold in the month (all stores).",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_m_mean", dtype=Float32,
            description="Average retail price during the month (liquor-type level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_m_mean", dtype=Float32,
            description="Average government profit margin during the month (liquor-type level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=total_sales_by_liquor_monthly_source,
)

total_sales_by_liquor_weekly_fv = FeatureView(
    name="total_sales_by_liquor_weekly_fv",
    entities=[liquor_type],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata 
    description=(
        "Observed weekly sales aggregates per liquor_type, aggregated over all store brands. "
        "Monday-anchored weeks. Used as base exogenous signals/targets. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "weekly",
        "family": "raw_sales",
        "scope": "observed",
        "sensitivity": "internal",
        "contains_pii": "false",
        "domain": "demand_forecasting",
        "window": "W-MON",
        "anchor": "W-MON",
        "timezone": "America/Costa_Rica",
        "currency": "USD",
        "source_system": "pos_sales",
        "aggregated_over": "store_brand",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="sale_bottles_w", dtype=Float32,
            description="Total bottles sold in the week (all stores).",
            tags={"unit": "bottles", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_dollars_w", dtype=Float32,
            description="Total sales amount (USD) in the week (all stores).",
            tags={"unit": "USD", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="sale_liters_w", dtype=Float32,
            description="Total liters sold in the week (all stores).",
            tags={"unit": "liters", "stat": "sum", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="retail_price_w_mean", dtype=Float32,
            description="Average retail price during the week (liquor-type level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
        Field(
            name="gov_profit_margin_w_mean", dtype=Float32,
            description="Average government profit margin during the week (liquor-type level).",
            tags={"unit": "USD", "stat": "mean", "null_policy": "0", "known_in_advance": "false"}
        ),
    ],
    online=True,
    source=total_sales_by_liquor_weekly_source,
)
