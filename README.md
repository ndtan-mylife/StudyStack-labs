# StudyStack labs

[![labs](https://github.com/ndtan-mylife/StudyStack-labs/actions/workflows/labs.yml/badge.svg)](https://github.com/ndtan-mylife/StudyStack-labs/actions/workflows/labs.yml)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

Eleven labs that need real services and cannot run in the browser. Each guide is in English, with a Vietnamese translation below it.

| Lab | What you do | Lesson |
|---|---|---|
| [u01](u01/README.md) | A chat screen people can trust with money: streaming, Stop, approval (React + TypeScript + a real browser) | U01 |
| [b03](b03/README.md) | Move money while twenty people press at once and the power goes out (Postgres) | B03 |
| [r01](r01/README.md) | Find the right passage in Vietnamese: three real embedding models, two companies, 20,000 passages (pgvector) | R01 |
| [g05](g05/README.md) | An agent that waits for approval and survives a restart (LangGraph + Postgres) | G05 |
| [o01](o01/README.md) | Nginx in front of two copies: streaming, sharing the work, one copy dying | O01 |
| [ci](ci/README.md) | A CI job that really turns red: broken code, worse prompt, leaked key, library with a hole | O01 |
| [ship](ship/README.md) | A deploy step that refuses changed, unsigned and foreign releases (signatures, sha256) | O01 |
| [o02](o02/README.md) | Find the faulty step from the traces (OpenTelemetry + Jaeger) | O02 |
| [o03](o03/README.md) | An app that survives a slow or dead Redis (Redis + Toxiproxy + k6) | O03 |
| [o04](o04/README.md) | Terraform on a pretend AWS: a locked bucket, a queue for failures, a key outside the files | O04 |
| [h5](h5/README.md) | A real, small Kubernetes: a copy dies, a broken version ships (k3s) | H5 |

`python <lab>/check.py` grades your work, `python <lab>/check.py solution` shows what passing looks like. Architects can do all eleven without writing code: see the note in each guide.

**Codespaces**: open the repo, choose *Code → Codespaces → Create*. Everything installs itself. **Stop the codespace** when you are done to save your free hours.

**Your own machine** (Docker + Python 3.12):

```bash
docker compose up -d --wait
pip install -r requirements.txt
```

Clean up: `docker compose down -v`

---

*Tiếng Việt:* mười một bài thực hành cần dịch vụ thật, không chạy được trong trình duyệt. Mở bằng Codespaces (*Code → Codespaces → Create*, xong việc nhớ **Stop codespace**) hoặc chạy hai lệnh ở trên bằng Docker trên máy bạn. Hướng dẫn tiếng Việt nằm ở cuối mỗi bài. Người học Architect làm được cả mười một bài mà không cần viết code.
