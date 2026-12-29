# O02 · Find the faulty step from the traces

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

A document assistant gave a wrong answer yesterday. It has three steps: search, rerank, generate. Which one failed? Right now nobody can tell. You add traces with OpenTelemetry, then play detective in Jaeger. The model is a stand-in: no key, no cost.

1. Predict: read the four answers printed by `python o02/app.py`. Which step would you blame for each wrong one?
2. See it for real: `python o02/check.py`.
3. **Task 1:** one trace per question: a span `answer` (with `question.id`), and inside it `search`, `rerank`, `generate`.
4. **Task 2:** write on each step what it gave back (`docs`), and on `generate` the tokens (`gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`). When the model call fails, that span alone is marked as failed.
5. **Task 3:** no e-mail address may reach the traces. More people read traces than read the database. You still want to know two questions came from the same person.
6. **Task 4:** run `python o02/app.py`, open http://127.0.0.1:56686 (in Codespaces: the *Ports* tab), choose the service `lab-o02`, and write the faulty step in `findings.txt`. Do not peek into `steps.py`.

**Here as an architect?** Nothing to write. Run `python o02/solution.py`, open Jaeger, and do Task 4 in `findings.txt`. Then answer: who in your client's company may see these traces?

Stuck? See `solution.py`.

---

# O02 · Tìm bước gây lỗi từ trace

Hôm qua trợ lý tài liệu trả lời sai. Nó có ba bước: tìm, xếp hạng lại, viết câu trả lời. Bước nào hỏng? Lúc này không ai biết. Bạn thêm trace bằng OpenTelemetry, rồi làm thám tử trong Jaeger. Model là đồ giả: không cần khoá, không tốn tiền.

1. Đoán trước: đọc bốn câu trả lời khi chạy `python o02/app.py`. Mỗi câu sai, bạn nghi bước nào?
2. Xem thật: `python o02/check.py`.
3. **Việc 1:** mỗi câu hỏi một trace: span `answer` (có `question.id`), bên trong là `search`, `rerank`, `generate`.
4. **Việc 2:** ghi trên mỗi bước nó trả ra gì (`docs`), và trên `generate` số token (`gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`). Model lỗi thì chỉ riêng span đó bị đánh dấu lỗi.
5. **Việc 3:** không địa chỉ email nào được lọt vào trace. Người đọc trace đông hơn người đọc database. Nhưng bạn vẫn muốn biết hai câu hỏi là của cùng một người.
6. **Việc 4:** chạy `python o02/app.py`, mở http://127.0.0.1:56686 (trên Codespaces: thẻ *Ports*), chọn dịch vụ `lab-o02`, ghi bước gây lỗi vào `findings.txt`. Đừng nhìn trước `steps.py`.

**Bạn học Architect?** Không phải viết code. Chạy `python o02/solution.py`, mở Jaeger và làm Việc 4. Rồi trả lời: ở công ty khách, ai được xem những trace này?

Bí thì xem `solution.py`.
