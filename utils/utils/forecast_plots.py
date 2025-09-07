import math
from typing import Optional, Union, Iterable, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def _naive(x: pd.Series) -> pd.Series:
    # unify to tz-naive UTC ns to avoid dtype comparison issues
    return pd.to_datetime(x, utc=True).dt.tz_localize(None).astype("datetime64[ns]")

def plot_history_forecast_actuals(
    train_df: pd.DataFrame,
    forecast_df: pd.DataFrame,
    actuals_df: pd.DataFrame,
    *,
    id_values: Optional[Union[str, Iterable[str]]] = None,  # one id or list of ids
    id_col: str = "unique_id",
    time_col: str = "ds",
    y_col: str = "y",
    yhat_col: Optional[str] = None,                         # mean forecast column; auto if None
    pi_cols: Optional[Tuple[str, str]] = None,              # e.g. ("lo_80","hi_80") or None
    start_year: Optional[int] = None,                       # trim plot from this year on
    ncols: int = 2,                                         # facets per row when multiple ids
    figsize_per_facet=(6, 3.2),
    sharey: bool = True,
    ylabel: str = "Value",
    title: Optional[str] = None,
    grid_alpha: float = 0.3,
):
    """
    Plots history, forecast (mean), optional interval, and future actuals.
    - Accepts one id or a list of ids; multiple ids => facet plot.
    - start_year trims the left side of the time axis for all layers.
    """

    # Normalize times
    for df in (train_df, forecast_df, actuals_df):
        if time_col not in df.columns:
            raise ValueError(f"Column '{time_col}' not found in one of the inputs.")
        df[time_col] = _naive(df[time_col])

    # Decide which IDs to plot
    if id_values is None:
        id_list = (
            forecast_df[id_col].dropna().astype(str).unique().tolist()
            if id_col in forecast_df.columns else []
        )
    else:
        id_list = [id_values] if isinstance(id_values, str) else list(id_values)

    if not id_list:
        raise ValueError("No IDs to plot. Provide `id_values` or ensure forecast_df has IDs.")

    # Auto-detect forecast mean column if not provided
    if yhat_col is None:
        numeric_cols = forecast_df.select_dtypes(include=[np.number]).columns.tolist()
        # remove obvious non-pred columns
        for c in [y_col, id_col, time_col]:
            if c in numeric_cols:
                numeric_cols.remove(c)
        if pi_cols:
            for c in pi_cols:
                if c in numeric_cols:
                    numeric_cols.remove(c)
        if len(numeric_cols) == 1:
            yhat_col = numeric_cols[0]
        else:
            # common fallbacks
            for cand in ("yhat", "y_hat", "y_pred", "prediction"):
                if cand in forecast_df.columns:
                    yhat_col = cand
                    break
        if yhat_col is None:
            raise ValueError("Couldn't infer the forecast column. Pass `yhat_col='...'`.")    

    # Sort & deduplicate once
    train_df = train_df.sort_values([id_col, time_col]).drop_duplicates([id_col, time_col])
    forecast_df = forecast_df.sort_values([id_col, time_col]).drop_duplicates([id_col, time_col])
    actuals_df = actuals_df.sort_values([id_col, time_col]).drop_duplicates([id_col, time_col])

    # Trim by start_year if requested
    if start_year is not None:
        start_dt = pd.Timestamp(f"{start_year}-01-01")
        train_df   = train_df.loc[train_df[time_col] >= start_dt]
        forecast_df = forecast_df.loc[forecast_df[time_col] >= start_dt]
        actuals_df = actuals_df.loc[actuals_df[time_col] >= start_dt]

    # Layout
    n = len(id_list)
    rows = math.ceil(n / ncols)
    fig, axes = plt.subplots(
        rows, ncols,
        figsize=(figsize_per_facet[0]*ncols, figsize_per_facet[1]*rows),
        sharey=sharey,
        squeeze=False
    )

    # Plot each ID
    for i, uid in enumerate(id_list):
        r, c = divmod(i, ncols)
        ax = axes[r][c]

        tr = train_df.loc[train_df[id_col] == uid]
        fc = forecast_df.loc[forecast_df[id_col] == uid]
        ac = actuals_df.loc[actuals_df[id_col] == uid]

        if fc.empty and tr.empty and ac.empty:
            ax.text(0.5, 0.5, f"No data for {uid}", ha="center", va="center")
            ax.axis("off")
            continue

        # Forecast start (if we have forecast rows for this id)
        fcst_start = fc[time_col].min() if not fc.empty else None

        # History
        if not tr.empty and y_col in tr.columns:
            ax.plot(tr[time_col], tr[y_col], label="History")

        # Forecast mean
        if not fc.empty:
            ax.plot(fc[time_col], fc[yhat_col], label="Forecast")

            # Optional PI
            if pi_cols and all(col in fc.columns for col in pi_cols):
                lo, hi = pi_cols
                ax.fill_between(
                    fc[time_col].values,
                    fc[lo].values,
                    fc[hi].values,
                    alpha=0.2,
                    label="Prediction interval"
                )

        # Future actuals (only on/after forecast start if available)
        if not ac.empty:
            ac_plot = ac if fcst_start is None else ac.loc[ac[time_col] >= fcst_start]
            if not ac_plot.empty and y_col in ac_plot.columns:
                ax.plot(ac_plot[time_col], ac_plot[y_col], label="Actuals", linewidth=2)

        # Vertical line at forecast start
        if fcst_start is not None:
            ax.axvline(fcst_start, linestyle="--", alpha=0.6)

        ax.set_title(str(uid))
        if c == 0:
            ax.set_ylabel(ylabel)
        ax.set_xlabel("Date")
        ax.grid(alpha=grid_alpha)
        # Legend only in the first subplot to reduce clutter
        if i == 0:
            ax.legend()

    # Hide any unused axes
    for j in range(n, rows*ncols):
        r, c = divmod(j, ncols)
        axes[r][c].axis("off")

    fig.suptitle(title or "History, forecast, and actuals", y=1.02)
    fig.tight_layout()
    return fig, axes

