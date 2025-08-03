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
    Here we are getting the data from the Nager API for long weekends:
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

    # Call the API
    url = f'https://date.nager.at/api/v3/LongWeekend/{year}/US'
    response = requests.get(url) # If an error occurs in the call, this will let us know

    # Call to df
    df = pd.read_json(io.StringIO(response.text))
    
    # per-column dtypes (lists stay ‘object’)
    schema_map = {
        "startDate":     "datetime64[ns]",
        "endDate":       "datetime64[ns]",
        "dayCount":      "Int64",      # nullable integer
        "needBridgeDay": "boolean",    # pandas’ nullable BooleanDtype
        "bridgeDays":    "object",
    }
    
    df = df.astype(schema_map)

    # Sort by the first day of each weekend
    df = df.sort_values("startDate").reset_index(drop=True)
    
    return df


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
