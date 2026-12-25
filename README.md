# StudyStack labs

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

Two labs that need real services and cannot run in the browser. Each guide is in English, with a Vietnamese translation below it.

| Lab | What you do | Lesson |
|---|---|---|
| [g05](g05/README.md) | An agent that waits for approval and survives a restart (LangGraph + Postgres) | G05 |
| [o03](o03/README.md) | An app that survives a slow or dead Redis (Redis + Toxiproxy + k6) | O03 |

**Codespaces**: open the repo, choose *Code → Codespaces → Create*. Everything installs itself. **Stop the codespace** when you are done to save your free hours.

**Your own machine** (Docker + Python 3.12):

```bash
docker compose up -d --wait
pip install -r requirements.txt
```

Clean up: `docker compose down -v`

---

*Tiếng Việt:* hai bài thực hành cần dịch vụ thật, không chạy được trong trình duyệt. Mở bằng Codespaces (*Code → Codespaces → Create*, xong việc nhớ **Stop codespace**) hoặc chạy hai lệnh ở trên bằng Docker trên máy bạn. Hướng dẫn tiếng Việt nằm ở cuối mỗi bài.