# Plot time series
def plot_liquors_by_store(wide, stores=None, ncols=3, sharey=False, legend='outside'):
    """
    wide: DataFrame indexed by time. Columns like 'store_brand|liquor_type'.
    stores: list of store names to plot (default: all found).
    ncols: number of subplot columns.
    sharey: share Y axis across subplots.
    legend: 'inside' per-axes legend or 'outside' single figure legend.
    """
    # keep only columns with the delimiter
    value_cols = [c for c in wide.columns if isinstance(c, str) and '|' in c]
    if not value_cols:
        raise ValueError("No 'store|liquor' columns found in `wide`.")

    # build MultiIndex columns: level 0 = store, level 1 = liquor
    parts = [c.split('|', 1) for c in value_cols]
    dfv = wide[value_cols].copy()
    dfv.columns = pd.MultiIndex.from_tuples(parts, names=['store', 'liquor'])

    # which stores?
    all_stores = dfv.columns.get_level_values('store').unique().tolist()
    stores = all_stores if stores is None else [s for s in stores if s in all_stores]
    if not stores:
        raise ValueError("No matching stores to plot.")

    # consistent colors per liquor across all subplots
    all_liquors = sorted(dfv.columns.get_level_values('liquor').unique())
    base_colors = plt.rcParams['axes.prop_cycle'].by_key()['color']
    color_map = {liq: base_colors[i % len(base_colors)] for i, liq in enumerate(all_liquors)}

    # figure layout
    n = len(stores)
    ncols = max(1, min(ncols, n))
    nrows = math.ceil(n / ncols)
    fig, axs = plt.subplots(nrows, ncols, figsize=(6*ncols, 2.2*nrows),
                            sharex=True, sharey=sharey)
    axs = np.atleast_1d(axs).ravel()

    for i, store in enumerate(stores):
        ax = axs[i]
        sub = dfv.xs(store, axis=1, level='store')   # columns = liquor types
        for liq in sub.columns:
            ax.plot(wide.index, sub[liq], label=liq, linewidth=0.7, color=color_map[liq])
        ax.set_title(store, fontsize=9)
        ax.tick_params(axis='both', labelsize=8)
        if legend == 'inside':
            ax.legend(fontsize=7, ncol=2, loc='upper right', framealpha=0.25)

    # remove unused axes
    for j in range(i+1, len(axs)):
        fig.delaxes(axs[j])

    if legend == 'outside':
        # one shared legend
        handles, labels = axs[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc='upper center',
                   ncol=min(5, len(all_liquors)), fontsize=8, framealpha=0.25)
        fig.subplots_adjust(top=0.90)

    fig.tight_layout()
    return fig, axs