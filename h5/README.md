# H5 · Break a real Kubernetes, calmly

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

One YAML file and a small, complete Kubernetes (k3s) in a container. The checker kills a copy, ships a broken version, then goes back. You change only `app.yaml`. No Kubernetes command to memorise.

1. Predict: one copy is running and it dies. How long do visitors get nothing? And if the new version never manages to start?
2. See it for real: `python h5/check.py`. It starts Kubernetes, checks, and switches it off again (one to three minutes, about 1 GB of downloads the first time).
3. **Task 1:** two copies (`replicas`).
4. **Task 2:** a `readinessProbe` that asks `/ready` on port 8000, so a copy gets visitors only once it can serve them. Version 2 is broken on purpose: visitors must never meet it.
5. **Task 3:** say what a copy needs (`resources`: `requests` for cpu and memory, `limits` for memory).
6. Read the last line the checker prints: a job asking for 4000 GB just waits, without an error. Who would notice in your company?

**Here as an architect?** This one is for you. Run the starter, then `python h5/check.py solution`, compare the visits answered, and find the three differences between `app.yaml` and `solution.yaml`.

It needs a container with full rights (`privileged`) for a moment, so use Codespaces if your company laptop forbids that. Stuck? See `solution.yaml`.

---

# H5 · Làm hỏng một Kubernetes thật, một cách bình tĩnh

Một file YAML và một Kubernetes nhỏ nhưng đầy đủ (k3s) chạy trong container. Máy chấm giết một bản, đưa một bản lỗi lên, rồi lùi về. Bạn chỉ sửa `app.yaml`. Không phải thuộc lệnh Kubernetes nào.

1. Đoán trước: chỉ có một bản đang chạy và nó chết thì người dùng mất dịch vụ bao lâu? Còn nếu bản mới không bao giờ bật nổi?
2. Xem thật: `python h5/check.py`. Nó bật Kubernetes, chấm, rồi tự tắt (một tới ba phút, lần đầu tải khoảng 1 GB).
3. **Việc 1:** hai bản (`replicas`).
4. **Việc 2:** `readinessProbe` hỏi `/ready` ở cổng 8000, để một bản chỉ nhận khách khi phục vụ được. Bản 2 bị lỗi có chủ ý: khách không bao giờ được gặp nó.
5. **Việc 3:** ghi mỗi bản cần gì (`resources`: `requests` cho cpu và memory, `limits` cho memory).
6. Đọc dòng cuối máy chấm in ra: việc đòi 4000 GB thì cứ đứng chờ, không báo lỗi. Ở công ty bạn, ai sẽ nhận ra?

**Bạn học Architect?** Bài này dành cho bạn. Chạy bản khởi đầu, rồi `python h5/check.py solution`, so số lượt được trả lời, và tìm ba chỗ khác nhau giữa `app.yaml` và `solution.yaml`.

Bài cần một container có toàn quyền (`privileged`) trong chốc lát, nên máy công ty cấm thì dùng Codespaces. Bí thì xem `solution.yaml`.
