"""Grades lab U01 in a container with Node and a real browser. python u01/check.py [solution]"""
import subprocess
import sys
from pathlib import Path

print("The first run builds a small image with a browser. / Lần đầu phải dựng một máy nhỏ có trình duyệt.", flush=True)
sys.exit(subprocess.run(["docker", "compose", "run", "--rm", "-T", "-e", f"SRC={'solution' if 'solution' in sys.argv else 'src'}", "web",
                         "sh", "-c", "npm install --no-audit --no-fund --loglevel=error >/dev/null && node check.mjs"], cwd=Path(__file__).parents[1]).returncode)
