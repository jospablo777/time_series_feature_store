from feast import Entity, Project, ValueType

# Define a project for the feature repo
project = Project(name="feature_store_time_series", description="Our time series feature store")

# Core business keys
store_brand = Entity(name="store_brand", join_keys=["store_brand"], value_type=ValueType.STRING)
liquor_type = Entity(name="liquor_type", join_keys=["liquor_type"], value_type=ValueType.STRING)