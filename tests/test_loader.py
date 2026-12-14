import io

import pandas as pd
import pytest

from src.loader import DataLoadError, load_data


def test_load_valid_csv():
    df = load_data(io.StringIO("a,b\n1,2\n3,4"), "data.csv")
    assert list(df.columns) == ["a", "b"]
    assert len(df) == 2


def test_load_valid_excel():
    buffer = io.BytesIO()
    pd.DataFrame({"x": [1, 2, 3]}).to_excel(buffer, index=False)
    buffer.seek(0)
    df = load_data(buffer, "data.xlsx")
    assert list(df.columns) == ["x"]
    assert len(df) == 3


def test_unsupported_extension():
    with pytest.raises(DataLoadError, match="Unsupported"):
        load_data(io.StringIO("hello"), "notes.txt")


def test_empty_file():
    with pytest.raises(DataLoadError, match="empty"):
        load_data(io.StringIO(""), "empty.csv")


def test_header_only_file():
    with pytest.raises(DataLoadError, match="no data rows"):
        load_data(io.StringIO("a,b\n"), "header_only.csv")


def test_file_too_large():
    class FakeFile:
        name = "big.csv"
        size = 100 * 1024 * 1024  # 100 MB

    with pytest.raises(DataLoadError, match="too large"):
        load_data(FakeFile())


def test_column_names_are_stripped():
    df = load_data(io.StringIO(" a , b \n1,2"), "data.csv")
    assert list(df.columns) == ["a", "b"]