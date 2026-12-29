"""Grades lab CI: plays your workflow on five versions of a small repo, one healthy and four with something wrong. python ci/check.py [solution]
What it plays: the `run:` lines of the job `check`, and how deep checkout fetches. Other `uses:` steps are skipped."""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

HERE, fails, IMAGE = Path(__file__).parent, 0, "studystack-lab-ci"
text = (HERE / ("solution.yml" if "solution" in sys.argv else "ci.yml")).read_text(encoding="utf-8")


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


def stop(en, vi, more=""):
    sys.exit(f"{en}, nothing was checked. / {vi}, chưa chấm gì cả.\n{more[-800:]}")


try:
    flow = yaml.safe_load(text); jobs = flow["jobs"]; steps = jobs["check"]["steps"]; deploy = jobs["deploy"]
    assert all(isinstance(s, dict) for s in steps)
except (yaml.YAMLError, KeyError, TypeError, AssertionError) as e:
    stop("The workflow cannot be read, or the jobs `check` and `deploy` are gone", "Không đọc được workflow, hoặc mất job `check` hay `deploy`", str(e))
soft = [s for s in steps if s.get("continue-on-error")]
runs = [s["run"] for s in steps if "run" in s and s not in soft]
depth = next((s.get("with", {}).get("fetch-depth", 1) for s in steps if str(s.get("uses", "")).startswith("actions/checkout")), None)
if depth is None or not runs:
    stop("The job `check` needs actions/checkout and at least one `run:`", "Job `check` cần actions/checkout và ít nhất một dòng `run:`")

print("Building the machine that plays your workflow. / Đang dựng máy chạy workflow của bạn.", flush=True)
b = subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(HERE)], capture_output=True, text=True)
if b.returncode:
    stop("Docker could not build it", "Docker không dựng được", b.stderr)

KEY = "ghp_" + "x7Kq2mVw9RtZ4bNc8LpYs3HdJf6GaTe1UoQi"  # made up. In two pieces, so scanners leave this file alone
CHANGE = {  # what happens to the repo before your workflow sees it
    "healthy": "true",
    "test": "sed -i 's/sum(amount/max(amount/' sort.py",
    "prompt": "echo 'Sort the expense into food or other.' > prompt.txt",
    "library": "echo 'idna==3.6' > requirements.txt",
    "key": f"echo 'TOKEN = \"{KEY}\"' > config.py; git add -A; git commit -qm oops; rm config.py",
}


def play(name):
    """True when every step ends well, like the green tick on GitHub."""
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".run-") as d:
        for i, r in enumerate(runs):
            Path(d, f"{i:02}.sh").write_text(r, encoding="utf-8")
        clone = f"git clone -q {'' if depth == 0 else f'--depth {int(depth)}'} file:///repo /work"
        script = f"""set -e
git config --global user.email a@b.c; git config --global user.name lab; git config --global init.defaultBranch main
cp -r /app /repo; cd /repo; rm -rf __pycache__; git init -q; git add -A; git commit -qm start
{CHANGE[name]}
git add -A; git commit -qm change --allow-empty
{clone}; cd /work; export CI=true
for f in /steps/*.sh; do bash -e $f > /tmp/out 2>&1 || {{ echo "STEP $(basename $f .sh)"; tail -3 /tmp/out; exit 9; }}; done"""
        p = subprocess.run(["docker", "run", "--rm", "-v", f"{HERE.resolve()}/app:/app:ro", "-v", f"{d}:/steps:ro", IMAGE, "bash", "-c", script], capture_output=True, text=True, timeout=150)
    if p.returncode not in (0, 9):
        stop("The lab machine failed", "Máy của phòng thực hành bị lỗi", p.stderr + p.stdout)
    where = p.stdout.split("STEP ")[-1].split("\n", 1) if p.returncode else None
    return p.returncode == 0, "every step was green" if not where else f"stopped at: {runs[int(where[0])].strip().splitlines()[0]}", p.stdout


with ThreadPoolExecutor(3) as pool:
    R = dict(zip(CHANGE, pool.map(play, CHANGE)))
if not R["healthy"][0]:
    print(R["healthy"][2][-600:])
ok(R["healthy"][0], "a healthy repo is green", "repo lành thì xanh", R["healthy"][1])
red = lambda n: not R[n][0] and R["healthy"][0]  # red for everything proves nothing
ok(red("test"), "a broken calculation is red", "hỏng phép tính thì đỏ", R["test"][1])
ok(red("prompt"), "a worse prompt is red", "prompt tệ đi thì đỏ", R["prompt"][1])
ok(red("key"), "a key that was committed, then deleted, is red", "khoá lỡ commit rồi xoá vẫn đỏ", R["key"][1])
ok(red("library"), "a library with a known hole is red", "thư viện có lỗ hổng đã biết thì đỏ", R["library"][1])
needs = deploy.get("needs") or []
rights = flow.get("permissions") or jobs["check"].get("permissions")
ok("check" in ([needs] if isinstance(needs, str) else needs) and "refs/heads/main" in str(deploy.get("if", "")) and isinstance(rights, dict) and "write" not in rights.values(),
   "it ships only from main, after the checks, with read-only rights", "chỉ đưa lên từ main, sau khi kiểm, quyền chỉ đọc", f"needs: {needs or 'nothing'} · if: {deploy.get('if', 'always')} · permissions: {rights or 'the default'}")
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
