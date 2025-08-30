import pandas as pd
from tsfresh.feature_extraction import extract_features
from tsfresh.utilities.dataframe_functions import roll_time_series
from tsfresh.feature_extraction.settings import MinimalFCParameters
from tsfresh.utilities.dataframe_functions import impute as tsfresh_impute


# -------- Feature config (safe for forecasting) --------
def _fc_params():
    """
    Shared feature set for weekly & monthly.
    Chosen to be stable, fast, and easy to recompute at inference.
    """
    p = MinimalFCParameters()
    p.update({
        # Dependence
        "autocorrelation":        [{"lag": lag} for lag in [1, 2, 4, 12]],
        "partial_autocorrelation":[{"lag": lag} for lag in [1, 2, 4, 12]],

        # Spectrum / trend
        "fft_aggregated":         [{"aggtype": t} for t in ["centroid", "variance"]],
        "linear_trend":           [{"attr": a} for a in ["slope", "intercept", "rvalue"]],

        # Aggregates
        "sum_values":             None,
        "mean":                   None,
        "median":                 None,
        "minimum":                None,
        "maximum":                None,
        "root_mean_square":       None,
        "absolute_maximum":       None,
        "standard_deviation":     None,
        "variance":               None,
        "skewness":               None,
        "kurtosis":               None,
        "length":                 None,
        "mean_abs_change":        None,
        "absolute_sum_of_changes":None,

        # Distributions
        "quantile":               [{"q": q} for q in [0.1, 0.5, 0.9]],
        # Optional, keep if your window is not too short:
        "binned_entropy":         [{"max_bins": 10}],
    })
    return p


# -------- Rolling window builder --------
def build_tsfresh_windows(df, id_cols, time_col, value_col, window_size, stride=1):
    """
    Returns a rolled long DataFrame with one window per (entity, end_time).
    The 'time' column in the result is the window end timestamp.
    """
    df = df.copy()
    df["__id__"] = df[id_cols].astype(str).agg("|".join, axis=1)
    df = df.rename(columns={time_col: "time", value_col: "value"})

    rolled = roll_time_series(
        df[["__id__", "time", "value"]],
        column_id="__id__", column_sort="time",
        rolling_direction=1,
        max_timeshift=window_size - 1,
        min_timeshift=window_size - 1,
    ).drop(columns=["id"], errors="ignore")  # Drop helper if present

    # Optional downsampling of window ends
    rolled["__row__"] = rolled.groupby(["__id__", "time"]).cumcount()
    rolled = rolled[rolled["__row__"] % stride == 0].drop(columns="__row__")

    rolled["id_window"]  = rolled["__id__"] + "||" + rolled["time"].astype("int64").astype(str)
    rolled["window_end"] = rolled["time"]
    return rolled


# -------- Extraction helpers --------
def _extract(rolled, use_impute: bool, n_jobs: int):
    ts_in = rolled.rename(columns={"id_window": "id"})[["id", "time", "value"]]
    ts_in["id"] = ts_in["id"].astype(str)

    feats = extract_features(
        ts_in,
        column_id="id",
        column_sort="time",
        default_fc_parameters=_fc_params(),
        n_jobs=n_jobs,
        disable_progressbar=True,
        impute_function=(tsfresh_impute if use_impute else None),
    )
    feats.index.name = "id"
    feats = feats.reset_index()
    feats["id"] = feats["id"].astype(str)
    return feats


def _join_back(rolled, feats, key_names):
    # Recover keys and end timestamps for each window
    id_split = rolled[["id_window", "__id__", "window_end"]].drop_duplicates()
    id_split["id_window"] = id_split["id_window"].astype(str)
    id_split[key_names] = id_split["__id__"].str.split("|", expand=True)

    out = (feats.merge(id_split, left_on="id", right_on="id_window", how="left")
                .drop(columns=["id", "id_window", "__id__"]))
    return out


def _apply_leak_safe_shift(out, group_cols, feature_prefix="value__"):
    """
    Shift all tsfresh features by 1 within each series so that features at time t
    only use data up to t-1.
    """
    feat_cols = [c for c in out.columns if c.startswith(feature_prefix)]
    if feat_cols:
        out[feat_cols] = out.sort_values(group_cols + ["window_end"]) \
                           .groupby(group_cols, group_keys=False)[feat_cols].shift(1)
    return out


# -------- Public functions --------
def tsfresh_for_weekly(weekly_df,
                       use_impute: bool = False,
                       n_jobs: int = 1,
                       align: str = "next"):   # "next" = leak-safe shift; "current" = no shift
    """
    weekly_df columns expected:
      ['store_brand','liquor_type','week_start','sale_bottles_w', ...]
    """
    id_cols   = ["store_brand", "liquor_type"]
    time_col  = "week_start"
    value_col = "sale_bottles_w"
    win       = 26

    rolled = build_tsfresh_windows(weekly_df, id_cols, time_col, value_col, window_size=win)
    feats  = _extract(rolled, use_impute=use_impute, n_jobs=n_jobs)
    out    = _join_back(rolled, feats, key_names=id_cols)

    # Align & finalize timestamps
    out["week_start"] = pd.to_datetime(out["window_end"], utc=True)

    if align == "next":
        out = _apply_leak_safe_shift(out, group_cols=id_cols)

    out["year"] = out["week_start"].dt.year.astype(int)
    out = out.drop(columns=["window_end"])
    return out


def tsfresh_for_monthly(monthly_df,
                        use_impute: bool = False,
                        n_jobs: int = 1,
                        align: str = "next"):
    """
    monthly_df columns expected:
      ['store_brand','liquor_type','month_start','sale_bottles_m', ...]
    """
    id_cols   = ["store_brand", "liquor_type"]
    time_col  = "month_start"
    value_col = "sale_bottles_m"
    win       = 12

    rolled = build_tsfresh_windows(monthly_df, id_cols, time_col, value_col, window_size=win)
    feats  = _extract(rolled, use_impute=use_impute, n_jobs=n_jobs)
    out    = _join_back(rolled, feats, key_names=id_cols)

    out["month_start"] = pd.to_datetime(out["window_end"], utc=True)

    if align == "next":
        out = _apply_leak_safe_shift(out, group_cols=id_cols)

    out["year"] = out["month_start"].dt.year.astype(int)
    out = out.drop(columns=["window_end"])
    return out
