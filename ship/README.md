# SHIP · Refuse a release nobody can vouch for

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ndtan-mylife/StudyStack-labs?quickstart=1)

`deploy.sh` puts whatever it is given live. Someone who can write to the place where releases are stored can therefore run code on your server.

1. See it break: `python ship/check.py`. It builds eight releases, good and bad, and hands each to your script. No Docker, no network.
2. Read the top of `deploy.sh`: what a release folder holds, and who signs it.
3. Make it refuse, in this order:
   - the signature on `build.json` is missing or not from `ci@me` (`ssh-keygen -Y verify`)
   - `build.json` speaks of another repository or another workflow. Our build service signs for **all** our repositories, so a good signature alone proves little
   - the file is not the one the paper speaks of (compare the sha256)
   - the new version is not healthy: try `python3 health.py` in a folder **beside** the live one, and switch only when it passes
4. Check again until it says Passed.

**On the real GitHub** the same three questions are one command: `gh attestation verify app.tgz --repo me/wallet --signer-workflow me/wallet/.github/workflows/release.yml`. The build side is `actions/attest-build-provenance`, and no key is kept anywhere.

**Here as an architect?** Nothing to write. Run both versions, and for each refused release say who could have made it, and what they would have gained.

Stuck? See `solution.sh`.

---

# SHIP · Từ chối bản phát hành không ai đứng ra bảo đảm

`deploy.sh` được đưa gì thì đưa lên chạy cái đó. Vậy ai ghi được vào chỗ cất bản phát hành thì chạy được code trên máy chủ của bạn.

1. Xem nó hỏng: `python ship/check.py`. Nó dựng tám bản phát hành, tốt có xấu có, rồi đưa từng bản cho script của bạn. Không cần Docker, không cần mạng.
2. Đọc phần đầu `deploy.sh`: một thư mục phát hành có gì, và ai ký.
3. Làm cho nó từ chối, theo thứ tự này:
   - chữ ký trên `build.json` không có, hoặc không phải của `ci@me` (`ssh-keygen -Y verify`)
   - `build.json` nói về kho code khác hoặc quy trình khác. Dịch vụ dựng ký cho **mọi** kho của mình, nên chỉ có chữ ký đúng thì chưa nói lên nhiều
   - file không phải là file được nhắc trong giấy (so sha256)
   - bản mới không khoẻ: chạy thử `python3 health.py` trong một thư mục **bên cạnh** bản đang chạy, đạt rồi mới đổi
4. Kiểm lại tới khi hiện Đạt.

**Trên GitHub thật**, ba câu hỏi đó nằm trong một lệnh: `gh attestation verify app.tgz --repo me/wallet --signer-workflow me/wallet/.github/workflows/release.yml`. Phía dựng là `actions/attest-build-provenance`, và không phải giữ khoá nào cả.

**Bạn học Architect?** Không phải viết gì. Chạy cả hai bản, và với mỗi bản bị từ chối, nói xem ai làm ra được nó và họ được lợi gì.

Bí thì xem `solution.sh`.
