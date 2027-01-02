import hashlib
import json
import shutil
from pathlib import Path

import pytest

from tools.build_problem import BuildError, build_problem

ROOT = Path(__file__).resolve().parent.parent
SUM = ROOT / "problems" / "sum"


def fingerprint(folder):
    """A hash of every file in a folder, so two builds can be compared."""
    h = hashlib.sha256()
    for f in sorted(folder.iterdir()):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def test_build_is_reproducible():
    before = fingerprint(SUM / "tests")       # conftest already built it once
    build_problem(SUM)
    assert fingerprint(SUM / "tests") == before


def test_invalid_test_stops_the_build_and_keeps_old_tests(tmp_path):
    shutil.copy(ROOT / "problems" / "testlib.h", tmp_path / "testlib.h")
    problem = tmp_path / "p"
    shutil.copytree(SUM, problem, ignore=shutil.ignore_patterns("tests"))
    (problem / "manual" / "bad.in").write_text("0\n\n")          # n = 0 breaks the constraints
    plan = json.loads((problem / "problem.json").read_text())
    plan["tests"] = ["gen 5 10 random 1", "manual bad.in"]
    (problem / "problem.json").write_text(json.dumps(plan))
    (problem / "tests").mkdir()
    (problem / "tests" / "1.in").write_text("old test\n")

    with pytest.raises(BuildError, match="test 2"):
        build_problem(problem)

    assert (problem / "tests" / "1.in").read_text() == "old test\n"
    assert not (problem / "tests.new").exists()
