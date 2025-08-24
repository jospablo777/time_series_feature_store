import pandas as pd
from tsfresh.feature_extraction import extract_features
from tsfresh.utilities.dataframe_functions import roll_time_series
from tsfresh.feature_extraction.settings import MinimalFCParameters
from tsfresh.utilities.dataframe_functions import impute as tsfresh_impute

def fc_params_weekly():
    params = MinimalFCParameters()
    params.update({
        "autocorrelation": [{"lag": lag} for lag in [1, 2, 4, 12]],
        "partial_autocorrelation": [{"lag": lag} for lag in [1, 2, 4, 12]],
        "fft_aggregated": [{"aggtype": t} for t in ["centroid", "variance", "skew"]],
        "linear_trend": [{"attr": a} for a in ["slope", "intercept", "rvalue"]],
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
    df = df.copy()
    df["__id__"] = df[id_cols].astype(str).agg("|".join, axis=1)
    df = df.rename(columns={time_col: "time", value_col: "value"})

    rolled = roll_time_series(
        df[["__id__", "time", "value"]],
        column_id="__id__", column_sort="time",
        rolling_direction=1,
        max_timeshift=window_size - 1,
        min_timeshift=window_size - 1,
    )

    # If roll_time_series injected its own 'id', drop it to avoid duplicates later
    rolled = rolled.drop(columns=["id"], errors="ignore")

    rolled["row_number"] = rolled.groupby(["__id__", "time"]).cumcount()
    rolled = rolled[rolled["row_number"] % stride == 0].drop(columns="row_number")

    rolled["id_window"] = rolled["__id__"] + "||" + rolled["time"].astype("int64").astype(str)
    rolled["window_end"] = rolled["time"]
    return rolled

def tsfresh_for_weekly(weekly_df, use_impute: bool = False, n_jobs: int = 1):
    id_cols   = ["store_brand", "liquor_type"]
    time_col  = "week_start"
    value_col = "sale_bottles_w"
    win       = 26

    rolled = build_tsfresh_windows(weekly_df, id_cols, time_col, value_col, window_size=win)

    ts_in = rolled.rename(columns={"id_window": "id"})[["id", "time", "value"]]
    ts_in["id"] = ts_in["id"].astype(str)

    feats = extract_features(
        ts_in,
        column_id="id",
        column_sort="time",
        default_fc_parameters=fc_params_weekly(),
        n_jobs=n_jobs,
        disable_progressbar=True,
        impute_function=(tsfresh_impute if use_impute else None),
    )
    feats.index.name = "id"
    feats = feats.reset_index()
    feats["id"] = feats["id"].astype(str)

    id_split = rolled[["id_window", "__id__", "window_end"]].drop_duplicates()
    id_split["id_window"] = id_split["id_window"].astype(str)
    id_split[["store_brand", "liquor_type"]] = id_split["__id__"].str.split("|", expand=True)

    out = (feats.merge(id_split, left_on="id", right_on="id_window", how="left")
                .drop(columns=["id", "id_window", "__id__"]))

    out["week_start"] = pd.to_datetime(out["window_end"])
    out["year"] = out["week_start"].dt.year.astype(int)

    return out


def tsfresh_for_monthly(monthly_df, use_impute: bool = False, n_jobs: int = 1):
    id_cols   = ["store_brand", "liquor_type"]
    time_col  = "month_start"
    value_col = "sale_bottles_m"
    win       = 12

    rolled = build_tsfresh_windows(monthly_df, id_cols, time_col, value_col, window_size=win)

    ts_in = rolled.rename(columns={"id_window": "id"})[["id", "time", "value"]]
    ts_in["id"] = ts_in["id"].astype(str)

    feats = extract_features(
        ts_in,
        column_id="id",
        column_sort="time",
        default_fc_parameters=fc_params_weekly(),
        n_jobs=n_jobs,
        disable_progressbar=True,
        impute_function=(tsfresh_impute if use_impute else None),
    )

    # Make sure the index has the right name, then reset to a real column
    feats.index.name = "id"
    feats = feats.reset_index()
    feats["id"] = feats["id"].astype(str)

    # put back keys
    id_split = rolled[["id_window", "__id__", "window_end"]].drop_duplicates()
    id_split["id_window"] = id_split["id_window"].astype(str)
    id_split[["store_brand", "liquor_type"]] = id_split["__id__"].str.split("|", expand=True)

    out = (feats.merge(id_split, left_on="id", right_on="id_window", how="left")
                .drop(columns=["id", "id_window", "__id__"]))

    out["month_start"] = pd.to_datetime(out["window_end"])
    out["year"] = out["month_start"].dt.year.astype(int)

    return out


