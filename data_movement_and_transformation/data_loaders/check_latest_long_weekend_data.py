from datetime import date
from utils.helpers import latest_year
from mage_ai.io.file import FileIO
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def load_data_from_file(*args, **kwargs):
    """
    Template for loading data from filesystem.
    Load data from 1 file or multiple file directories.

    For multiple directories, use the following:
        FileIO().load(file_directories=['dir_1', 'dir_2'])

    Docs: https://docs.mage.ai/design/data-loading#fileio
    """
    filepath = '../data/features/long_weekends'

    return latest_year(filepath)


@test
def test_output(output=None, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    if output is None:
        # Nothing to check: the folder simply wasn’t there
        return
    
    assert isinstance(output, int), "Year should be an int or None"

@test
def validate_year(output=None, *args) -> None:
    if output is None:
        # Nothing to check: the folder simply wasn’t there
        return
    
    current_year = date.today().year
    assert 1900 <= output <= current_year, f"Returned year {output} looks invalid"
