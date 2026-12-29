"""Grades lab O04: builds your files on a pretend AWS, looks at what was really made, then changes something by hand. python o04/check.py [solution]"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

HERE, CLOUD, fails = Path(__file__).parent, "http://127.0.0.1:55000", 0
SRC, WORK, KEY = HERE / "solution" if "solution" in sys.argv else HERE, HERE / ".grade", f"key-{uuid.uuid4().hex}"
FLAGS = {"block_public_acls", "block_public_policy", "ignore_public_acls", "restrict_public_buckets"}


def dc(*a):
    return subprocess.run(["docker", "compose", *a], cwd=HERE.parent, capture_output=True, text=True, env={**os.environ, "TF_VAR_llm_key": KEY})


def tf(*a):
    return dc("run", "--rm", "-T", "terraform", "-chdir=.grade", *a)


def need(p, what):
    if p.returncode:
        sys.exit(f"{what} failed, nothing more was checked. / Bước này lỗi, chưa chấm tiếp.\n{(p.stderr or p.stdout)[-1500:]}")
    return p.stdout


def made():
    """What exists now, as {kind: [attributes]}, read back from the cloud and not from your files."""
    need(tf("apply", "-refresh-only", "-auto-approve", "-input=false", "-no-color"), "terraform refresh")
    out = {}
    for r in json.loads(need(tf("show", "-json"), "terraform show")).get("values", {}).get("root_module", {}).get("resources", []):
        out.setdefault(r["type"], []).append(r["values"])
    return out


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


need(dc("up", "-d", "--wait", "cloud"), "docker compose up")
urllib.request.urlopen(urllib.request.Request(CLOUD + "/moto-api/reset", method="POST"), timeout=30)  # an empty account every time
# a copy with its own state, so grading never touches the state of your own runs
WORK.mkdir(exist_ok=True)
for f in WORK.glob("*.tf*"):
    f.unlink()
for f in SRC.glob("*.tf"):
    shutil.copy(f, WORK)
print("Downloading the AWS plugin the first time takes a few minutes. / Lần đầu tải plugin AWS mất vài phút.", flush=True)
need(tf("init", "-input=false", "-no-color"), "terraform init")
need(tf("apply", "-auto-approve", "-input=false", "-no-color"), "terraform apply")
R = made()

shut = [b for b in R.get("aws_s3_bucket_public_access_block", []) if b["bucket"] == "mi-receipts" and all(b[f] for f in FLAGS)]
ok(shut, "the bucket cannot become public", "kho ảnh không thể bị mở ra ngoài", "all four locks are on" if shut else "at least one of the four locks is missing")

Q = {q["name"]: q for q in R.get("aws_sqs_queue", [])}
rule = json.loads(Q.get("mi-ocr", {}).get("redrive_policy") or "{}")
spare = next((n for n, q in Q.items() if n != "mi-ocr" and q["arn"] == rule.get("deadLetterTargetArn")), None)
ok(spare and int(rule["maxReceiveCount"]) == 5, "after 5 failures a receipt moves to a second queue", "hỏng 5 lần thì hoá đơn sang hàng đợi thứ hai", f"mi-ocr → {spare} after {rule.get('maxReceiveCount')}")

stored = [v["secret_string"] for v in R.get("aws_secretsmanager_secret_version", [])]
text = "".join(f.read_text() for f in WORK.glob("*.tf"))
ok(stored == [KEY] and "sk-" not in text and "sensitive" in text, "the key comes from outside the files", "khoá đưa từ ngoài vào, không nằm trong file", "the cloud holds the key given at run time" if stored == [KEY] else "the cloud holds a key written in the files")



def lock_plan():
    """What Terraform wants to do to the lock now. Only the lock: the pretend cloud writes the queue rule with extra spaces, so the queue always looks changed."""
    need(tf("plan", "-out=p", "-input=false", "-no-color"), "terraform plan")
    todo = {a for r in json.loads(need(tf("show", "-json", "p"), "terraform show")).get("resource_changes", []) if r["type"] == "aws_s3_bucket_public_access_block" for a in r["change"]["actions"]}
    return "+".join(sorted(todo - {"no-op"})) or "nothing"


if shut:  # someone opens the bucket by hand at midnight
    before = lock_plan()
    urllib.request.urlopen(urllib.request.Request(CLOUD + "/mi-receipts?publicAccessBlock", method="DELETE", headers={"Authorization": "AWS4-HMAC-SHA256 Credential=test/20260101/ap-southeast-1/s3/aws4_request"}), timeout=30)
    noticed = lock_plan()
    need(tf("apply", "-auto-approve", "-input=false", "-no-color"), "terraform apply")
    after = lock_plan()
    ok(before == after == "nothing" and noticed != "nothing", "a change made by hand is noticed and put back", "ai sửa tay thì bị phát hiện và trả về như cũ", f"the plan for the lock: {before} → someone removes it → {noticed} → apply → {after}")
else:
    ok(False, "a change made by hand is noticed and put back", "ai sửa tay thì bị phát hiện và trả về như cũ", "needs task 1 first: there is no lock to remove yet")
print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
