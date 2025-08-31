import io
from datetime import date
import pandas as pd
import requests
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# ───────────────────────── helpers ──────────────────────────
def merge_lists(series):
    """Flatten lists, remove None, deduplicate & sort."""
    return sorted({item for sub in series for item in (sub or [])})

def _ensure_list(x):
    if isinstance(x, list):
        return x
    if pd.isna(x):
        return []
    return [x]

@data_loader
def load_data_from_api(latest_year: int | None = None, *args, **kwargs):
    """
    Here we are getting the data from the Nager API for holidays:
    https://date.nager.at/
    """
    # Handles the case in which the upstream block sends a None, which arrives as an empty list
    if isinstance(latest_year, list):
        latest_year = latest_year[0] if latest_year else None
    
    current_year = date.today().year
    start_year   = 1990 if latest_year is None else latest_year
    years_to_pull = range(start_year, current_year + 5) 
    print(years_to_pull)

    frames = []
    for yr in years_to_pull:
        url  = f"https://date.nager.at/api/v3/PublicHolidays/{yr}/US"
        resp = requests.get(url, timeout=10)

        if resp.status_code == 404:            # API has no data for that year yet
            print(f"No data for {yr}, skipping.")
            continue

        resp.raise_for_status()

        df = pd.read_json(io.StringIO(resp.text))
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

        for col in ("counties", "types"):
            if col in df.columns:
                df[col] = df[col].apply(_ensure_list)

        frames.append(df)

    if not frames:
        return pd.DataFrame()                  # nothing downloaded
    
    # ── concat & MERGE duplicates (date+name) ───────────────────
    df_all = (
        pd.concat(frames, ignore_index=True)
          .groupby(["date", "name"], as_index=False)
          .agg({
              "localName":   "first",
              "countryCode": "first",
              "fixed":       "first",
              "global":      "first",
              "launchYear":  "first",
              "counties":    merge_lists,
              "types":       merge_lists,
          })
          .sort_values("date")
          .reset_index(drop=True)
    )

    # ── enforce scalar dtypes (lists stay object) ───────────────
    df_all = df_all.astype({
        "date":        "datetime64[ns]",
        "localName":   "string",
        "name":        "string",
        "countryCode": "string",
        "fixed":       "boolean",
        "global":      "boolean",
        "launchYear":  "Int64",
        "counties":    "object",
        "types":       "object",
    })
    
    return df_all


@test
def test_output(output=None, *args):
    assert output is not None, "Loader returned None"

@test
def test_year(output=None, *args):
    if output.empty:
        print("No rows pulled (API may not have data yet).")
        return
    assert output["date"].dt.year.min() >= 1990, "Earliest year < 1990?"


