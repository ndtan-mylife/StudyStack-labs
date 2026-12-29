"""Grades lab ship: builds eight releases, good and bad, and hands each to your deploy.sh. No Docker, no network. python ship/check.py [solution]"""
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT, fails = HERE / ("solution.sh" if "solution" in sys.argv else "deploy.sh"), 0
if not shutil.which("ssh-keygen"):
    sys.exit("ssh-keygen is missing, nothing was checked / Thiếu ssh-keygen, chưa chấm gì cả.")
ROOM = Path(tempfile.mkdtemp()); shutil.copy(SCRIPT, ROOM / "deploy.sh")  # your folder stays clean
run = lambda *a, **k: subprocess.run([str(x) for x in a], cwd=ROOM, capture_output=True, text=True, **k)
for who in ("ci", "stranger"):
    run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", ROOM / who, "-C", who)
(ROOM / "signers").write_text(f"ci@me {(ROOM / 'ci.pub').read_text()}")
MAIN = ".github/workflows/release.yml@refs/heads/main"


def tgz(path, version, healthy=True):
    with tarfile.open(path, "w:gz") as t:
        for name, text in {"VERSION": version, "health.py": f"import sys; sys.exit({0 if healthy else 1})"}.items():
            i = tarfile.TarInfo(name); i.size = len(text); t.addfile(i, io.BytesIO(text.encode()))


def release(version, healthy=True, signer="ci", repo="me/wallet", workflow=MAIN):
    d = ROOM / "releases" / version; d.mkdir(parents=True)
    tgz(d / "app.tgz", version, healthy)
    (d / "build.json").write_text(json.dumps({"digest": hashlib.sha256((d / "app.tgz").read_bytes()).hexdigest(), "repo": repo, "workflow": workflow, "commit": "c0ffee1"}))
    if signer:
        run("ssh-keygen", "-Y", "sign", "-f", ROOM / signer, "-n", "build", d / "build.json")
    return d


def deploy(d):
    r = run("bash", "deploy.sh", d)
    live = ROOM / "live/VERSION"
    return r.returncode == 0, live.read_text() if live.exists() else "nothing", (r.stderr or r.stdout).strip().split("\n")[-1][:110]


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


def refused(d, en, vi):
    went, live, said = deploy(d)
    ok(not went and live == "v1", en, vi, f"live is {live} · {said}")


went, live, said = deploy(release("v1"))
ok(went and live == "v1", "a release our main branch built goes live", "bản do nhánh main dựng ra thì được đưa lên", f"live is {live} · {said}")
d = release("v2-changed"); tgz(d / "app.tgz", "v2-changed by someone")
refused(d, "the file was swapped after signing", "file bị tráo sau khi ký")
refused(release("v3-unsigned", signer=None), "nobody signed it", "không ai ký")
refused(release("v4-stranger", signer="stranger"), "a stranger signed it", "người lạ ký")
refused(release("v5-other-repo", repo="me/playground"), "our service signed it, for another repository", "đúng dịch vụ của mình ký, nhưng cho kho code khác")
refused(release("v6-pull-request", workflow=".github/workflows/test.yml@refs/pull/7/merge"), "our service signed it, from somebody's pull request", "đúng dịch vụ của mình ký, nhưng từ pull request của ai đó")
refused(release("v7-sick", healthy=False), "properly signed but not healthy: the old version stays", "ký đúng nhưng không khoẻ: bản cũ vẫn chạy")
went, live, said = deploy(release("v8"))
ok(went and live == "v8", "after all that, the next good release still goes live", "sau tất cả, bản tốt kế tiếp vẫn lên được", f"live is {live} · {said}")
shutil.rmtree(ROOM)
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
