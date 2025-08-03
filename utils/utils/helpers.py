from pathlib import Path
import duckdb
import re

def read_text_file_as_docstring(path: str) -> str:
    """
    Reads the contents of a text file and returns it as a plain string.
    We will use it to read SQL queries from files.

    Args:
        path (str): The file path to read.
    Returns:
        str: File contents as plain text.
    """
    file_path = Path(path).expanduser().resolve()

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    return file_path.read_text(encoding='utf-8')

def run_duckdb_query(query: str, db_path: str = "data/iowa_liquor.duckdb"):
    """
    Execute a SQL query string on a DuckDB database and return the result as a DataFrame.
    
    Args:
        query (str): SQL query string to execute.
        db_path (str): Path to the DuckDB database file.
    Returns:
        pandas.DataFrame: The result of the query.
    """
    conn = duckdb.connect(db_path)
    try:
        result_df = conn.sql(query).df()
    finally:
        conn.close()
    return result_df



def latest_year(root: Path | str = "../data/features/holidays") -> int | None:
    """
    Scan ../data/features/holidays/ for sub-folders like 'year=1990'
    and return the newest year found.  Returns None if nothing matches.
    """
    root = Path(root).expanduser().resolve()

    # folder missing or not a directory. Return None
    if not root.is_dir():
        return None

    year_pattern = re.compile(r"year=(\d{4})$")

    years = []
    for p in root.iterdir():
        if p.is_dir():
            m = year_pattern.search(p.name)
            if m:
                years.append(int(m.group(1)))

    return max(years) if years else None