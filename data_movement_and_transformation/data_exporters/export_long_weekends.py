import os
from mage_ai.io.file import FileIO
from pandas import DataFrame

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

    fileio = FileIO(verbose=True)

    # Iterate over partitions and export each separately
    for partition, group_df in df.groupby('year'):
        partition_dir = os.path.join(base_path, f'year={partition}')
        os.makedirs(partition_dir, exist_ok=True)
        partition_filepath = os.path.join(partition_dir, f'data.parquet')
        fileio.export(group_df.drop(columns=['year']), partition_filepath, format='parquet')
