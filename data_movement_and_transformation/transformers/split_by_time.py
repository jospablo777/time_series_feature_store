import polars as pl
from datetime import timedelta
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def split(rows, *args, **kwargs):
    """
    Keeps the last year for the exam.

    With other problems you can take random rows for the exam. Here that would be cheating: the
    model would study the second week of May, and the exam would ask about the first one. So the
    model studies the past, and the exam is about the year that came after.

    New variables:
        split (String): train for the questions the model can study, and test for the exam. There is
                        a third group, between: we asked them before the exam, but their answer came
                        during the exam. Nobody could have studied them that day.

    Args:
        rows (pl.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: the same rows, with the new variable added.
    """
    exam_starts = rows["event_timestamp"].max() - timedelta(weeks=kwargs["TEST_WEEKS"])
    asked = pl.col("event_timestamp")
    answered = pl.col("week").str.to_datetime(time_zone="UTC") + timedelta(weeks=1)

    rows = rows.with_columns(
        split=pl.when(asked >= exam_starts).then(pl.lit("test"))
        .when(answered <= exam_starts).then(pl.lit("train"))
        .otherwise(pl.lit("between"))
    )
    count = dict(rows["split"].value_counts().iter_rows())
    report(f"{count['train']:,} questions to study, {count['test']:,} for the exam.", **kwargs)
    return rows


@test
def test_no_answers_of_the_exam(output, *args) -> None:
    """
    All the answers that the model studies were known before the first question of the exam.
    """
    exam_starts = output.filter(pl.col("split") == "test")["event_timestamp"].min()
    last_answer = (
        output.filter(pl.col("split") == "train")["week"].str.to_datetime(time_zone="UTC").max()
        + timedelta(weeks=1)
    )
    assert last_answer <= exam_starts, f"The model studies until {last_answer}, and the exam starts on {exam_starts}"


@test
def test_a_whole_year_of_exam(output, *args) -> None:
    """
    The exam covers the four seasons. A model that is good in July can be bad in December.
    """
    weeks = output.filter(pl.col("split") == "test")["week"].n_unique()
    assert weeks >= 52, f"The exam only has {weeks} weeks"
