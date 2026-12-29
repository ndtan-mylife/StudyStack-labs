# G05 · Wait for approval, survive a restart

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`app.py` is a money-transfer agent built with LangGraph. Right now it transfers without asking and forgets everything when it stops.

1. Try it: `python g05/app.py start T1 500000`. The money goes straight out.
2. **Task 1:** replace `InMemorySaver` with `PostgresSaver` so progress lives in Postgres.
3. **Task 2:** in `approve`, call `interrupt(...)` to stop and wait for a person. Only a clear `yes` moves money.
4. **Task 3:** in `transfer`, make a second run harmless (hint: `ref` is the primary key, use `ON CONFLICT`).
5. Check: `python g05/check.py`. Each step runs in **its own process**, as if the machine had just restarted.

**Here as an architect?** Nothing to write. Run `python g05/check.py`, then `python g05/check.py solution`, and for each line say what the client would lose if it failed.

Stuck? See `solution.py`. No AI key needed.

---

# G05 · Dừng chờ duyệt, tắt máy vẫn chạy tiếp

`app.py` là một agent chuyển tiền viết bằng LangGraph. Hiện nó chuyển ngay không hỏi ai, và quên sạch khi tắt.

1. Chạy thử: `python g05/app.py start T1 500000`. Tiền đi luôn.
2. **Việc 1:** đổi `InMemorySaver` thành `PostgresSaver`, để tiến độ nằm trong Postgres.
3. **Việc 2:** trong `approve`, gọi `interrupt(...)` để dừng và chờ người quyết định. Chỉ `yes` rõ ràng mới được chuyển tiền.
4. **Việc 3:** trong `transfer`, làm cho chạy lại cũng không chuyển hai lần (gợi ý: `ref` là khoá chính, dùng `ON CONFLICT`).
5. Kiểm tra: `python g05/check.py`. Nó chạy mỗi bước ở **một tiến trình riêng**, giống như máy vừa khởi động lại.

**Bạn học Architect?** Không phải viết gì. Chạy `python g05/check.py`, rồi `python g05/check.py solution`, và với mỗi dòng nói xem nếu trượt thì khách hàng mất gì.

Bí thì xem `solution.py`. Không cần key AI.
