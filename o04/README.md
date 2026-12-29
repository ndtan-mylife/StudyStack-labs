# O04 · Build cloud resources from a file

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`main.tf` describes a place for receipt photos, a queue and a secret key. It works, and it is unsafe in three ways. Terraform here is the real one. The cloud is **pretend** (moto), so you need no account and pay nothing.

1. Read `main.tf`. Predict: which three things would a reviewer refuse?
2. See it for real: `python o04/check.py`. The first run downloads the AWS plugin.
3. **Task 1:** lock the bucket so it can never become public (hint: `aws_s3_bucket_public_access_block`, four settings).
4. **Task 2:** after 5 failures, move a receipt to a second queue (hint: `redrive_policy`).
5. **Task 3:** take the key from a variable marked `sensitive`. The checker supplies the value.
6. Run `python o04/check.py` until it passes. At the end it removes your lock by hand, as a tired colleague might, and Terraform has to notice.

Run Terraform yourself:

```bash
export TF_VAR_llm_key=anything
docker compose run --rm terraform init
docker compose run --rm terraform plan
```

What the pretend cloud does not show: it does not enforce access rights, quotas or cost, and `plan` always reports a change of spaces in the queue rule. A real AWS account does not behave that way.

**Here as an architect?** Nothing to write. Read `main.tf` as if a team sent it for review and list what you would refuse. Then compare with `solution/main.tf`, and run `python o04/check.py solution`.

Stuck? See `solution/main.tf`.

---

# O04 · Dựng tài nguyên đám mây từ một file

`main.tf` mô tả một kho ảnh hoá đơn, một hàng đợi và một khoá bí mật. Nó chạy được, nhưng có ba chỗ không an toàn. Terraform ở đây là bản thật. Đám mây là **đồ giả** (moto), nên không cần tài khoản và không mất tiền.

1. Đọc `main.tf`. Đoán trước: người soát sẽ không cho qua ba chỗ nào?
2. Xem thật: `python o04/check.py`. Lần đầu phải tải plugin AWS.
3. **Việc 1:** khoá kho ảnh để không bao giờ bị mở ra ngoài (gợi ý: `aws_s3_bucket_public_access_block`, bốn mục).
4. **Việc 2:** hỏng 5 lần thì chuyển hoá đơn sang hàng đợi thứ hai (gợi ý: `redrive_policy`).
5. **Việc 3:** lấy khoá từ một biến có đánh dấu `sensitive`. Máy chấm sẽ đưa giá trị vào.
6. Chạy lại `python o04/check.py` tới khi đạt. Cuối cùng nó tự tay gỡ khoá của bạn, như một đồng nghiệp mệt mỏi có thể làm, và Terraform phải nhận ra.

Muốn tự chạy Terraform: dùng ba lệnh ở phần tiếng Anh.

Đám mây giả không cho thấy: nó không kiểm quyền, hạn mức hay chi phí, và `plan` luôn báo đổi dấu cách trong luật của hàng đợi. Tài khoản AWS thật không như vậy.

**Bạn học Architect?** Không phải viết gì. Đọc `main.tf` như một đội gửi cho bạn soát, ghi ra những chỗ bạn không cho qua. Sau đó so với `solution/main.tf` và chạy `python o04/check.py solution`.

Bí thì xem `solution/main.tf`.
