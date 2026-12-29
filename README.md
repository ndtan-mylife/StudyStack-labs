# StudyStack labs

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

Four labs that need real services and cannot run in the browser. Each guide is in English, with a Vietnamese translation below it.

| Lab | What you do | Lesson |
|---|---|---|
| [g05](g05/README.md) | An agent that waits for approval and survives a restart (LangGraph + Postgres) | G05 |
| [o01](o01/README.md) | Nginx in front of two copies: streaming, sharing the work, one copy dying | O01 |
| [o03](o03/README.md) | An app that survives a slow or dead Redis (Redis + Toxiproxy + k6) | O03 |
| [o04](o04/README.md) | Terraform on a pretend AWS: a locked bucket, a queue for failures, a key outside the files | O04 |

`python <lab>/check.py` grades your work, `python <lab>/check.py solution` shows what passing looks like. Architects can do all four without writing code: see the note in each guide.

**Codespaces**: open the repo, choose *Code → Codespaces → Create*. Everything installs itself. **Stop the codespace** when you are done to save your free hours.

**Your own machine** (Docker + Python 3.12):

```bash
docker compose up -d --wait
pip install -r requirements.txt
```

Clean up: `docker compose down -v`

---

*Tiếng Việt:* bốn bài thực hành cần dịch vụ thật, không chạy được trong trình duyệt. Mở bằng Codespaces (*Code → Codespaces → Create*, xong việc nhớ **Stop codespace**) hoặc chạy hai lệnh ở trên bằng Docker trên máy bạn. Hướng dẫn tiếng Việt nằm ở cuối mỗi bài. Người học Architect làm được cả bốn bài mà không cần viết code.
