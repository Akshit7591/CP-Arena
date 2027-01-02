import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from judge.judge import JudgeError, find_tests, judge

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
        [sys.executable, "-m", "judge.judge"],      # no arguments
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode == 2
    assert "Usage" in result.stderr




def test_checker_explains_wrong_answer(capsys):
    verdict = judge(SUM / "sol_wa.cpp", SUM)
    err = capsys.readouterr().err
    assert verdict.startswith("WA on test 1")
    assert "expected 6, found 7" in err


BROKEN_CHECKERS = {
    "does_not_compile": "this is not C++\n",
    "always_fails": (
        '#include "testlib.h"\n'
        "int main(int argc, char* argv[]) {\n"
        "    registerTestlibCmd(argc, argv);\n"
        '    quitf(_fail, "broken on purpose");\n'
        "}\n"
    ),
}


@pytest.mark.parametrize("kind", BROKEN_CHECKERS)
def test_broken_checker_is_a_judge_error(tmp_path, kind):
    shutil.copy(ROOT / "problems" / "testlib.h", tmp_path / "testlib.h")
    problem = tmp_path / "p"
    (problem / "tests").mkdir(parents=True)
    (problem / "problem.json").write_text(json.dumps(
        {"name": "broken", "time_limit_ms": 2000, "memory_limit_mb": 256, "checker": "chk.cpp"}
    ))
    (problem / "chk.cpp").write_text(BROKEN_CHECKERS[kind])
    (problem / "tests" / "1.in").write_text("1\n5\n")
    (problem / "tests" / "1.ans").write_text("5\n")
    with pytest.raises(JudgeError):
        judge(SUM / "sol_ac.cpp", problem)