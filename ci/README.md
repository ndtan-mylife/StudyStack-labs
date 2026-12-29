# CI · A green tick you can believe

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`ci.yml` runs on every push and is always green. The checker plays it on five versions of a small repo: one healthy, four with something wrong. You change only `ci.yml`. No key, no cost.

1. Predict: a test fails. Which line of `ci.yml` hides it?
2. See it for real: `python ci/check.py` (the first run builds a small image).
3. **Task 1:** a broken calculation turns it red.
4. **Task 2:** a worse prompt turns it red. `grade.py` already knows how; read its first line. The floor is 80%.
5. **Task 3:** a key turns it red (`gitleaks git .`), even one that was deleted in a later commit. How much history does `actions/checkout` fetch by default?
6. **Task 4:** a library with a known hole turns it red (`pip-audit`).
7. **Task 5:** `deploy` runs only from `main`, only after `check`, and the job may only read the repo.

Then do it for real: make a repo of your own from the files in the `app` folder, put your `ci.yml` in `.github/workflows/`, push, and break something on a branch.

**Here as an architect?** Nothing to write. Run `python ci/check.py`, then `python ci/check.py solution`, and write down which of the four reds your client's team has today.

The checker plays the `run:` lines and the depth of the checkout; other `uses:` steps are skipped. "A healthy repo is red" because of `pip-audit`? A new hole was published: raise the version in `app/requirements.txt`. Stuck? See `solution.yml`.

---

# CI · Dấu tích xanh đáng tin

`ci.yml` chạy mỗi lần đẩy code và lúc nào cũng xanh. Máy chấm cho nó chạy trên năm bản của một repo nhỏ: một bản lành, bốn bản có chỗ hỏng. Bạn chỉ sửa `ci.yml`. Không cần khoá, không tốn tiền.

1. Đoán trước: một test hỏng. Dòng nào trong `ci.yml` đang che nó đi?
2. Xem thật: `python ci/check.py` (lần đầu phải dựng một máy nhỏ).
3. **Việc 1:** hỏng phép tính thì phải đỏ.
4. **Việc 2:** prompt tệ đi thì phải đỏ. `grade.py` đã biết làm, đọc dòng đầu của nó. Mức sàn là 80%.
5. **Việc 3:** lộ khoá thì phải đỏ (`gitleaks git .`), kể cả khoá đã xoá ở commit sau. Mặc định `actions/checkout` tải về bao nhiêu lịch sử?
6. **Việc 4:** thư viện có lỗ hổng đã biết thì phải đỏ (`pip-audit`).
7. **Việc 5:** `deploy` chỉ chạy từ `main`, chỉ sau `check`, và job chỉ được đọc repo.

Sau đó làm thật: tạo repo của bạn từ các file trong thư mục `app`, đặt `ci.yml` vào `.github/workflows/`, đẩy lên, rồi cố tình làm hỏng trên một nhánh.

**Bạn học Architect?** Không phải viết gì. Chạy hai lệnh ở phần tiếng Anh, rồi ghi ra đội của khách hôm nay đang có mấy trong bốn cái đỏ đó.

Máy chấm chạy các dòng `run:` và độ sâu của checkout, bỏ qua các bước `uses:` khác. Repo lành mà đỏ vì `pip-audit` nghĩa là vừa có lỗ hổng mới được công bố: nâng phiên bản trong `app/requirements.txt`. Bí thì xem `solution.yml`.
