import io
from datetime import date
import pandas as pd
import requests
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Helper function
def merge_lists(series):
    """Flatten lists, remove None, deduplicate & sort."""
    return sorted({item for sub in series for item in (sub or [])})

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

    if latest_year is None:
        year = 1990
    
    elif latest_year == current_year:
        print(
            "The latest year is in our records. "
            "The info for this year will be overwritten in case the main DB was updated."
        )
        year = current_year                      # re-ingest the same year

    else:
        year = latest_year + 1                   # move on to the next year

    url = f'https://date.nager.at/api/v3/PublicHolidays/{year}/US'
    response = requests.get(url)
    response.raise_for_status() # If an error occurs in the call, this will let us know

    df = pd.read_json(io.StringIO(response.text))

    # Tidy & enforce schema
    df["startDate"] = pd.to_datetime(df["startDate"], errors="coerce")
    df["endDate"]   = pd.to_datetime(df["endDate"],   errors="coerce")
    df["bridgeDays"] = df["bridgeDays"].apply(_ensure_list)
    df["date"] = pd.to_datetime(df["date"])

    # Deduplicate
    clean = (
        df.groupby(["date", "name"], as_index=False)        # uniqueness rule
        .agg({
            "localName":  "first",
            "countryCode":"first",
            "fixed":      "first",
            "global":     "first",
            "launchYear": "first",
            "counties":   merge_lists,
            "types":      merge_lists,
        })
    )


    # enforce dtypes only for the scalar columns (skip the list fields)
    df = df.astype({
        "date":        "datetime64[ns]",  # you’ll still need pd.to_datetime if it’s a string
        "localName":   "string",
        "name":        "string",
        "countryCode": "string",
        "fixed":       "boolean",         # pandas’ nullable BooleanDtype
        "global":      "boolean",
        "launchYear":  "Int64",           # nullable integer
        "counties":    "object",
        "types":       "object"
    })
    
    return clean


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
