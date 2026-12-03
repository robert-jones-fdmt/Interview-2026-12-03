"""ETL tests. Docstring here to keep pylint quiet."""

# pylint: disable=C,R,W

import os
import shutil

from src.__main__ import block_average, find_input_files, main, read_one_file, write_output
from src.tests.conftest import JANUARY_LINES, make_input_dir, write_month_file

def test_block_average_handles_partial_final_block():
    # TODO: Note to self, check with DS if
    # 7 days of data gives 2 complete blocks before I go bac to PBJ
    prices = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    assert block_average(prices, 3) == [2.0, 5.0]

def test_block_average_one_block():
    assert block_average([1.0, 2.0, 3.0], 3) == [2.0]

def test_block_average_rounds_to_four_places():
    assert block_average([1.0, 1.0, 2.0], 3) == [1.3333]


def test_block_average_empty_input():
    assert block_average([], 3) == []


def test_find_input_files_finds_january():
    d = "./_test_find_jan"
    make_input_dir(d)
    names = find_input_files(d)
    assert "20240101.csv" in names
    shutil.rmtree(d)


def test_find_input_files_finds_february():
    d = "./_test_find_feb"
    make_input_dir(d)
    names = find_input_files(d)
    assert "20240201.csv" in names
    shutil.rmtree(d)


def test_find_input_files_ignores_copies():
    d = "./_test_find_copy"
    make_input_dir(d)
    write_month_file(d + "/20240101 copy.csv", JANUARY_LINES)
    names = find_input_files(d)
    assert len(names) == 2
    shutil.rmtree(d)


def test_read_one_file_parses_rows():
    path = "./_test_month.csv"
    write_month_file(path, JANUARY_LINES)
    rows = read_one_file(path)
    assert len(rows) == 5
    assert rows[0]["date"] == "2024-01-01"
    assert rows[0]["price"] == 100.0
    os.remove(path)


def test_write_output_writes_header_and_rows():
    path = "./_test_out.csv"
    write_output(path, [{"date": "2024-01-01", "avg": 101.0}])
    f = open(path, "r")
    lines = f.read().split("\n")
    f.close()
    assert lines[0] == "start_date,avg_price"
    assert lines[1] == "2024-01-01,101.0"
    os.remove(path)


def test_end_to_end_row_count():
    # 10 days of prices, chunked at 4, averaged in blocks of 3
    in_dir = "./_test_etl_in"
    out_dir = "./_test_etl_out"
    make_input_dir(in_dir)

    os.environ["ETL_INPUT_DIR"] = in_dir
    os.environ["ETL_OUTPUT_DIR"] = out_dir
    os.environ["ETL_CHUNK_ROWS"] = "4"
    os.environ["ETL_BLOCK_SIZE"] = "3"
    try:
        main()
        f = open(out_dir + "/block_averages.csv", "r")
        lines = f.read().strip().split("\n")
        f.close()
        assert len(lines) == 3  # header + 2 blocks
        assert lines[1] == "2024-01-01,101.0"
    finally:
        del os.environ["ETL_INPUT_DIR"]
        del os.environ["ETL_OUTPUT_DIR"]
        del os.environ["ETL_CHUNK_ROWS"]
        del os.environ["ETL_BLOCK_SIZE"]
        shutil.rmtree(in_dir)
        shutil.rmtree(out_dir)
