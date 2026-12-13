import signal
import subprocess
import sys

COMPILE_TIME_LIMIT = 30  # seconds


def compile_cpp(src, exe):
    """Compile src into exe. Return (True, "") if it worked, else (False, error_text)."""
    try:
        result = subprocess.run(
            ["g++", "-O2", "-std=c++17", src, "-o", exe],
            capture_output=True,
            text=True,
            errors="replace",            # FIX 3: never crash on strange bytes
            timeout=COMPILE_TIME_LIMIT,  # FIX 2: compiling can't run forever
        )
    except subprocess.TimeoutExpired:
        return False, f"compilation took longer than {COMPILE_TIME_LIMIT} s"
    if result.returncode != 0:
        return False, result.stderr
    return True, ""


def run_test(exe, input_file, answer_file, time_limit=2.0):
    """Run exe on one test and return a verdict string."""
    with open(input_file) as f:
        input_data = f.read()
    with open(answer_file) as f:
        answer = f.read()

    try:
        result = subprocess.run(
            ["./" + exe],
            input=input_data,
            capture_output=True,
            text=True,
            errors="replace",            # FIX 3: never crash on strange bytes
            timeout=time_limit,
        )
    except subprocess.TimeoutExpired:
        return "TLE"

    if result.returncode != 0:
        print(f"returncode: {result.returncode}", file=sys.stderr)
        if result.returncode < 0:        # negative = killed by a signal
            name = signal.Signals(-result.returncode).name
            return f"RE ({name})"
        return f"RE (exit code {result.returncode})"

    if result.stdout.split() == answer.split():
        return "AC"
    return "WA"


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} source.cpp input.txt answer.txt", file=sys.stderr)
        sys.exit(2)

    src, input_file, answer_file = sys.argv[1], sys.argv[2], sys.argv[3]
    exe = "sol"

    ok, error = compile_cpp(src, exe)
    if not ok:
        print("CE")
        print(error, file=sys.stderr)    # FIX 1: details go to stderr
        sys.exit(1)

    print(run_test(exe, input_file, answer_file))


if __name__ == "__main__":
    main()