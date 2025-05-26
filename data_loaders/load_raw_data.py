from utils.helpers import read_text_file_as_docstring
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
    sample_query = read_text_file_as_docstring('sql/test.sql')
    print(sample_query)
    conn = duckdb.connect("data/iowa_liquor.duckdb")
    # Create a table
    sample_data = conn.sql(sample_query).df()
    # Explicitly close the connection
    conn.close()

    return sample_data


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
