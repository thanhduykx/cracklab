# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Tạo file ZIP có mật khẩu để luyện crack.

Dùng pyzipper nếu có (AES, giống WinZip); không có thì nhắc cài.
    python tools/make_demo_zip.py <file_gốc> [mật_khẩu]
"""
from __future__ import annotations

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def make_demo(src: str, password: str = "welcome") -> str:
    p = Path(src)
    if not p.is_file():
        raise FileNotFoundError(f"Không thấy file: {p}")
    try:
        import pyzipper
    except ImportError:
        print("Cần pyzipper: pip install pyzipper")
        sys.exit(1)
    out = str(p.with_suffix("")) + "_locked.zip"
    with pyzipper.AESZipFile(out, "w", compression=pyzipper.ZIP_DEFLATED,
                             encryption=pyzipper.WZ_AES) as z:
        z.setpassword(password.encode())
        z.write(p, arcname=p.name)
    print(f"[+] Đã tạo {out} (mật khẩu: {password})")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    make_demo(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "welcome")
