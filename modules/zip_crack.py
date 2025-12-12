# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Crack mật khẩu file ZIP bằng dictionary + rules (thuần stdlib).

Lưu ý: chỉ hỗ trợ ZIP mã hoá ZipCrypto/BZip2 chuẩn mà zipfile đọc được.
AES-encrypted ZIP (WinZip) cần pyzipper.
"""
from __future__ import annotations

import argparse
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.candidates import candidates  # noqa: E402
from core.report import write_report  # noqa: E402


def _open_zip(zip_path: Path):
    """Ưu tiên pyzipper (hỗ trợ AES của WinZip), fallback zipfile chuẩn."""
    try:
        import pyzipper  # type: ignore
        return pyzipper.AESZipFile(zip_path)
    except ImportError:
        return zipfile.ZipFile(zip_path)


def crack_zip(zip_path: str, wordlist: str, use_rules: bool = True) -> str | None:
    zp = Path(zip_path)
    if not zp.is_file():
        raise FileNotFoundError(f"Không thấy file ZIP: {zp}")
    with _open_zip(zp) as z:
        target = next(
            (i for i in z.infolist() if not i.is_dir() and i.flag_bits & 0x1),
            None,
        )
        if target is None:
            print("ZIP này không mã hoá — không có gì để crack 🙂")
            return None

        print(f"Mục tiêu: {target.filename} (mã hoá). Bắt đầu thử...")
        tried = 0
        start = time.time()
        for pw in candidates(wordlist, use_rules=use_rules):
            tried += 1
            if tried % 5000 == 0:
                rate = tried / max(time.time() - start, 1e-6)
                print(f"  đã thử {tried:,} ({rate:,.0f} pw/s)")
            try:
                z.read(target, pwd=pw.encode("utf-8", errors="ignore"))
                return pw
            except (RuntimeError, zipfile.BadZipFile, NotImplementedError):
                continue
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description="CrackLab — ZIP password crack")
    ap.add_argument("zipfile", help="file .zip cần crack")
    ap.add_argument("wordlist", nargs="?", default="wordlists/sample.txt")
    ap.add_argument("--no-rules", action="store_true", help="chỉ dùng wordlist gốc")
    args = ap.parse_args()

    found = crack_zip(args.zipfile, args.wordlist, use_rules=not args.no_rules)
    lines = [f"- File: `{args.zipfile}`", f"- Wordlist: `{args.wordlist}`"]
    if found:
        lines.append(f"- **KẾT QUẢ: `{found}`**")
        print(f"\n[+] Mật khẩu: {found}")
    else:
        lines.append("- KẾT QUẢ: không tìm thấy trong wordlist")
        print("\n[-] Thất bại. Thử wordlist lớn hơn (rockyou.txt) hoặc bật mask.")
    lines.append(f"- Số mật khẩu khả dụng: xem core/candidates.py")
    write_report("zip_crack", "ZIP Crack Report", lines)


if __name__ == "__main__":
    main()
