"""pytest reads this file before any test. The fixture below builds the sum problem's
tests once per pytest run, so a fresh clone (which has no tests/ folder) just works."""
from pathlib import Path

import pytest

from tools.build_problem import build_problem

SUM = Path(__file__).resolve().parent.parent / "problems" / "sum"


@pytest.fixture(scope="session", autouse=True)
def built_sum_tests():
    build_problem(SUM)
