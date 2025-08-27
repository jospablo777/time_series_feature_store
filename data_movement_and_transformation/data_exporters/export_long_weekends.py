import os
from mage_ai.io.file import FileIO
from pandas import DataFrame
from utils.exporters import save_partitioned_pyarrow, save_partitioned_by_year


if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_file(df: DataFrame, **kwargs) -> None:
    """
    Template for exporting data to filesystem.

    Docs: https://docs.mage.ai/design/data-loading#fileio
    """
    # Date column of our df
    partition_column = 'endDate'

    # Create a year-month partition column
    df['year'] = df[partition_column].dt.year.astype(str)

    base_path = '../data/features/long_weekends'
    save_partitioned_pyarrow(df, base_path, "")