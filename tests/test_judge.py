import subprocess
import sys
from pathlib import Path

import pytest

from judge.judge import find_tests, judge

ROOT = Path(__file__).resolve().parent.parent   # the CP-Arena folder
SUM = ROOT / "problems" / "sum"


# One test function, run once per (solution, expected) pair.
@pytest.mark.parametrize(
    "solution, expected",
    [
        ("sol_ac.cpp", "AC"),
        ("sol_wa.cpp", "WA on test 1"),
        ("sol_tle.cpp", "TLE on test 1"),
        ("sol_re.cpp", "RE (SIGSEGV) on test 1"),
        ("sol_ce.cpp", "CE"),
        ("sol_overflow.cpp", "WA on test 5"),
        ("sol_mle.cpp", "MLE on test 1"),
    ],
)
def test_verdicts(solution, expected):
    verdict = judge(SUM / solution, SUM)
    assert verdict.startswith(expected)


# tmp_path = a fresh empty folder pytest creates for this test (and cleans up)
def test_tests_are_sorted_by_number(tmp_path):
    for n in [10, 2, 1]:
        (tmp_path / f"{n}.in").write_text("x")
        (tmp_path / f"{n}.ans").write_text("x")
    tests = find_tests(tmp_path)
    assert [inp.name for inp, ans in tests] == ["1.in", "2.in", "10.in"]


def test_input_without_answer_is_skipped(tmp_path):
    (tmp_path / "1.in").write_text("x")
    (tmp_path / "1.ans").write_text("x")
    (tmp_path / "2.in").write_text("x")          # no 2.ans on purpose
    tests = find_tests(tmp_path)
    assert len(tests) == 1


def test_wrong_usage_exits_with_code_2():
    result = subprocess.run(
        [sys.executable, str(ROOT / "judge" / "judge.py")],   # no arguments
        capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "Usage" in result.stderr
