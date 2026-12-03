"""Shared test helpers. Docstring here to keep pylint quiet."""

# pylint: disable=C,R,W

import os

import pytest

HEADER = "date,price"

JANUARY_LINES = [
    "2024-01-01,100.00",
    "2024-01-02,101.00",
    "2024-01-03,102.00",
    "2024-01-04,103.00",
    "2024-01-05,104.00",
]

FEBRUARY_LINES = [
    "2024-02-01,105.00",
    "2024-02-02,106.00",
    "2024-02-03,107.00",
    "2024-02-04,108.00",
    "2024-02-05,109.00",
]


def write_month_file(path, lines):
    f = open(path, "w")
    f.write(HEADER + "\n")
    for line in lines:
        f.write(line + "\n")
    f.close()


def make_input_dir(path):
    os.makedirs(path, exist_ok=True)
    write_month_file(path + "/20240101.csv", JANUARY_LINES)
    write_month_file(path + "/20240201.csv", FEBRUARY_LINES)
    return path


@pytest.fixture
def sample_prices():
    return [100.0, 101.0, 102.0, 103.0, 104.0]


@pytest.fixture
def input_dir(tmp_path):
    return make_input_dir(str(tmp_path / "input"))
