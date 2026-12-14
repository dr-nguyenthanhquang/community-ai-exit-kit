# Hướng dẫn Windows — CAIEK v0.1.2

Giữ nguyên v0.1.0, v0.1.1, local_runs cũ và Audit Package. Giải nén bản mới vào `D:\MOZILLA_2027\community-ai-exit-kit-v0.1.2`. Mở PowerShell tại thư mục mới, dùng Python 3.12.6 như trước. Tạo venv mới, không copy venv cũ. Không cần pip install, GPU, API key. Dùng ổ NTFS có hỗ trợ hard link.

```powershell
cd D:\MOZILLA_2027\community-ai-exit-kit-v0.1.2
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe --version
```

Lấy SHA-256 manifest từ tin nhắn bàn giao độc lập (không lấy từ cùng file đang kiểm tra) và gán `$pin`. Thực thi:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\verify_package.py --expected-manifest-sha256 $pin
.\.venv\Scripts\python.exe -B -X utf8 scripts\validate_candidate.py --out local_runs\windows_validation_01 --expected-manifest-sha256 $pin
$LASTEXITCODE
Get-Content local_runs\windows_validation_01\validation_summary.json
```

Kỳ vọng 57 test (35 adapted + 22 regression), có thể 56 PASS + 1 SKIP nếu test_31 không tạo được symlink; 0 FAIL. WSA 75%, task acceptance 4/4 (gồm 1 AI unavailable đúng kỳ vọng). 4 file tham chiếu khớp byte. Exit code 0. Nếu thất bại, giữ log, không sửa manifest; lần chạy lại dùng thư mục `_02`. Không cần `2>&1` vì runner thu stdout/stderr trực tiếp.

Sau khi kiểm toán và nếu muốn tạo bản xem trước local, không upload:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 scripts\stage_release.py --out ..\CAIEK_v0.1.2_review_preview --expected-manifest-sha256 $pin
```

Không bật GitHub Actions, không push hoặc công khai trước khi quyền sở hữu và release gate được duyệt. Gửi `validation_summary.json` và nếu có lỗi `unit_tests.txt`/`demo_stdout.txt`. v0.1.2 dùng lại bốn reference files nguyên byte từ v0.1.1; manifest package mới khác. Sau stage, kiểm tra độc lập: `python -B -X utf8 scripts/verify_package.py --root ..\CAIEK_v0.1.2_review_preview --expected-manifest-sha256 $pin --strict`. License đã được chấp thuận trong phạm vi quyền hợp pháp; chưa có phê duyệt đưa lên GitHub.
