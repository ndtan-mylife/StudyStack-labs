# O03 · Keep the app alive when Redis is slow or dead

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`app.py` returns a wallet balance: it asks Redis first, then falls back on a slower database (30 ms). Toxiproxy sits between the app and Redis so you can break things on purpose.

1. Predict: if Redis gets 2 seconds slower, how slow is the app? If Redis dies, what do users see?
2. See it for real: `python o03/check.py`.
3. **Task 1:** put a short timeout on every Redis call.
4. **Task 2:** when Redis fails, read the database instead of returning an error.
5. **Task 3:** after 3 failures in a row, **open the circuit**: skip Redis for 2 seconds, then try again. The checker counts how often you still try Redis, so a very short timeout alone does not pass.
6. Run `python o03/check.py` until it passes.

Load test with k6 (start the app first: `uvicorn app:app --app-dir o03 --port 8000`):

```bash
docker run --rm -i --network host grafana/k6 run - < o03/load.js
```

**Here as an architect?** Nothing to write. Write your guess for step 1, run `python o03/check.py`, then `python o03/check.py solution`, and put both sets of numbers next to your guess.

On Mac or Windows, turn on *host networking* in Docker Desktop. Stuck? See `solution.py`.

---

# O03 · App vẫn sống khi Redis chậm hoặc chết

`app.py` trả số dư ví: hỏi Redis trước, không có thì đọc database (chậm hơn, 30 ms). Toxiproxy đứng giữa app và Redis để ta cố ý làm hỏng.

1. Đoán trước: Redis chậm thêm 2 giây thì app chậm bao nhiêu? Redis chết thì người dùng thấy gì?
2. Xem thật: `python o03/check.py`.
3. **Việc 1:** đặt timeout ngắn cho mọi lời gọi Redis.
4. **Việc 2:** Redis lỗi thì đọc thẳng database, không trả lỗi cho người dùng.
5. **Việc 3:** lỗi liên tiếp 3 lần thì **ngắt mạch**: bỏ qua Redis trong 2 giây, rồi mới thử lại. Máy chấm đếm số lần app còn gọi Redis, nên chỉ đặt timeout thật ngắn là không đạt.
6. Chạy lại `python o03/check.py` tới khi đạt.

**Bạn học Architect?** Không phải viết gì. Ghi điều bạn đoán ở bước 1, chạy `python o03/check.py`, rồi `python o03/check.py solution`, và đặt hai bộ số cạnh điều đã đoán.

Đo tải bằng k6: dùng lệnh ở phần tiếng Anh (mở app trước). Trên máy Mac/Windows bật *host networking* trong Docker Desktop. Bí thì xem `solution.py`.
