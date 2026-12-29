# U01 · A chat screen people can trust with money

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

A React and TypeScript chat for a bank assistant. The server is a stand-in: no key, no cost, the same answer every time. It can stream slowly, be busy, and send money.

1. Predict: you press Stop halfway. Does the server stop writing, or only the screen?
2. See it for real: `python u01/check.py`. The first run builds a small image with a browser.
3. **Task 1:** show the words while they arrive. Read the stream piece by piece in `src/api.ts`; a line can be cut in two between pieces.
4. **Task 2:** a **Stop** button that also stops the server. A model that keeps writing keeps costing.
5. **Task 3:** when the server is busy (503), say so in an element with `role="alert"`, with a **Try again** button.
6. **Task 4:** before money moves, show a box (`role="dialog"`) with the amount and the name, and an **Approve** button. A double click must send **once**.
7. The last check renames a field in the backend's types: your code must stop compiling. It passes at the start; keep it that way (no `any`).

Look at it yourself: `docker compose run --rm --service-ports web sh -c "npm install && npm run dev"`, then open http://127.0.0.1:55173 (in Codespaces: the *Ports* tab). To see the finished one, add `-e SRC=solution` after `--rm`.

**Here as an architect?** Nothing to write. Open the starter and the solution as above, ask each to send money, double-click, and write down which behaviours you would put in the requirements.

Stuck? See `solution/`.

---

# U01 · Màn hình chat mà người ta dám giao tiền

Một khung chat React và TypeScript cho trợ lý ngân hàng. Máy chủ là đồ giả: không cần khoá, không tốn tiền, lần nào cũng trả lời như nhau. Nó biết trả lời từng chữ, biết bận, và biết chuyển tiền.

1. Đoán trước: bấm Stop giữa chừng thì máy chủ có dừng viết không, hay chỉ màn hình dừng?
2. Xem thật: `python u01/check.py`. Lần đầu phải dựng một máy nhỏ có trình duyệt.
3. **Việc 1:** hiện chữ ngay khi nó tới. Đọc luồng từng mẩu trong `src/api.ts`; một dòng có thể bị cắt đôi giữa hai mẩu.
4. **Việc 2:** nút **Stop** làm máy chủ dừng thật. Model còn viết thì còn tốn tiền.
5. **Việc 3:** máy chủ bận (503) thì nói rõ trong một phần tử có `role="alert"`, kèm nút **Try again**.
6. **Việc 4:** trước khi chuyển tiền, hiện hộp (`role="dialog"`) ghi số tiền và tên người nhận, có nút **Approve**. Bấm đúp cũng chỉ gửi **một lần**.
7. Mục chấm cuối đổi tên một trường trong kiểu dữ liệu của backend: code của bạn phải báo lỗi khi build. Lúc đầu nó đã đạt, hãy giữ như vậy (đừng dùng `any`).

Tự mở xem: dùng lệnh ở phần tiếng Anh rồi vào http://127.0.0.1:55173 (trên Codespaces: thẻ *Ports*).

**Bạn học Architect?** Không phải viết gì. Mở bản khởi đầu và bản lời giải, yêu cầu chuyển tiền, bấm đúp, rồi ghi ra hành vi nào bạn sẽ đưa vào yêu cầu.

Bí thì xem `solution/`.
