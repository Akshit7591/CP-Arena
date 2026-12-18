"""Manual check: run each sum solution in the sandbox and print what isolate reports."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # so 'judge' can be imported
from judge.sandbox import run_in_sandbox

SUM = Path(__file__).resolve().parent.parent / "problems" / "sum"

for name in ["sol_ac", "sol_wa", "sol_tle", "sol_re", "sol_mle"]:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sol"
        subprocess.run(["g++", "-O2", "-std=c++17", str(SUM / f"{name}.cpp"), "-o", str(exe)], check=True)
        r = run_in_sandbox(["./sol"], {"sol": exe}, "3\n1 2 3\n", time_limit_s=2.0, memory_limit_mb=256)
        print(f"{name:8} status={r.status:3} time={r.time_s:.3f}s mem={r.memory_kb}KB "
              f"oom={r.oom_killed} sig={r.exit_signal} out={r.stdout.strip()!r}")
