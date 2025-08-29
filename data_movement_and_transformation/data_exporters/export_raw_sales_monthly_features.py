from utils.exporters import save_partitioned_by_year, save_partitioned_pyarrow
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
    df = df[['store_brand', 'liquor_type', 'month_start', 
            'sale_bottles_m', 'sale_dollars_m', 'sale_liters_m', 
            'retail_price_m_mean', 'gov_profit_margin_m_mean', 'year']]

    # Write one parquet per year partition
    save_partitioned_pyarrow(df,   "../data/features", "raw_sales_monthly")
