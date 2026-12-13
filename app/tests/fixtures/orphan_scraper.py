"""Leaves a child process running after it exits, like a browser that outlives its scraper."""

import subprocess
import sys

child = subprocess.Popen(
    [sys.executable, "-c", "import time; time.sleep(300)"],
    stdin=subprocess.DEVNULL,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
open("orphan.pid", "w").write(str(child.pid))
