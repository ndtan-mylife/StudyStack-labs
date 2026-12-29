"""Grades lab R01 on a real Postgres with real embeddings. python r01/check.py [solution]. The first run downloads a model (up to 220 MB)."""
import importlib
import os
import sys
from pathlib import Path

import psycopg

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
app, fails = importlib.import_module("solution" if "solution" in sys.argv else "app"), 0
HOST = os.environ.get("LAB_PG", "127.0.0.1:55499")
PATH = "?options=-csearch_path%3Dr01,public"


def connect(who="postgres"):
    return psycopg.connect(f"postgresql://{who}:dev@{HOST}/lab{PATH}", autocommit=True, connect_timeout=5)


def table(name):
    return [line.split("\t") for line in (HERE / name).read_text(encoding="utf-8").splitlines() if line]


def ok(cond, en, vi, seen):
    global fails
    fails += not cond
    print("✓" if cond else "✗", f"{en} / {vi}\n    {seen}", flush=True)


try:
    owner = connect()
except psycopg.OperationalError:
    sys.exit("Postgres is not running, nothing was checked: docker compose up -d --wait postgres / Postgres chưa chạy, chưa chấm gì cả.")

A, QS = table("passages.tsv"), table("questions.tsv")
print("Reading the passages into Postgres... / Đang nạp tài liệu...", flush=True)
owner.execute((HERE / "schema.sql").read_text())
B = [(i.replace("a", "b"), "Ví Trăng. " + t) for i, t in A]  # another company with almost the same handbook
for tenant, rows in ((1, A), (2, B)):
    for (i, t), v in zip(rows, app.embed([t for _, t in rows])):
        owner.execute("INSERT INTO docs VALUES (%s, %s, %s, %s)", (i, tenant, t, str(v)))
# a third company with 20,000 passages, so that reading the whole table is no longer free
owner.execute("INSERT INTO docs SELECT 'c' || g, 3, 'passage ' || g, (SELECT array_agg(random() - 0.5) FROM generate_series(1, 384) WHERE g > 0)::vector FROM generate_series(1, 20000) g")
if app.SETUP.strip():
    owner.execute(app.SETUP)
owner.execute("ANALYZE docs")


def scans():
    return owner.execute("SELECT seq_scan FROM pg_stat_user_tables WHERE relid = 'r01.docs'::regclass").fetchone()[0]


before = scans()
with connect("r01_app") as conn:  # its counts reach the statistics when it signs out
    got = [app.search(conn, 1, q) for _, q in QS]
    other = [app.search(conn, 2, q) for _, q in QS[:10]]
    big = app.search(conn, 3, "passage")
whole = scans() - before

codes = [n for n, (_, q) in enumerate(QS) if any(c.isdigit() for c in q) and "-" in q]
words = [n for n in range(len(QS)) if n not in codes]
hit = [n for n in words if QS[n][0] in got[n]]
missed = next((QS[n][1] for n in words if n not in hit), "")
ok(len(hit) >= 0.7 * len(words), "questions in everyday Vietnamese: the right passage is among the 5 at least 70% of the time", "hỏi bằng tiếng Việt đời thường: ít nhất 70% có đoạn đúng trong 5 đoạn", f"{len(hit)} of {len(words)}" + (f"; missed, for example: {missed}" if missed else ""))
first = [n for n in codes if got[n][:1] == [QS[n][0]]]
ok(len(first) == len(codes), "a question with a code (E-204, BM-17): its passage comes first, every time", "câu có mã (E-204, BM-17): đoạn của mã đó luôn đứng đầu", f"{len(first)} of {len(codes)}")
leaks = sum(i[0] != "a" for r in got for i in r) + sum(i[0] != "b" for r in other for i in r)
full = all(len(r) == 5 for r in got + other) and len(big) == 5
ok(not leaks and full, "each company sees only its own passages, and still gets 5", "công ty nào chỉ thấy tài liệu của công ty đó, và vẫn đủ 5 đoạn", f"{leaks} passages of other companies, 5 each time: {full}")
with connect("r01_app") as conn:
    try:
        naked = conn.execute("SELECT count(*) FROM docs").fetchone()[0]
    except psycopg.Error as e:
        naked = 0 if "app.tenant" in str(e) or "invalid input" in str(e) else str(e)
ok(naked == 0, "someone forgets the WHERE: Postgres itself hands out nothing", "ai đó quên WHERE: chính Postgres không đưa ra dòng nào", f"rows handed out: {naked}")
ok(whole == 0, "no search reads the whole table of 20,080 passages", "không lần tìm nào phải đọc cả bảng 20.080 đoạn", f"{whole} searches read all of it")

print("\nPassed. / Đạt." if not fails else f"\n{fails} left. / Còn {fails} việc.")
sys.exit(bool(fails))
