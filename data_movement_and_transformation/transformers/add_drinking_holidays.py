import pandas as pd
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Holidays we want to add. Holiday: (month, day)
fixed_holidays = {
    "St. Patrick's Day": (3, 17),
    "Cinco de Mayo":     (5, 5),
    "Halloween":         (10, 31),
}



@transformer
def transform(data, *args, **kwargs):
    """
    Template code for a transformer block.

    Add more parameters to this function if this block has multiple parent blocks.
    There should be one parameter for each output variable from each parent block.

    Args:
        data: The output from the upstream parent block
        args: The output from any additional upstream blocks (if applicable)

    Returns:
        Anything (e.g. data frame, dictionary, array, int, str, etc.)
    """
    year = data["date"].dt.year.iloc[0]
    # Base df
    candidate_rows = pd.DataFrame(
        [
            {
                "date":        pd.Timestamp(year, m, d),
                "name":        name,
                "localName":   name,          # same as English here
                "countryCode": "US",
                "fixed":       True,
                "global":      False,
                "launchYear":  pd.NA,
                "counties":    [],
                "types":       ["Observance"],
            }
            for name, (m, d) in fixed_holidays.items()
        ]
    )

    # Extra holidays (with constant date) that are not in the API
    missing = candidate_rows[~candidate_rows["name"].isin(data["name"])]

    # Append if any of the three were missing
    if not missing.empty:
        data = (
            pd.concat([data, missing], ignore_index=True)
            .sort_values("date")
            .reset_index(drop=True)
        )

    data = data.sort_values("date").reset_index(drop=True)
    
    return data


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
