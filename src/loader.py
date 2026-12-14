"""Load and validate uploaded CSV / Excel files."""
from pathlib import Path

import pandas as pd

ALLOWED_EXTENSIONS = (".csv", ".xlsx")
MAX_FILE_SIZE_MB = 50


class DataLoadError(Exception):
    """Raised when an uploaded file cannot be loaded."""


def load_data(file, filename=None):
    """Read a CSV or Excel file into a DataFrame.

    `file` can be a Streamlit UploadedFile or any file-like object.
    `filename` is optional if the file object has a `.name`.
    """
    name = filename or getattr(file, "name", "")
    ext = Path(name).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise DataLoadError("Unsupported file type. Please upload a .csv or .xlsx file.")

    size = getattr(file, "size", None)
    if size is not None and size > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise DataLoadError(f"File is too large. Maximum size is {MAX_FILE_SIZE_MB} MB.")

    try:
        df = pd.read_csv(file) if ext == ".csv" else pd.read_excel(file)
    except pd.errors.EmptyDataError:
        raise DataLoadError("The file is empty.")
    except UnicodeDecodeError:
        raise DataLoadError("Could not read the file. Try saving it as a UTF-8 CSV.")
    except Exception as e:
        raise DataLoadError(f"Could not read the file: {e}") from e

    if df.empty:
        raise DataLoadError("The file has no data rows.")

    df.columns = [str(c).strip() for c in df.columns]
    return df