"""Run untrusted programs inside the isolate sandbox."""
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

OUTPUT_LIMIT_KB = 64 * 1024   # max size of any file the program writes (64 MB)


class SandboxError(Exception):
    """isolate itself failed. That's the judge's problem, not the contestant's."""


@dataclass
class RunResult:
    status: str        # "OK", "TO" (timeout), "SG" (killed by signal), "RE" (non-zero exit)
    time_s: float      # CPU time used
    wall_s: float      # wall-clock time used
    memory_kb: int     # peak memory measured by the cgroup
    exit_code: int     # exit code (0 if it was killed by a signal)
    exit_signal: int   # signal that killed it (0 if none)
    oom_killed: bool   # killed for going over the memory limit?
    message: str       # isolate's explanation, e.g. "Time limit exceeded"
    stdout: str
    stderr: str


def parse_meta(text):
    """Turn isolate's meta file ('key:value' per line) into a dict of strings."""
    meta = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key] = value
    return meta


def _isolate(box_id, *args):
    """Run one isolate command for this box and return the CompletedProcess."""
    return subprocess.run(
        ["isolate", f"--box-id={box_id}", "--cg", *args],
        capture_output=True, text=True, errors="replace",
    )


def _read_box_file(box_dir, name):
    path = box_dir / name
    if not path.exists():
        return ""
    return path.read_bytes().decode(errors="replace")


def run_in_sandbox(command, files, stdin_text, time_limit_s, memory_limit_mb,
                   box_id=0, processes=1, env=(), extra_time_s=0.5, wall_limit_s=None,
                   collect=None):
    """
    Run `command` in a FRESH isolate box and return a RunResult.

    files:    {name_inside_box: path_outside}  copied IN before the run
    collect:  {name_inside_box: path_outside}  copied OUT after the run (if the file exists)
    env:      extra environment variables, e.g. ["PATH=/usr/bin:/bin"]
    """
    if wall_limit_s is None:
        wall_limit_s = time_limit_s * 3 + 1

    _isolate(box_id, "--cleanup")                       # remove leftovers of a crashed run
    init = _isolate(box_id, "--init")
    if init.returncode != 0:
        raise SandboxError(f"isolate --init failed: {init.stderr.strip()}")
    box_dir = Path(init.stdout.strip()) / "box"

    try:
        for name, src in files.items():
            dest = box_dir / name
            shutil.copyfile(src, dest)
            dest.chmod(0o755)
        (box_dir / "in.txt").write_text(stdin_text)

        with tempfile.TemporaryDirectory() as tmp:
            meta_path = Path(tmp) / "meta.txt"
            args = [
                f"--time={time_limit_s}",
                f"--extra-time={time_limit_s + extra_time_s}",  # a TOTAL, measured from the start
                f"--wall-time={wall_limit_s}",
                f"--cg-mem={memory_limit_mb * 1024}",           # isolate wants KB
                f"--fsize={OUTPUT_LIMIT_KB}",
                f"--processes={processes}",
                *[f"--env={e}" for e in env],
                "--stdin=in.txt", "--stdout=out.txt", "--stderr=err.txt",
                f"--meta={meta_path}",
                "--run", "--", *command,
            ]
            run = _isolate(box_id, *args)
            meta = parse_meta(meta_path.read_text() if meta_path.exists() else "")
        for name, dest in (collect or {}).items():
            produced = box_dir / name
            if produced.exists():
                shutil.copyfile(produced, dest)
                Path(dest).chmod(0o755)    
        # isolate exits 0 (program OK) or 1 (program failed); anything else is isolate's own failure
        if run.returncode not in (0, 1) or meta.get("status") == "XX":
            raise SandboxError(f"isolate failed: {meta.get('message') or run.stderr.strip()}")

        return RunResult(
            status=meta.get("status", "OK"),
            time_s=float(meta.get("time", 0)),
            wall_s=float(meta.get("time-wall", 0)),
            memory_kb=int(meta.get("cg-mem", meta.get("max-rss", 0))),
            exit_code=int(meta.get("exitcode", 0)),
            exit_signal=int(meta.get("exitsig", 0)),
            oom_killed=meta.get("cg-oom-killed") == "1",
            message=meta.get("message", ""),
            stdout=_read_box_file(box_dir, "out.txt"),
            stderr=_read_box_file(box_dir, "err.txt"),
        )
    finally:
        _isolate(box_id, "--cleanup")                   # always wipe the box
