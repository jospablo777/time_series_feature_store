from utils.calendar_features import calendar_monthly, extras_monthly, add_cyclical

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(monthly_data, holidays, long_weekends, *args, **kwargs):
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
    # Calendar features
    cal_m   = calendar_monthly(holidays, long_weekends)
    #extra_m = extras_monthly(monthly_data, cal_m) # TODO: remove line
    cyclical_m = add_cyclical(cal_m)
    cyclical_m["year"] = cyclical_m.month_start.dt.year

    return cyclical_m


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
