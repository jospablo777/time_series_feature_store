"""
The entities are the "who" of our features. With a store brand, a type of liquor and a week, Feast
can find the row you are asking for.
"""
from feast import Entity, Project, ValueType

project = Project(
    name="iowa_liquor_sales",
    description="Features to forecast how many bottles each customer will buy, week by week",
    owner="Forecasting team",
)

store_brand = Entity(
    name="store_brand",
    value_type=ValueType.STRING,
    description="Our customer: a chain of stores, like Hy-Vee. The stores without a chain go under Other",
)

liquor_type = Entity(
    name="liquor_type",
    value_type=ValueType.STRING,
    description="What they buy: Whisky, Vodka, Rum...",
)

week = Entity(
    name="week",
    value_type=ValueType.STRING,
    description="The Monday of the week we want to forecast, as text: 2026-11-30",
)
