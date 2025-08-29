from utils.exporters import save_partitioned_by_year, save_partitioned_pyarrow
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

    # Write one parquet per year partition
    save_partitioned_pyarrow(df,   "../data/features", "total_sales_by_liquor_monthly")
