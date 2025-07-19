from mage_ai.io.file import FileIO
from pandas import DataFrame
import os

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_file(df: DataFrame, **kwargs) -> None:
    """
    Export data partitioned by year-month to parquet files for efficient querying.

    Docs: https://docs.mage.ai/design/data-loading#fileio
    """

    # Date column of our df
    partition_column = 'month'

    # Create a year-month partition column
    df['year_month'] = df[partition_column].dt.to_period('M').astype(str)

    base_path = '../data/features/month_basics_partitioned'

    fileio = FileIO(verbose=True)

    # Iterate over partitions and export each separately
    for partition, group_df in df.groupby('year_month'):
        partition_dir = os.path.join(base_path, f'year_month={partition}')
        os.makedirs(partition_dir, exist_ok=True)
        partition_filepath = os.path.join(partition_dir, f'data.parquet')
        fileio.export(group_df.drop(columns=['year_month']), partition_filepath, format='parquet')
