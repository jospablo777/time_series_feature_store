import pandas as pd
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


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
    data_dummies = data.join(
        pd.get_dummies(data, columns=["store_brand"], prefix="store_brand")
    )

    data_dummies['arbitrary_date'] = pd.to_datetime("1999-01-01")
    data_dummies['arbitrary_date'] = data_dummies['arbitrary_date'].dt.normalize()
    data_dummies['year'] = data_dummies['arbitrary_date'].dt.year

    # Clean column names: keep letters, numbers, and underscores
    data_dummies.columns = (
        data_dummies.columns
        .str.strip()                                    # remove leading/trailing spaces
        .str.replace(r"\s+", "_", regex=True)           # spaces to underscores
        .str.replace(r"[^0-9a-zA-Z_]", "", regex=True)  # drop special chars, keep letters, numbers, and _
        .str.lower()                                    # convert to lowercase
    )
    print(data_dummies.columns)

    return data_dummies


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
