import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COMPILE_TIME_LIMIT = 30  # seconds
TIME_LIMIT = 2.0         # seconds per test


def compile_cpp(src, exe):
    """Compile src into exe. Return (True, "") if it worked, else (False, error_text)."""
    try:
        result = subprocess.run(
            ["g++", "-O2", "-std=c++17", str(src), "-o", str(exe)],  # str(): Path -> text
            capture_output=True,
            text=True,
            errors="replace",            # strange bytes become '?' instead of crashing
            timeout=COMPILE_TIME_LIMIT,  # compiling can't hang forever
        )
    except subprocess.TimeoutExpired:
        return False, f"compilation took longer than {COMPILE_TIME_LIMIT} s"
    if result.returncode != 0:
        return False, result.stderr      # g++ writes its errors to stderr
    return True, ""


def find_tests(tests_dir):
    """Return [(input_path, answer_path), ...] sorted by test number."""
    tests = []
    for inp in tests_dir.glob("*.in"):           # every file ending in .in
        ans = inp.with_suffix(".ans")            # 5.in -> 5.ans
        if not ans.exists():
            print(f"warning: {inp.name} has no answer file, skipping", file=sys.stderr)
            continue                             # skip to the next file
        tests.append((inp, ans))
    # sort by the NUMBER in the name, so 2 comes before 10
    tests.sort(key=lambda pair: int(pair[0].stem))
    return tests


def run_test(exe, input_file, answer_file, time_limit=TIME_LIMIT):
    """Run exe on one test. Return (verdict, time_in_ms)."""
    input_data = input_file.read_text()
    answer = answer_file.read_text()

    start = time.perf_counter()                  # start the stopwatch
    try:
        result = subprocess.run(
            [str(exe)],                          # full path to the program
            input=input_data,                    # like  < input_file
            capture_output=True,                 # like  > output
            text=True,
            errors="replace",
            timeout=time_limit,
        )
    except subprocess.TimeoutExpired:
        return "TLE", time_limit * 1000
    elapsed_ms = (time.perf_counter() - start) * 1000   # stop the stopwatch

    if result.returncode != 0:
        if result.returncode < 0:                # negative = killed by a signal
            name = signal.Signals(-result.returncode).name
            return f"RE ({name})", elapsed_ms
        return f"RE (exit code {result.returncode})", elapsed_ms

    if result.stdout.split() == answer.split():  # compare token by token
        return "AC", elapsed_ms
    return "WA", elapsed_ms


def judge(src, problem_dir):
    """Judge one source file on every test of a problem. Return the final verdict line."""
    tests = find_tests(problem_dir / "tests")
    if not tests:
        print(f"error: no tests found in {problem_dir / 'tests'}", file=sys.stderr)
        sys.exit(2)

    # a private folder for this run; deleted automatically at the end of the 'with'
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sol"

        ok, error = compile_cpp(src, exe)
        if not ok:
            print(error, file=sys.stderr)
            return "CE"

        max_ms = 0
        for i, (inp, ans) in enumerate(tests, start=1):
            verdict, ms = run_test(exe, inp, ans)
            max_ms = max(max_ms, ms)
            print(f"test {i}: {verdict} ({ms:.0f} ms)", file=sys.stderr)  # details for humans
            if verdict != "AC":
                return f"{verdict} on test {i}"   # stop at the first failure
        return f"AC ({len(tests)} tests, max {max_ms:.0f} ms)"


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} source.cpp problem_dir", file=sys.stderr)
        sys.exit(2)
    src, problem_dir = Path(sys.argv[1]), Path(sys.argv[2])
    print(judge(src, problem_dir))   # the ONLY line on stdout


if __name__ == "__main__":
    main()