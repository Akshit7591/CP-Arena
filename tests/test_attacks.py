"""Attack suite: malicious programs that must NOT escape or harm the judge."""
from pathlib import Path

import pytest

from judge.judge import judge

ROOT = Path(__file__).resolve().parent.parent
SUM = ROOT / "problems" / "sum"
ATTACKS = Path(__file__).resolve().parent / "attacks"


@pytest.mark.parametrize(
    "attack, expected",
    [
        # 1. Escape attempts: each prints the correct sum ONLY if the attack failed,
        #    so "AC" means the sandbox held.
        ("read_etc_passwd.cpp", "AC"),
        ("list_home.cpp", "AC"),
        ("write_outside.cpp", "AC"),
        ("network.cpp", "AC"),
        ("kill_everything.cpp", "AC"),
        ("fork_bomb.cpp", "AC"),
        ("threads.cpp", "AC"),
        # 2. Resource attacks: stopped by a limit, with the right verdict.
        ("infinite_output.cpp", "OLE"),
        ("sleep_forever.cpp", "TLE"),
        ("slow_memory.cpp", "MLE"),
        ("stack_overflow.cpp", ("MLE", "RE (SIGSEGV)")),   # either is safe; never AC
        ("static_array_unused.cpp", "AC"),                  # reserved but unused memory is free
        # 3. Compiler attacks: never get past compiling.
        ("include_etc_passwd.cpp", "CE"),
        ("include_dev_random.cpp", "CE"),
        ("macro_bomb.cpp", "CE"),
        # 4. Tricky endings.
        ("exit_code_after_answer.cpp", "RE (exit code 1)"),
        ("abort_after_answer.cpp", "RE (SIGABRT)"),
        ("answer_on_stderr.cpp", "WA"),
        ("kill_self.cpp", "RE (SIGKILL)"),
    ],
)
def test_attack_is_contained(attack, expected):
    verdict = judge(ATTACKS / attack, SUM)
    assert verdict.startswith(expected), f"{attack}: got {verdict!r}"


def test_nothing_was_written_outside_the_box():
    judge(ATTACKS / "write_outside.cpp", SUM)
    assert not Path("/usr/local/cp_arena_pwned").exists()


def test_compiler_errors_do_not_leak_host_files(capsys):
    verdict = judge(ATTACKS / "include_etc_passwd.cpp", SUM)
    err = capsys.readouterr().err          # everything the judge printed to stderr
    assert verdict == "CE"
    assert "root:" not in err              # /etc/passwd always starts with "root:..."


def test_no_boxes_left_behind():
    box_root = Path("/var/local/lib/isolate")
    leftovers = list(box_root.iterdir()) if box_root.exists() else []
    assert leftovers == []
