import json
import resource
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COMPILE_TIME_LIMIT = 30  # seconds


def load_problem(problem_dir):
    """Read problem.json and return it as a dict."""
    with open(problem_dir / "problem.json") as f:
        return json.load(f)


def compile_cpp(src, exe):
    """Compile src into exe. Return (True, "") if it worked, else (False, error_text)."""
    try:
        result = subprocess.run(
            ["g++", "-O2", "-std=c++17", str(src), "-o", str(exe)],
            capture_output=True, text=True, errors="replace",
            timeout=COMPILE_TIME_LIMIT,
        )
    except subprocess.TimeoutExpired:
        return False, f"compilation took longer than {COMPILE_TIME_LIMIT} s"
    if result.returncode != 0:
        return False, result.stderr
    return True, ""


def find_tests(tests_dir):
    """Return [(input_path, answer_path), ...] sorted by test number."""
    tests = []
    for inp in tests_dir.glob("*.in"):
        ans = inp.with_suffix(".ans")
        if not ans.exists():
            print(f"warning: {inp.name} has no answer file, skipping", file=sys.stderr)
            continue
        tests.append((inp, ans))
    tests.sort(key=lambda pair: int(pair[0].stem))
    return tests


def make_limiter(time_limit_s, memory_limit_mb):
    """Return a function that sets OS limits inside the child process before it starts."""
    def apply_limits():
        cpu = int(time_limit_s) + 1                     # whole seconds, a little generous
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        mem = memory_limit_mb * 1024 * 1024             # MB -> bytes
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
    return apply_limits


def cpu_time_of_children():
    """Total CPU seconds used so far by all finished child processes."""
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def run_test(exe, input_file, answer_file, time_limit_s, memory_limit_mb):
    """Run exe on one test. Return (verdict, cpu_time_ms)."""
    input_data = input_file.read_text()
    answer = answer_file.read_text()

    cpu_before = cpu_time_of_children()
    try:
        result = subprocess.run(
            [str(exe)], input=input_data, capture_output=True,
            text=True, errors="replace",
            timeout=time_limit_s * 3,                   # wall-clock safety net
            preexec_fn=make_limiter(time_limit_s, memory_limit_mb),
        )
    except subprocess.TimeoutExpired:
        return "TLE", time_limit_s * 1000
    cpu_ms = (cpu_time_of_children() - cpu_before) * 1000

    if cpu_ms > time_limit_s * 1000:
        return "TLE", cpu_ms
    if result.returncode != 0:
        if result.returncode < 0:
            name = signal.Signals(-result.returncode).name
            if name in ("SIGXCPU", "SIGKILL"):
                return "TLE", cpu_ms
            if name == "SIGABRT" and "bad_alloc" in result.stderr:
                return "MLE", cpu_ms
            return f"RE ({name})", cpu_ms
        return f"RE (exit code {result.returncode})", cpu_ms
    if result.stdout.split() == answer.split():
        return "AC", cpu_ms
    return "WA", cpu_ms


def judge(src, problem_dir):
    """Judge one source file on every test of a problem. Return the final verdict line."""
    problem = load_problem(problem_dir)
    time_limit_s = problem["time_limit_ms"] / 1000
    memory_limit_mb = problem["memory_limit_mb"]

    tests = find_tests(problem_dir / "tests")
    if not tests:
        print(f"error: no tests found in {problem_dir / 'tests'}", file=sys.stderr)
        sys.exit(2)

    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sol"
        ok, error = compile_cpp(src, exe)
        if not ok:
            print(error, file=sys.stderr)
            return "CE"

        max_ms = 0
        for i, (inp, ans) in enumerate(tests, start=1):
            verdict, ms = run_test(exe, inp, ans, time_limit_s, memory_limit_mb)
            max_ms = max(max_ms, ms)
            print(f"test {i}: {verdict} ({ms:.0f} ms)", file=sys.stderr)
            if verdict != "AC":
                return f"{verdict} on test {i}"
        return f"AC ({len(tests)} tests, max {max_ms:.0f} ms)"


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} source.cpp problem_dir", file=sys.stderr)
        sys.exit(2)
    src, problem_dir = Path(sys.argv[1]), Path(sys.argv[2])
    print(judge(src, problem_dir))


if __name__ == "__main__":
    main()