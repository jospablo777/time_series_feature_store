from feast import Entity

# Core business keys
store_brand = Entity(name="store_brand", join_keys=["store_brand"])
liquor_type = Entity(name="liquor_type", join_keys=["liquor_type"])

# Time keys
week  = Entity(name="week_start",  join_keys=["week_start"])
month = Entity(name="month_start", join_keys=["month_start"])
year  = Entity(name="year",        join_keys=["year"])
