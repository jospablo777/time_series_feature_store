# Make `utils` available
import sys
import os
sys.path.append(os.path.abspath('../'))

# Custom utils
from utils.helpers import read_text_file_as_docstring, run_duckdb_query
import duckdb
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def load_data(*args, **kwargs):
    """
    Loads the raw data from our DuckDB.

    Returns:
        Anything (e.g. data frame, dictionary, array, int, str, etc.)
    """
    query = read_text_file_as_docstring('sql/monthly_basic_metrics.sql')
    monthly_data = run_duckdb_query(query=query, db_path='../data/iowa_liquor.duckdb')

    return monthly_data


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
