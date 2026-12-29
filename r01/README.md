# R01 · Find the right passage in Vietnamese

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

A help desk for two companies on one Postgres: 80 real passages, 30 questions people would type, and 20,000 more passages so that speed matters. The embeddings are real and run on your machine. No AI key.

1. Measure first: `python r01/check.py` (the first run downloads a 70 MB model). Write the numbers down.
2. **Task 1:** change `MODEL`. Try all three and keep the one that **measures** best on these questions, not the one with the best name.
3. **Task 2:** fill `SETUP`: an index for each way of searching, then `ENABLE ROW LEVEL SECURITY` and a policy that reads `current_setting('app.tenant', true)`.
4. **Task 3:** in `search`, set `app.tenant` for this transaction only (`set_config(…, true)`), filter by company, and find codes such as `E-204` letter by letter: to a vector, E-204 and E-240 are nearly the same.
5. Check again until it says Passed.

**Think about it:** the model answer finds 18 of 24 everyday questions. That is enough to pass here and **not** enough for customers. Print the six it misses. Would a larger model help, a reranker, or a better-written passage?

**Here as an architect?** Nothing to write. Run both versions, then write three lines to the client: how often it finds the right passage today, what a customer sees when it does not, and what the next step costs.

Stuck? See `solution.py`.

---

# R01 · Tìm đúng đoạn bằng tiếng Việt

Bàn hỗ trợ của hai công ty trên cùng một Postgres: 80 đoạn thật, 30 câu hỏi như người ta hay gõ, thêm 20.000 đoạn nữa để tốc độ thành chuyện đáng lo. Embedding là thật và chạy trên máy bạn. Không cần key AI.

1. Đo trước: `python r01/check.py` (lần đầu tải một model 70 MB). Ghi các con số lại.
2. **Việc 1:** đổi `MODEL`. Thử cả ba và giữ cái **đo ra** tốt nhất trên các câu này, không phải cái có tên hay nhất.
3. **Việc 2:** điền `SETUP`: mỗi cách tìm một chỉ mục, rồi `ENABLE ROW LEVEL SECURITY` và một luật đọc `current_setting('app.tenant', true)`.
4. **Việc 3:** trong `search`, đặt `app.tenant` chỉ cho transaction này (`set_config(…, true)`), lọc theo công ty, và tìm các mã như `E-204` theo từng chữ: với vector thì E-204 và E-240 gần như một.
5. Kiểm lại tới khi hiện Đạt.

**Nghĩ thêm:** đáp án mẫu tìm đúng 18 trên 24 câu đời thường. Đủ qua bài này, **chưa** đủ cho khách hàng. In sáu câu bị sót ra xem. Cần model lớn hơn, một reranker, hay viết lại đoạn tài liệu?

**Bạn học Architect?** Không phải viết gì. Chạy cả hai bản, rồi viết ba dòng cho khách: hôm nay tìm đúng được bao nhiêu, lúc tìm trượt thì khách thấy gì, và bước tiếp theo tốn bao nhiêu.

Bí thì xem `solution.py`.
