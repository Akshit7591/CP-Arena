import hashlib
import json
import signal
import sys
import tempfile
from pathlib import Path

from judge.sandbox import SandboxError, run_in_sandbox

# Compiling is untrusted too, so it also runs in the sandbox, with bigger limits.
COMPILE_TIME_LIMIT_S = 30
COMPILE_MEMORY_MB = 1024
COMPILE_PROCESSES = 16          # g++ starts cc1plus, as, ld ...
COMPILE_ENV = ["PATH=/usr/bin:/bin"]

# The checker is our own code, but a buggy checker could hang, so it runs in the sandbox too.
CHECKER_TIME_LIMIT_S = 10
CHECKER_MEMORY_MB = 512
CHECKER_FAIL_EXIT_CODE = 3      # testlib: "the checker itself found a problem"

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "build" / "cache"


class JudgeError(Exception):
    """The problem package is broken (e.g. the checker). Our fault, not the contestant's."""


def load_problem(problem_dir):
    """Read problem.json and return it as a dict."""
    with open(problem_dir / "problem.json") as f:
        return json.load(f)


def compile_cpp(src, exe, extra_files=None):
    """Compile src into exe INSIDE the sandbox. Return (True, "") or (False, error_text).
    extra_files: more files the compiler needs in the box, e.g. {"testlib.h": path}."""
    result = run_in_sandbox(
        ["/usr/bin/g++", "-O2", "-std=c++17", "sol.cpp", "-o", "sol"],
        files={"sol.cpp": src, **(extra_files or {})},
        stdin_text="",
        time_limit_s=COMPILE_TIME_LIMIT_S,
        memory_limit_mb=COMPILE_MEMORY_MB,
        processes=COMPILE_PROCESSES,
        env=COMPILE_ENV,
        collect={"sol": exe},
    )
    if result.status == "OK" and Path(exe).exists():
        return True, ""
    if result.oom_killed:
        return False, "the compiler ran out of memory"
    if result.status == "TO":
        return False, f"compilation took longer than {COMPILE_TIME_LIMIT_S} s"
    return False, result.stderr

def compile_cached(src, testlib=None):
    """Compile one of OUR programs (checker, generator, validator, reference) and reuse it.
    Compiled programs are cached in build/cache, named by a hash of their source
    (plus testlib.h, if they need it). Raises JudgeError if it doesn't compile."""
    extra_files = {"testlib.h": testlib} if testlib else {}
    data = src.read_bytes() + (testlib.read_bytes() if testlib else b"")
    digest = hashlib.sha256(data).hexdigest()[:16]
    exe = CACHE_DIR / f"{src.stem}_{digest}"
    if exe.exists():
        return exe
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp_exe = CACHE_DIR / f"{exe.name}.tmp"
    ok, error = compile_cpp(src, tmp_exe, extra_files=extra_files)
    if not ok:
        raise JudgeError(f"{src.name} does not compile:\n{error}")
    tmp_exe.replace(exe)        # appears in the cache only when complete
    return exe


def get_checker(problem_dir, problem):
    """Return the compiled checker's path, or None to compare tokens."""
    name = problem.get("checker", "tokens")
    if name == "tokens":
        return None
    return compile_cached(problem_dir / name, testlib=problem_dir.parent / "testlib.h")


def check_output(checker, input_file, output_text, answer_file):
    """Decide whether output_text is a correct answer. Return (accepted, comment)."""
    if checker is None:
        return output_text.split() == answer_file.read_text().split(), ""
    with tempfile.TemporaryDirectory() as tmp:
        output_file = Path(tmp) / "output.txt"
        output_file.write_text(output_text)
        result = run_in_sandbox(
            ["./chk", "input.txt", "output.txt", "answer.txt"],
            files={"chk": checker, "input.txt": input_file,
                   "output.txt": output_file, "answer.txt": answer_file},
            stdin_text="",
            time_limit_s=CHECKER_TIME_LIMIT_S,
            memory_limit_mb=CHECKER_MEMORY_MB,
        )
    comment = (result.stderr or result.stdout).strip()
    if result.status == "OK":
        return True, comment
    if result.status == "RE" and result.exit_code != CHECKER_FAIL_EXIT_CODE:
        return False, comment           # 1 = wrong answer, 2 = wrong format, ...: all "wrong"
    raise JudgeError(f"checker failed (status {result.status}, exit code {result.exit_code}): {comment}")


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


def run_test(exe, input_file, answer_file, time_limit_s, memory_limit_mb, checker):
    """Run exe on one test in the sandbox. Return (verdict, time_ms, memory_kb, comment)."""
    result = run_in_sandbox(
        ["./sol"],
        files={"sol": exe},
        stdin_text=input_file.read_text(),
        time_limit_s=time_limit_s,
        memory_limit_mb=memory_limit_mb,
    )
    ms = result.time_s * 1000
    kb = result.memory_kb

    # Most specific explanation first: an OOM kill ALSO looks like status SG.
    if result.oom_killed:
        return "MLE", ms, kb, ""
    if result.status == "TO":
        return "TLE", ms, kb, ""
    if result.status == "SG" and result.exit_signal == signal.SIGXFSZ:
        return "OLE", ms, kb, ""             # Output Limit Exceeded: wrote past --fsize
    if result.status == "SG":
        return f"RE ({signal.Signals(result.exit_signal).name})", ms, kb, ""
    if result.status == "RE":
        return f"RE (exit code {result.exit_code})", ms, kb, ""
    accepted, comment = check_output(checker, input_file, result.stdout, answer_file)
    return ("AC" if accepted else "WA"), ms, kb, comment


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
        checker = get_checker(problem_dir, problem)

        max_ms, max_kb = 0, 0
        for i, (inp, ans) in enumerate(tests, start=1):
            verdict, ms, kb, comment = run_test(exe, inp, ans, time_limit_s, memory_limit_mb, checker)
            max_ms, max_kb = max(max_ms, ms), max(max_kb, kb)
            print(f"test {i}: {verdict} ({ms:.0f} ms, {kb / 1024:.1f} MB) {comment}", file=sys.stderr)
            if verdict != "AC":
                return f"{verdict} on test {i}"
        return f"AC ({len(tests)} tests, max {max_ms:.0f} ms, {max_kb / 1024:.1f} MB)"


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} source.cpp problem_dir", file=sys.stderr)
        sys.exit(2)
    src, problem_dir = Path(sys.argv[1]), Path(sys.argv[2])
    try:
        print(judge(src, problem_dir))
    except (SandboxError, JudgeError) as e:
        print(f"judge error: {e}", file=sys.stderr)
        print("JE")                      # Judge Error: our fault, not the contestant's
        sys.exit(3)


if __name__ == "__main__":
    main()