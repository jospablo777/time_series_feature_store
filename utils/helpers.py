from pathlib import Path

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