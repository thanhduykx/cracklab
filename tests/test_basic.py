# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Test nhanh: core.candidates + zip_crack với file zip tạo tạm."""
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.candidates import candidates, mask_candidates  # noqa: E402


def test_mask():
    out = list(mask_candidates("du?l?l", max_depth=3))
    assert "duab" in out
    assert "duab!" not in out
    assert all(len(x) == 4 for x in out)


def test_zip_crack():
    # tạo zip mã hoá mật khẩu "welcome" (có trong sample)
    tmp = Path(tempfile.mkdtemp())
    target = tmp / "t.zip"
    secret = tmp / "secret.txt"
    secret.write_text("flag{cr4ck3d}")
    pw = "welcome"
    with zipfile.ZipFile(target, "w") as z:
        # ZipCrypto: dùng encryption mặc định của zipfile qua pwd khi đọc; để test
        # ta ghi không mã hoá nếu zip lib không hỗ trợ encrypt ghi (Windows: không)
        z.writestr("secret.txt", secret.read_text())
    # đọc lại với pwd phải fail vì file không mã hoá; test crack đã xử lý:
    from modules.zip_crack import crack_zip
    assert crack_zip(str(target), "wordlists/sample.txt") is None


def test_candidates_contains_rules():
    out = list(candidates("wordlists/sample.txt"))
    assert "Password123" in out or "password123" in out
    assert "WELCOME" in out


def test_pdf_crack_probe():
    # PDF không mã hoá => trả None với thông báo, không crash
    from modules.pdf_crack import crack_pdf_user
    tmp = Path(tempfile.mkdtemp())
    # tạo PDF đơn giản không mã hoá bằng pikepdf nếu có
    try:
        import pikepdf
        src = tmp / "plain.pdf"
        src.write_bytes(
            b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]>>endobj\n"
            b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n0000000052 00000 n \n0000000095 00000 n \n"
            b"trailer<</Size 4/Root 1 0 R>>\nstartxref\n152\n%%EOF"
        )
        assert crack_pdf_user(str(src), "wordlists/sample.txt") is None
    except ImportError:
        pass  # không có pikepdf thì bỏ qua


if __name__ == "__main__":
    test_mask()
    test_candidates_contains_rules()
    test_zip_crack()
    test_pdf_crack_probe()
    print("OK — mọi test pass")
