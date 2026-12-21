# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Gỡ owner password (khóa quyền sửa/in) của PDF.

Chỉ hoạt động khi PDF không mã hoá "user password" (mật khẩu mở file) —
nếu mở file cần mật khẩu thì phải cung cấp qua --user.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.report import write_report  # noqa: E402


def unlock_pdf(src: str, dst: str, user_pw: str | None = None) -> bool:
    try:
        import pikepdf
    except ImportError:
        print("Cần pikepdf: pip install pikepdf")
        return False

    p = Path(src)
    if not p.is_file():
        raise FileNotFoundError(f"Không thấy PDF: {p}")
    try:
        with pikepdf.open(p, password=user_pw or "") as pdf:
            # bỏ mọi mã hoá khi save lại
            pdf.save(dst, encryption=False)
        return True
    except pikepdf.PasswordError:
        print("PDF cần user password để mở — dùng --user <matkhau>")
        return False


def main() -> None:
    ap = argparse.ArgumentParser(description="CrackLab — PDF unlock")
    ap.add_argument("pdf", help="file PDF bị khóa")
    ap.add_argument("--out", default=None, help="file output (mặc định: <tên>_unlocked.pdf)")
    ap.add_argument("--user", default=None, help="user password nếu PDF cần để mở")
    args = ap.parse_args()

    out = args.out or str(Path(args.pdf).with_suffix("")) + "_unlocked.pdf"
    ok = unlock_pdf(args.pdf, out, user_pw=args.user)
    lines = [f"- File: `{args.pdf}`", f"- Output: `{out}`",
             "- KẾT QUẢ: " + ("thành công" if ok else "thất bại")]
    write_report("pdf_unlock", "PDF Unlock Report", lines)
    if ok:
        print(f"[+] Đã gỡ khóa: {out}")
    else:
        print("[-] Thất bại.")


if __name__ == "__main__":
    main()
