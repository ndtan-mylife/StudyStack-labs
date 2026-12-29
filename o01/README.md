# O01 · Nginx in front of two copies of your app

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`api.py` is a small app running as two copies, `api1` and `api2`. Visitors reach it through Nginx, and `nginx.conf` has four problems. You edit only `nginx.conf`.

1. Predict: the app sends five pieces of text over 2 seconds. When does the reader see the first one?
2. See it for real: `python o01/check.py`. It loads your file into Nginx and measures.
3. **Task 1:** give `/stream` its own `location` so the text arrives piece by piece (hint: `proxy_buffering`).
4. **Task 2:** use both copies. When one dies, move on to the other within a second (hint: `proxy_connect_timeout`).
5. **Task 3:** send the visitor's real address in `X-Real-IP`, so nobody can make one up (hint: `$remote_addr`).
6. Run `python o01/check.py` until it passes.

Watch the stream yourself, after a check has loaded your file: `curl -N http://127.0.0.1:58080/stream`.

**Here as an architect?** Nothing to write. Run `python o01/check.py`, then `python o01/check.py solution`, and note for your design what visitors saw when one copy died.

Stuck? See `solution.conf`. Not covered here: HTTPS certificates and shipping a new version.

---

# O01 · Nginx đứng trước hai bản của app

`api.py` là một app nhỏ chạy thành hai bản, `api1` và `api2`. Người dùng đi qua Nginx, và `nginx.conf` đang có bốn chỗ hỏng. Bạn chỉ sửa `nginx.conf`.

1. Đoán trước: app gửi năm mảnh chữ trong 2 giây. Người đọc thấy mảnh đầu tiên lúc nào?
2. Xem thật: `python o01/check.py`. Nó nạp file của bạn vào Nginx rồi đo.
3. **Việc 1:** cho `/stream` một `location` riêng để chữ chảy ra từng mảnh (gợi ý: `proxy_buffering`).
4. **Việc 2:** dùng cả hai bản. Một bản chết thì chuyển sang bản kia trong vòng một giây (gợi ý: `proxy_connect_timeout`).
5. **Việc 3:** gửi địa chỉ thật của người gọi trong `X-Real-IP`, để không ai bịa được (gợi ý: `$remote_addr`).
6. Chạy lại `python o01/check.py` tới khi đạt.

Muốn tự nhìn chữ chảy, sau khi đã chấm một lần: `curl -N http://127.0.0.1:58080/stream`.

**Bạn học Architect?** Không phải viết gì. Chạy `python o01/check.py`, rồi `python o01/check.py solution`, và ghi vào bản thiết kế: lúc một bản chết, người dùng thấy gì.

Bí thì xem `solution.conf`. Phòng này chưa có: chứng chỉ HTTPS và việc đưa bản mới lên.
