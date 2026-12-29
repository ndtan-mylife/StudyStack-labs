# B03 · Move money while twenty people press at once

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`app.py` moves money between accounts on a real Postgres. Alone it looks fine. With a crowd it loses money, and after a power cut the books no longer add up.

1. See it break: `python b03/check.py`. Read the numbers under each line before you change anything.
2. Read `schema.sql`: accounts, the ledger, and the requests already handled.
3. Fix `transfer` one line of the report at a time. All of it goes inside one `with conn.transaction():`.
   - Money: let the `UPDATE` itself check the balance, instead of reading first and writing later.
   - Two ledger lines per transfer: minus for one account, plus for the other.
   - The same key again: `INSERT … ON CONFLICT DO NOTHING` into `requests` **first**. A twin waits there until the first one is done.
   - Everyone in both directions: lock both accounts in one statement, always the lower number first.
   - Refuse what must be refused: not their account, no such receiver, a negative amount, an old key with another amount.
4. Check again until it says Passed. The grader really kills your process after each SQL statement, then presses the button again.

**Here as an architect?** Nothing to write. Run `python b03/check.py`, then `python b03/check.py solution`. For each line, write one sentence: what would the customer call to complain about?

Stuck? See `solution.py`. No AI key needed.

---

# B03 · Chuyển tiền khi hai mươi người cùng bấm

`app.py` chuyển tiền giữa các tài khoản trên Postgres thật. Một mình thì trông ổn. Đông người thì mất tiền, mất điện một lần là sổ không còn khớp.

1. Xem nó hỏng: `python b03/check.py`. Đọc các con số dưới mỗi dòng trước khi sửa.
2. Đọc `schema.sql`: tài khoản, sổ cái, và các yêu cầu đã xử lý.
3. Sửa `transfer` lần lượt theo từng dòng báo cáo. Tất cả nằm trong một `with conn.transaction():`.
   - Tiền: để chính câu `UPDATE` kiểm số dư, đừng đọc trước rồi ghi sau.
   - Mỗi lần chuyển có hai dòng sổ cái: trừ bên này, cộng bên kia.
   - Gửi lại cùng khoá: việc **đầu tiên** là `INSERT … ON CONFLICT DO NOTHING` vào `requests`. Yêu cầu sinh đôi sẽ đứng chờ ở đó tới khi cái đầu xong.
   - Mọi người chuyển đủ chiều: khoá cả hai tài khoản trong một câu, luôn số nhỏ trước.
   - Từ chối điều phải từ chối: không phải ví của họ, người nhận không tồn tại, số tiền âm, khoá cũ mà số tiền khác.
4. Kiểm lại tới khi hiện Đạt. Máy chấm tắt hẳn tiến trình của bạn sau từng câu SQL, rồi bấm lại.

**Bạn học Architect?** Không phải viết gì. Chạy `python b03/check.py`, rồi `python b03/check.py solution`. Với mỗi dòng, viết một câu: khách sẽ gọi tới phàn nàn điều gì?

Bí thì xem `solution.py`. Không cần key AI.
