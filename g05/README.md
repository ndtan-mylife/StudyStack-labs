# G05 · Dừng chờ duyệt, tắt máy vẫn chạy tiếp

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`app.py` là một agent chuyển tiền viết bằng LangGraph. Hiện nó chuyển ngay không hỏi ai, và quên sạch khi tắt.

1. Chạy thử: `python g05/app.py start T1 500000`. Tiền đi luôn.
2. **Việc 1:** đổi `InMemorySaver` thành `PostgresSaver`, để tiến độ nằm trong Postgres.
3. **Việc 2:** trong `approve`, gọi `interrupt(...)` để dừng và chờ người quyết định.
4. **Việc 3:** trong `transfer`, làm cho chạy lại cũng không chuyển hai lần (gợi ý: `ref` là khoá chính, dùng `ON CONFLICT`).
5. Kiểm tra: `python g05/check.py`. Nó chạy mỗi bước ở **một tiến trình riêng**, giống như máy vừa khởi động lại.

Bí thì xem `solution.py`. Không cần key AI.

---

# G05 · Wait for approval, survive a restart

`app.py` is a money-transfer agent built with LangGraph. Right now it transfers without asking and forgets everything when it stops.

1. Try it: `python g05/app.py start T1 500000`. The money goes straight out.
2. **Task 1:** replace `InMemorySaver` with `PostgresSaver` so progress lives in Postgres.
3. **Task 2:** in `approve`, call `interrupt(...)` to stop and wait for a person.
4. **Task 3:** in `transfer`, make a second run harmless (hint: `ref` is the primary key, use `ON CONFLICT`).
5. Check: `python g05/check.py`. Each step runs in **its own process**, as if the machine had just restarted.

Stuck? See `solution.py`. No AI key needed.
