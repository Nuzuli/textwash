import subprocess
import sys


def run_cli(args, stdin_text=""):
    return subprocess.run(
        [sys.executable, "-m", "textwash.cli", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        check=False,
    )


def test_stdin_to_stdout():
    result = run_cli([], stdin_text="a\u200bb")
    assert result.returncode == 0
    assert result.stdout == "ab"
    assert "invisible characters removed: 1" in result.stderr


def test_check_mode_dirty_exits_1():
    result = run_cli(["--check"], stdin_text="a\u200bb")
    assert result.returncode == 1


def test_check_mode_clean_exits_0():
    result = run_cli(["--check"], stdin_text="clean text")
    assert result.returncode == 0


def test_file_input_and_output(tmp_path):
    src = tmp_path / "dirty.txt"
    dst = tmp_path / "clean.txt"
    src.write_text("\u201chello\u201d", encoding="utf-8")
    result = run_cli([str(src), "-o", str(dst)])
    assert result.returncode == 0
    assert dst.read_text(encoding="utf-8") == '"hello"'


def test_missing_file_exits_2(tmp_path):
    result = run_cli([str(tmp_path / "nope.txt")])
    assert result.returncode == 2
