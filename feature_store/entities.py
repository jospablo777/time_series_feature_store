from feast import Entity, ValueType

store   = Entity("store_id",  join_keys=["store"],   value_type=ValueType.STRING)
item    = Entity("item_id",   join_keys=["itemno"],  value_type=ValueType.STRING)

# Period entities as timestamps (cleanest for time joins)
week_e  = Entity("week_start",  join_keys=["week_start"],  value_type=ValueType.UNIX_TIMESTAMP)
month_e = Entity("month_start", join_keys=["month_start"], value_type=ValueType.UNIX_TIMESTAMP)
