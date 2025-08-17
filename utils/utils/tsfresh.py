import pandas as pd
import numpy as np
from tsfresh.feature_extraction import extract_features
from tsfresh.utilities.dataframe_functions import roll_time_series
from tsfresh.feature_extraction.settings import MinimalFCParameters

# ---- Choose a lean but useful set (override MinimalFCParameters) ----
from tsfresh.feature_extraction import feature_calculators as fc

def fc_params_weekly():
    params = MinimalFCParameters()
    # Add a few extras that work with 26–52 points
    params.update({
        "autocorrelation": [{"lag": lag} for lag in [1,2,4,12]],
        "partial_autocorrelation": [{"lag": lag} for lag in [1,2,4,12]],
        "fft_aggregated": [{"aggtype": t} for t in ["centroid","variance","skew"]],
        "linear_trend": [{"attr": a} for a in ["slope","intercept","rvalue"]],
        "mean_abs_change": None,
        "absolute_sum_of_changes": None,
        "binned_entropy": [{"max_bins": 10}],
        "quantile": [{"q": q} for q in [0.1, 0.5, 0.9]],
        "standard_deviation": None,
        "variance": None,
        "skewness": None,
        "kurtosis": None,
    })
    return params

def build_tsfresh_windows(df, id_cols, time_col, value_col, window_size, stride=1):
    """
    df: tidy table with id_cols + time_col + value_col; one row per time.
    Returns a rolled DataFrame ready for tsfresh.extract_features, with:
      - 'id' (combined id)
      - 'time' (original time)
      - 'value' (series value)
      - 'id_window' (unique id per window, used as column_id in tsfresh)
      - 'window_end' (end timestamp for the window)
    """
    # tsfresh expects a single id column; combine id_cols
    df = df.copy()
    df["__id__"] = df[id_cols].astype(str).agg("|".join, axis=1)
    df = df.rename(columns={time_col: "time", value_col: "value"})

    rolled = roll_time_series(
        df[["__id__", "time", "value"]],
        column_id="__id__", column_sort="time", column_kind=None, column_value=None,
        rolling_direction=1,               # forward in time
        max_timeshift=window_size - 1,     # window_size points
        min_timeshift=window_size - 1,     # exact size
    )

    # Keep only every 'stride'th window end (stride=1 => all)
    rolled["row_number"] = rolled.groupby(["__id__", "time"]).cumcount()
    rolled = rolled[rolled["row_number"] % stride == 0].drop(columns="row_number")

    # Create a unique window id (per entity, per window end)
    rolled["id_window"] = rolled["__id__"] + "||" + rolled["time"].astype("int64").astype(str)
    rolled["window_end"] = rolled["time"]

    return rolled

def tsfresh_for_weekly(weekly_df):
    """
    weekly_df columns (at least):
      ['store','vendor','geo_id','liquor_type','week_start','sale_bottles_w']
    """
    id_cols   = ["store","vendor","geo_id","liquor_type"]
    time_col  = "week_start"
    value_col = "sale_bottles_w"   # choose your main target (or repeat for dollars)
    win       = 26                 # or 52 if you have depth

    rolled = build_tsfresh_windows(weekly_df, id_cols, time_col, value_col, window_size=win)
    # tsfresh extract
    feats = extract_features(
        rolled.rename(columns={"id_window":"id"}),         # tsfresh needs 'id' and 'time' and 'value'
        column_id="id",
        column_sort="time",
        default_fc_parameters=fc_params_weekly(),
        n_jobs=0,
        disable_progressbar=True,
        impute_function=None,  # don't impute here; keep NaNs for debugging
    ).reset_index().rename(columns={"id":"id"})

    # Split id back to columns + join window_end
    id_split = rolled[["id_window","__id__","window_end"]].drop_duplicates()
    id_split[["store","vendor","geo_id","liquor_type"]] = id_split["__id__"].str.split("|", expand=True)
    out = feats.merge(id_split, left_on="id", right_on="id_window", how="left").drop(columns=["id","id_window","__id__"])

    # Feast join keys & timestamp
    out["week_start"] = pd.to_datetime(out["window_end"])
    out["year"] = out["week_start"].dt.year.astype(int)
    return out

def tsfresh_for_monthly(monthly_df):
    id_cols   = ["store","vendor","geo_id","liquor_type"]
    time_col  = "month_start"
    value_col = "sale_bottles_m"
    win       = 12   # 12 months

    rolled = build_tsfresh_windows(monthly_df, id_cols, time_col, value_col, window_size=win)
    feats = extract_features(
        rolled.rename(columns={"id_window":"id"}),
        column_id="id",
        column_sort="time",
        default_fc_parameters=fc_params_weekly(),   # reuse; works fine for 12 points
        n_jobs=0, disable_progressbar=True, impute_function=None,
    ).reset_index().rename(columns={"id":"id"})

    id_split = rolled[["id_window","__id__","window_end"]].drop_duplicates()
    id_split[["store","vendor","geo_id","liquor_type"]] = id_split["__id__"].str.split("|", expand=True)
    out = feats.merge(id_split, left_on="id", right_on="id_window", how="left").drop(columns=["id","id_window","__id__"])
    out["month_start"] = pd.to_datetime(out["window_end"])
    out["year"] = out["month_start"].dt.year.astype(int)
    return out