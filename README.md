# StudyStack labs

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

Hai bài thực hành cần dịch vụ thật, không chạy được trong trình duyệt. *Two labs that need real services.*

| Lab | Làm gì / What you do | Bài học / Lesson |
|---|---|---|
| [g05](g05/README.md) | Agent dừng chờ duyệt, tắt máy rồi vẫn chạy tiếp (LangGraph + Postgres) / An agent that waits for approval and survives a restart | G05 |
| [o03](o03/README.md) | App vẫn sống khi Redis chậm hoặc chết (Redis + Toxiproxy + k6) / An app that survives a slow or dead Redis | O03 |

**Codespaces**: mở repo, chọn *Code → Codespaces → Create*. Mọi thứ tự cài. Xong việc nhớ **Stop codespace** để khỏi tốn giờ miễn phí.
*Open the repo, choose Code → Codespaces → Create. Everything installs itself. Stop the codespace when done to save your free hours.*

**Máy của bạn / Your own machine** (Docker + Python 3.12):

```bash
docker compose up -d --wait
pip install -r requirements.txt
```

Dọn sạch / Clean up: `docker compose down -v`
