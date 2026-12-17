import os
import subprocess
import time
from pathlib import Path

from app.runs import runner

FIXTURES = Path(__file__).parent / "fixtures"
ENV = {
    "PATH": os.environ["PATH"],
    "EMAIL": "a@b.c",
    "DRY_RUN": "True",
    "FIRST_NAME": "Jo",
    "BROKER_POKER_HEADLESS": "0",
}
if os.name == "nt":  # Windows cannot start Python (sockets, temp files) without these
    ENV.update({name: os.environ[name] for name in ("SYSTEMROOT", "TEMP", "TMP") if name in os.environ})


def run(name, tmp_path, no_human=False, timeout=20, on_wait=lambda prompt, kind: ""):
    return runner.run_scraper(FIXTURES / name, ENV, tmp_path, no_human=no_human, timeout=timeout, on_wait=on_wait)


def test_ok_gets_profile_env_and_no_dotenv(tmp_path):
    result = run("ok_scraper.py", tmp_path)
    assert result.status == "completed"
    assert "EMAIL=a@b.c" in result.log_tail and "DRY=True" in result.log_tail


def test_warning_counts(tmp_path):
    result = run("warn_scraper.py", tmp_path)
    assert result.status == "completed" and result.warnings == 1


def test_crash_and_exit(tmp_path):
    assert run("crash_scraper.py", tmp_path).status == "failed"
    assert run("exit_scraper.py", tmp_path / "b").status == "failed"


def test_skip_line(tmp_path):
    assert run("skip_scraper.py", tmp_path).status == "skipped"


def test_prompts_answered(tmp_path):
    seen = []
    result = run("prompt_scraper.py", tmp_path, on_wait=lambda prompt, kind: (seen.append((prompt, kind)), "XYZ")[1])
    assert result.status == "completed" and "GOT XYZ" in result.log_tail
    assert seen == [("", "continue"), ("CAPTCHA code: ", "text")]


def test_no_human_skips(tmp_path):
    assert run("prompt_scraper.py", tmp_path, no_human=True).status == "skipped"


def test_timeout_kills_process(tmp_path):
    started = time.time()
    result = run("hang_scraper.py", tmp_path, timeout=1)
    assert result.status == "failed" and "timed out" in result.note and time.time() - started < 15


def _alive(pid):
    if os.name == "nt":
        listing = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in listing.stdout.split()
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def test_processes_left_behind_by_a_scraper_are_killed(tmp_path):
    assert run("orphan_scraper.py", tmp_path).status == "completed"
    pid = int((tmp_path / "orphan.pid").read_text())
    for _ in range(20):
        if not _alive(pid):
            break
        time.sleep(0.1)
    assert not _alive(pid)


def test_headless_runs_use_a_normal_chrome_user_agent_and_headed_runs_are_untouched(tmp_path):
    from app.config import HEADLESS_USER_AGENT

    assert "HeadlessChrome" not in HEADLESS_USER_AGENT and "Chrome/" in HEADLESS_USER_AGENT
    result = runner.run_scraper(
        FIXTURES / "ua_scraper.py",
        {**ENV, "BROKER_POKER_HEADLESS": "1"},
        tmp_path / "h",
        no_human=False,
        timeout=20,
        on_wait=lambda prompt, kind: "",
    )
    assert HEADLESS_USER_AGENT in result.log_tail
    result = runner.run_scraper(
        FIXTURES / "ua_scraper.py",
        {**ENV, "BROKER_POKER_HEADLESS": "1", "BROKER_POKER_USER_AGENT": "X/1"},
        tmp_path / "o",
        no_human=False,
        timeout=20,
        on_wait=lambda prompt, kind: "",
    )
    assert "--user-agent=X/1" in result.log_tail
    result = runner.run_scraper(
        FIXTURES / "ua_scraper.py",
        {**ENV, "BROKER_POKER_HEADLESS": "0"},
        tmp_path / "w",
        no_human=False,
        timeout=20,
        on_wait=lambda prompt, kind: "",
    )
    assert "UA_ARGS []" in result.log_tail
