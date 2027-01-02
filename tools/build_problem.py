"""Build a problem's tests from its test plan.

Usage: python3 -m tools.build_problem problems/<name>

Each line of the "tests" list in problem.json makes one test:
  gen <args...>    run the problem's generator (gen.cpp) with these arguments
  manual <file>    use problems/<name>/manual/<file> as it is
Every test must pass the validator (val.cpp). Answers come from the reference
solution (ref.cpp). Everything runs inside the sandbox.
"""
import shutil
import sys
from pathlib import Path

from judge.judge import JudgeError, compile_cached, load_problem
from judge.sandbox import SandboxError, run_in_sandbox

TOOL_TIME_LIMIT_S = 10          # for the generator and the validator
TOOL_MEMORY_MB = 1024


class BuildError(Exception):
    """A test couldn't be built: a bad plan line, an invalid test, or the reference failed."""


def run_tool(exe, args=(), stdin_text=""):
    """Run one of our own programs (generator or validator) in the sandbox."""
    return run_in_sandbox(
        ["./prog", *args],
        files={"prog": exe},
        stdin_text=stdin_text,
        time_limit_s=TOOL_TIME_LIMIT_S,
        memory_limit_mb=TOOL_MEMORY_MB,
    )


def make_input(problem_dir, gen, line):
    """Turn one plan line into the text of a test input."""
    words = line.split()
    if not words:
        raise BuildError("empty line in the test plan")
    if words[0] == "gen":
        result = run_tool(gen, words[1:])
        if result.status != "OK":
            raise BuildError(f"generator failed on '{line}': {result.stderr.strip()}")
        return result.stdout
    if words[0] == "manual" and len(words) == 2:
        return (problem_dir / "manual" / words[1]).read_text()
    raise BuildError(f"unknown plan line: '{line}'")


def build_problem(problem_dir):
    """Rebuild problem_dir/tests. The old tests are replaced only if EVERY new test is fine."""
    problem = load_problem(problem_dir)
    testlib = problem_dir.parent / "testlib.h"
    gen = compile_cached(problem_dir / "gen.cpp", testlib)
    val = compile_cached(problem_dir / "val.cpp", testlib)
    ref = compile_cached(problem_dir / "ref.cpp")

    new_dir = problem_dir / "tests.new"
    shutil.rmtree(new_dir, ignore_errors=True)
    new_dir.mkdir()
    try:
        for i, line in enumerate(problem["tests"], start=1):
            test = make_input(problem_dir, gen, line)

            check = run_tool(val, stdin_text=test)
            if check.status != "OK":
                raise BuildError(f"test {i} ('{line}') is invalid: {check.stderr.strip()}")

            answer = run_in_sandbox(
                ["./ref"],
                files={"ref": ref},
                stdin_text=test,
                time_limit_s=problem["time_limit_ms"] / 1000,
                memory_limit_mb=problem["memory_limit_mb"],
            )
            if answer.status != "OK":
                raise BuildError(f"reference failed on test {i} ('{line}'): {answer.message}")

            (new_dir / f"{i}.in").write_text(test)
            (new_dir / f"{i}.ans").write_text(answer.stdout)
            print(f"test {i}: {line:<36} {len(test):>9} bytes   answer {answer.stdout.strip()[:20]}")
    except Exception:
        shutil.rmtree(new_dir, ignore_errors=True)     # throw away the half-built tests
        raise                                          # and pass the error on

    tests_dir = problem_dir / "tests"
    shutil.rmtree(tests_dir, ignore_errors=True)
    new_dir.rename(tests_dir)
    print(f"built {len(problem['tests'])} tests in {tests_dir}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 -m tools.build_problem problems/<name>", file=sys.stderr)
        sys.exit(2)
    try:
        build_problem(Path(sys.argv[1]))
    except (BuildError, JudgeError, SandboxError) as e:
        print(f"build failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
