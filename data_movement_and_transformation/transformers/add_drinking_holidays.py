import pandas as pd
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

#  Fixed-date U.S. holidays we add if they are missing
fixed_holidays = {
    "St. Patrick's Day": (3, 17),
    "Cinco de Mayo":     (5, 5),
    "Halloween":         (10, 31),
}



@transformer
def transform(df, *args, **kwargs):
    """
    Ensure “St. Patrick’s Day”, “Cinco de Mayo”, and “Halloween” exist for
    every year present in the incoming holiday DataFrame.
    """

    # Build candidate rows for each year in the dataset
    years = df["date"].dt.year.unique()
    candidate_rows = [
        {
            "date":        pd.Timestamp(yr, m, d),
            "name":        name,
            "localName":   name,
            "countryCode": "US",
            "fixed":       True,
            "global":      False,
            "launchYear":  pd.NA,
            "counties":    [],
            "types":       ["Observance"],
        }
        for yr in years
        for name, (m, d) in fixed_holidays.items()
    ]
    candidates = pd.DataFrame(candidate_rows)

    # Keep only (date, name) pairs not already in the DataFrame
    missing = candidates.merge(
        df[["date", "name"]],
        on=["date", "name"],
        how="left",
        indicator=True,
    ).query('_merge == "left_only"').drop(columns="_merge")

    # Append any missing holidays
    if not missing.empty:
        df = (
            pd.concat([df, missing], ignore_index=True)
              .sort_values("date")
              .reset_index(drop=True)
        )
    else:
        df = df.sort_values("date").reset_index(drop=True)

    return df


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
