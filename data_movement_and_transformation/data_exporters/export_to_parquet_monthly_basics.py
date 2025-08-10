import pandas as pd
from mage_ai.io.file import FileIO
from pandas import DataFrame
import os

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_file(df: DataFrame, **kwargs) -> None:
    """
    Export data partitioned by year to parquet files for efficient querying.
    Hive-style folders: base_path/year=YYYY/data.parquet

    Docs: https://docs.mage.ai/design/data-loading#fileio
    """

    # Date column of our df
    partition_column = 'month'

    # Ensure it's datetime
    if not pd.api.types.is_datetime64_any_dtype(df[partition_column]):
        df[partition_column] = pd.to_datetime(df[partition_column], errors='coerce')
    if df[partition_column].isna().any():
        raise ValueError(f"Column '{partition_column}' contains invalid dates.")

    # Create a year partition column
    df['year'] = df[partition_column].dt.year

    base_path = '../data/features/month_basics_partitioned'

    fileio = FileIO(verbose=True)

    # Write one parquet per year partition
    for year_value, group_df in df.groupby('year', sort=True):
        partition_dir = os.path.join(base_path, f'year={int(year_value)}')
        os.makedirs(partition_dir, exist_ok=True)
        partition_filepath = os.path.join(partition_dir, 'data.parquet')

        # Drop helper column so it's provided by the partition (hive_partitioning) later
        fileio.export(group_df.drop(columns=['year']), partition_filepath, format='parquet')
