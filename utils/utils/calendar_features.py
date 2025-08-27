import numpy as np
import pandas as pd

# Months
_MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]


# -------------------------
# Helpers for calendar data
# -------------------------

def _ensure_dt(s, unit="D"):
    return pd.to_datetime(s, errors="coerce")

def _expand_long_weekends(lw: pd.DataFrame) -> pd.DataFrame:
    """
    Input columns: startDate, endDate, dayCount
    Return daily rows with columns: date, dayCount, lw_id
    (lw_id uniquely identifies each long-weekend span)
    """
    if lw.empty:
        return pd.DataFrame(columns=["date", "dayCount", "lw_id"])
    lw = lw.reset_index(drop=True).copy()
    lw["startDate"] = _ensure_dt(lw["startDate"])
    lw["endDate"]   = _ensure_dt(lw["endDate"])
    rows = []
    for i, r in lw.iterrows():
        dr = pd.date_range(r.startDate.normalize(), r.endDate.normalize(), freq="D")
        rows.append(pd.DataFrame({"date": dr, "dayCount": r.dayCount, "lw_id": i}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["date","dayCount","lw_id"])

def calendar_weekly(holidays_df: pd.DataFrame, long_weekends_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build weekly calendar signals:
      - n_holidays_per_week (distinct holiday dates, ignoring county duplicates)
      - length_of_long_weekend_week (max dayCount of any LW overlapping the week)
    Output: [week_start, n_holidays_per_week, length_of_long_weekend_week, year]
    """
    # Holidays (dedupe by date to ignore county variants)
    hd = holidays_df.copy()
    hd["date"] = _ensure_dt(hd["date"])
    hd = hd.dropna(subset=["date"]).drop_duplicates(subset=["date"])

    hol_w = (hd.assign(week_start=lambda d: d["date"] - pd.to_timedelta(d["date"].dt.weekday, "D"))
               .groupby("week_start", as_index=False)
               .agg(n_holidays_per_week=("date", "size")))

    # Long weekends expanded to daily rows, then to weeks
    lw_days = _expand_long_weekends(long_weekends_df)
    if lw_days.empty:
        lw_w = pd.DataFrame(columns=["week_start","length_of_long_weekend_week"])
    else: 
        lw_days["week_start"] = lw_days["date"] - pd.to_timedelta(lw_days["date"].dt.weekday, "D") 
        lw_w = (lw_days.groupby("week_start", as_index=False) .agg(length_of_long_weekend_week=("dayCount", "max")))
    
    # Full weekly frame across the covered date range
    if not hd.empty or not lw_days.empty:
        start = min([x for x in [hd["date"].min(), lw_days["date"].min()] if pd.notna(x)]).normalize()
        end   = max([x for x in [hd["date"].max(), lw_days["date"].max()] if pd.notna(x)]).normalize()
        weeks = pd.DataFrame({"week_start": pd.date_range(start, end, freq="W-MON")})
    else:
        weeks = pd.DataFrame(columns=["week_start"])

    out = (weeks.merge(hol_w, on="week_start", how="left")
                 .merge(lw_w,  on="week_start", how="left")
                 .fillna({"n_holidays_per_week": 0, "length_of_long_weekend_week": 0}))
    
    # Month (string) + one-hot from week_start
    out["month"] = out["week_start"].dt.month_name()
    _dum_w = pd.get_dummies(out["month"]).rename(columns=lambda s: f"is_{s.lower()}")
    for _m in _MONTHS:
        _col = f"is_{_m.lower()}"
        if _col not in _dum_w:
            _dum_w[_col] = 0
    out = pd.concat([out, _dum_w[[f"is_{m.lower()}" for m in _MONTHS]]], axis=1)
    
    return out

def calendar_monthly(holidays_df: pd.DataFrame, long_weekends_df: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly calendar signals:
      - n_holidays_per_month
      - n_weekends_per_month
      - length_of_long_weekend_month (max dayCount overlapping the month)
      - n_long_weekend_month (count of distinct long-weekend spans overlapping the month)
    Output: [month_start, n_holidays_per_month, n_weekends_per_month,
             length_of_long_weekend_month, n_long_weekend_month, year]
    """
    hd = holidays_df.copy()
    hd["date"] = _ensure_dt(hd["date"])
    hd = hd.dropna(subset=["date"]).drop_duplicates(subset=["date"])

    hol_m = (hd.assign(month_start=lambda d: d["date"].values.astype("datetime64[M]"))
               .groupby("month_start", as_index=False)
               .agg(n_holidays_per_month=("date", "size")))

    # Calendar span for weekend counting
    if not hd.empty or not long_weekends_df.empty:
        min_day = min([x for x in [hd["date"].min(), _ensure_dt(long_weekends_df["startDate"]).min()] if pd.notna(x)]).normalize()
        max_day = max([x for x in [hd["date"].max(), _ensure_dt(long_weekends_df["endDate"]).max()] if pd.notna(x)]).normalize()
        cal_days = pd.DataFrame({"date": pd.date_range(min_day, max_day, freq="D")})
        cal_days["is_weekend"] = cal_days["date"].dt.weekday >= 5
        weekends_m = (cal_days.assign(month_start=lambda d: d["date"].values.astype("datetime64[M]"))
                               .groupby("month_start", as_index=False)
                               .agg(n_weekends_per_month=("is_weekend","sum")))
    else:
        weekends_m = pd.DataFrame(columns=["month_start","n_weekends_per_month"])

    # Long weekends: expand to days, then aggregate by month
    lw_days = _expand_long_weekends(long_weekends_df)
    if lw_days.empty:
        lw_m = pd.DataFrame(columns=["month_start","length_of_long_weekend_month","n_long_weekend_month"])
    else:
        lw_m = (lw_days.assign(month_start=lambda d: d["date"].values.astype("datetime64[M]"))
                      .groupby("month_start", as_index=False)
                      .agg(length_of_long_weekend_month=("dayCount","max"),
                           n_long_weekend_month=("lw_id","nunique")))

    # Full month frame
    if not hd.empty or not lw_days.empty:
        month_start = cal_days["date"].dt.to_period("M").dt.start_time.unique()
        months = pd.DataFrame({"month_start": np.sort(month_start)})
    else:
        months = pd.DataFrame(columns=["month_start"])

    out = (months.merge(hol_m, on="month_start", how="left")
                  .merge(weekends_m, on="month_start", how="left")
                  .merge(lw_m, on="month_start", how="left")
                  .fillna({"n_holidays_per_month":0,
                           "n_weekends_per_month":0,
                           "length_of_long_weekend_month":0,
                           "n_long_weekend_month":0}))
    
    # Month (string) + one-hot from month_start
    out["month"] = out["month_start"].dt.month_name()
    _dum_m = pd.get_dummies(out["month"]).rename(columns=lambda s: f"is_{s.lower()}")
    for _m in _MONTHS:
        _col = f"is_{_m.lower()}"
        if _col not in _dum_m:
            _dum_m[_col] = 0
    out = pd.concat([out, _dum_m[[f"is_{m.lower()}" for m in _MONTHS]]], axis=1)

    out["year"] = out["month_start"].dt.year.astype(int)
    return out


# ---------------------------------
# Extras built on sales tables
# ---------------------------------

def extras_weekly(weekly_agg: pd.DataFrame, cal_w: pd.DataFrame) -> pd.DataFrame:
    """
    weekly_agg columns:
      ['store_brand','liquor_type','week_start','year',
       'sale_bottles_w','sale_dollars_w','sale_liters_w',
       'retail_price_w_mean','gov_profit_margin_w_mean']
    """
    g = ["store_brand", "liquor_type"]
    df = weekly_agg.sort_values(g + ["week_start"]).copy()

    for col in ["sale_bottles_w", "sale_dollars_w", "sale_liters_w"]:
        df[f"{col}_lag_1"]       = df.groupby(g)[col].shift(1)
        df[f"{col}_lag_4"]       = df.groupby(g)[col].shift(4)
        df[f"{col}_roll4_mean"]  = df.groupby(g)[col].rolling(4,  min_periods=2).mean().reset_index(level=g, drop=True)
        df[f"{col}_roll12_mean"] = df.groupby(g)[col].rolling(12, min_periods=4).mean().reset_index(level=g, drop=True)
        df[f"{col}_roll12_std"]  = df.groupby(g)[col].rolling(12, min_periods=4).std().reset_index(level=g, drop=True)

    df["price_change_1w"]  = df.groupby(g)["retail_price_w_mean"].diff()
    df["price_drop_flag_w"] = (df["price_change_1w"] < 0).astype("boolean")

    # Also add month since granularity allows it
    df["month_start"] = df["week_start"].dt.to_period("M").dt.to_timestamp()

    # Attach weekly calendar (drop month_start if it exists there)
    cal_w_merged = cal_w.drop(columns=["month_start"], errors="ignore")
    df = (
        df.merge(cal_w_merged, on="week_start", how="left")
          .fillna({"n_holidays_per_week": 0, "length_of_long_weekend_week": 0})
    )
        
    return df

def extras_monthly(monthly_agg: pd.DataFrame, cal_m: pd.DataFrame) -> pd.DataFrame:
    """
    monthly_agg columns:
      ['store_brand','liquor_type','month_start','year',
       'sale_bottles_m','sale_dollars_m','sale_liters_m',
       'retail_price_m_mean','gov_profit_margin_m_mean']
    """
    g = ["store_brand", "liquor_type"]
    df = monthly_agg.sort_values(g + ["month_start"]).copy()

    for col in ["sale_bottles_m", "sale_dollars_m", "sale_liters_m"]:
        df[f"{col}_lag_1"]       = df.groupby(g)[col].shift(1)
        df[f"{col}_lag_12"]      = df.groupby(g)[col].shift(12)
        df[f"{col}_roll3_mean"]  = df.groupby(g)[col].rolling(3,  min_periods=2).mean().reset_index(level=g, drop=True)
        df[f"{col}_roll12_mean"] = df.groupby(g)[col].rolling(12, min_periods=4).mean().reset_index(level=g, drop=True)
        df[f"{col}_roll12_std"]  = df.groupby(g)[col].rolling(12, min_periods=4).std().reset_index(level=g, drop=True)

    df["price_change_1m"]   = df.groupby(g)["retail_price_m_mean"].diff()
    df["price_drop_flag_m"] = (df["price_change_1m"] < 0).astype("boolean")

    df = df.merge(cal_m.drop(columns="year", errors="ignore"), on="month_start", how="left").fillna({
        "n_holidays_per_month": 0,
        "n_weekends_per_month": 0,
        "length_of_long_weekend_month": 0,
        "n_long_weekend_month": 0,
    })

    return df


# ---------------------------------
# Temporal identifiers
# ---------------------------------

def add_month_key(df, ts_col="month_start"):
    out = df.copy()
    out[ts_col] = pd.to_datetime(out[ts_col])
    out["month_key"] = out[ts_col].dt.to_period("M").astype(str)  # 'YYYY-MM'
    return out

def add_week_key(df, ts_col="week_start"):
    out = df.copy()
    out[ts_col] = pd.to_datetime(out[ts_col])
    iso = out[ts_col].dt.isocalendar()  # columns: year, week, day
    out["week_key"] = iso["year"].astype(str) + "-W" + iso["week"].astype(str).str.zfill(2)  # 'YYYY-Www'
    return out

# Cyclical numeric versions if you’ll feed to models
def add_cyclical(df, week_col="week_start", month_col="month_start"):
    out = df.copy()
    if month_col in out:
        m = pd.to_datetime(out[month_col]).dt.month
        ang = 2*np.pi*(m-1)/12  # phase-align Jan at 0
        out["month_sin"] = np.sin(ang)
        out["month_cos"] = np.cos(ang)
    if week_col in out:
        w = pd.to_datetime(out[week_col]).dt.isocalendar().week.astype(int)
        w = ((w - 1) % 52) + 1   # fold week 53 into the 52-cycle
        ang = 2*np.pi*(w-1)/52
        out["week_sin"] = np.sin(ang)
        out["week_cos"] = np.cos(ang)
    return out
