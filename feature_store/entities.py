from feast import Entity, Project, ValueType

# Define a project for the feature repo
project = Project(name="feature_store_time_series", description="Our time series feature store")

# Core business keys
store_brand = Entity(name="store_brand", join_keys=["store_brand"], value_type=ValueType.STRING)
liquor_type = Entity(name="liquor_type", join_keys=["liquor_type"], value_type=ValueType.STRING)

# Time keys
week  = Entity(name="week_start",  join_keys=["week_start"],   value_type=ValueType.UNIX_TIMESTAMP)
month = Entity(name="month_start", join_keys=["month_start"],  value_type=ValueType.UNIX_TIMESTAMP)
#year  = Entity(name="year",        join_keys=["year"],         value_type=ValueType.INT32)
