from utils.calendar_features import calendar_weekly, extras_weekly, add_cyclical

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(weekly_data, holidays, long_weekends, *args, **kwargs):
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
    cal_w   = calendar_weekly(holidays, long_weekends)
    #extra_w = extras_weekly(weekly_data, cal_w) # TODO: This line must be removed
    cyclical_w = add_cyclical(cal_w)
    cyclical_w["year"] = cyclical_w.week_start.dt.year

    return cyclical_w


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'