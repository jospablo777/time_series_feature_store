import io
from datetime import date
import pandas as pd
import requests
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Helper 
def _ensure_list(x):
    """Return a list every time (never NaN or a lone string)."""
    if isinstance(x, list):
        return x
    if pd.isna(x):
        return []
    return [x]

@data_loader
def load_data_from_api(latest_year: int | None = None, *args, **kwargs):
    """
    Here we are getting the data from the Nager API for long weekends:
    https://date.nager.at/
    """
    # Handles the case in which the upstream block sends a None, which arrives as an empty list
    if isinstance(latest_year, list):
        latest_year = latest_year[0] if latest_year else None

    current_year = date.today().year
    start_year   = 1990 if latest_year is None else latest_year
    years_to_pull = range(start_year, current_year + 1)
    
    frames = []
    for yr in years_to_pull:
        url  = f"https://date.nager.at/api/v3/LongWeekend/{yr}/US"
        resp = requests.get(url, timeout=10)

        if resp.status_code == 404:        # API not published yet for that year
            print(f"No data for {yr}, skipping.")
            continue

        resp.raise_for_status()

        df = pd.read_json(io.StringIO(resp.text))

        # Normalise and dtypes
        df["startDate"]  = pd.to_datetime(df["startDate"], errors="coerce")
        df["endDate"]    = pd.to_datetime(df["endDate"],   errors="coerce")
        df["bridgeDays"] = df["bridgeDays"].apply(_ensure_list)

        schema_map = {
            "startDate":     "datetime64[ns]",
            "endDate":       "datetime64[ns]",
            "dayCount":      "Int64",
            "needBridgeDay": "boolean",
            "bridgeDays":    "object",
        }

        df = df.astype(schema_map)
        frames.append(df)

    if not frames:
        return pd.DataFrame()              # nothing downloaded

    # Concat all years and drop exact duplicates
    df_all = (
        pd.concat(frames, ignore_index=True)
          .drop_duplicates(subset=["startDate", "endDate"], keep="first")
          .sort_values("startDate")
          .reset_index(drop=True)
    )

    return df_all


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, "Loader returned None"
    if output.empty:
        print("No rows pulled (API may not have data yet).")
        return
