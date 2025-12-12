# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Crack mật khẩu MỞ file PDF (user password) bằng dictionary/mask brute-force.

Cách hoạt động: thử mở PDF bằng pikepdf với từng ứng viên mật khẩu.
pikepdf trả PasswordError nếu sai — đúng vậy mỗi lần thử = 1 lần decrypt header.
Tốc độ thường ~50-300 pw/s trên CPU thường (phụ thuộc độ dài file + R bit).

Lưu ý: khác với owner password (khóa quyền) — đây là password để MỞ file,
nếu không có nó thì mọi trình đọc đều báo "Enter password".
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401  # fix console encoding trên Windows
from core.candidates import candidates  # noqa: E402
from core.report import write_report  # noqa: E402


def crack_pdf_user(
    pdf_path: str,
    wordlist: str,
    use_rules: bool = True,
    mask: str | None = None,
    progress_every: int = 200,
) -> str | None:
    import pikepdf

    p = Path(pdf_path)
    if not p.is_file():
        raise FileNotFoundError(f"Không thấy PDF: {p}")

    # kiểm tra PDF có thực sự mã hoá user password không
    try:
        with pikepdf.open(p) as probe:
            if not probe.is_encrypted:
                print("PDF không mã hoá — không có gì để crack 🙂")
                return None
            # mở được bằng password rỗng => chỉ có owner password (dùng pdf_unlock)
            print("PDF mở được bằng mật khẩu rỗng — dùng modules/pdf_unlock.py thay thế.")
            return None
    except pikepdf.PasswordError:
        pass  # cần user password — đúng mục tiêu của module này

    tried = 0
    start = time.time()
    for pw in candidates(wordlist, use_rules=use_rules, mask=mask):
        tried += 1
        try:
            with pikepdf.open(p, password=pw):
                rate = tried / max(time.time() - start, 1e-6)
                print(f"\n[+] Mật khẩu: {pw} (thử {tried:,} lần, {rate:,.0f} pw/s)")
                return pw
        except pikepdf.PasswordError:
            pass
        except Exception as e:  # noqa: BLE001 — file hỏng riêng, không phải sai password
            if tried == 1:
                print(f"cảnh báo: {type(e).__name__}: {e}")
        if tried % progress_every == 0:
            rate = tried / max(time.time() - start, 1e-6)
            print(f"  đã thử {tried:,} ({rate:,.0f} pw/s)", end="\r")
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description="CrackLab — PDF user password crack")
    ap.add_argument("pdf", help="file PDF cần mật khẩu để mở")
    ap.add_argument("wordlist", nargs="?", default="wordlists/sample.txt")
    ap.add_argument("--no-rules", action="store_true", help="chỉ dùng wordlist gốc")
    ap.add_argument("--mask", default=None,
                    help="mask kiểu hashcat: vd 'Duy?@?d?d?d?d?d?d?d?d' hoặc '?a?a?a?a'")
    ap.add_argument("--progress-every", type=int, default=200)
    args = ap.parse_args()

    found = crack_pdf_user(
        args.pdf,
        args.wordlist,
        use_rules=not args.no_rules,
        mask=args.mask,
        progress_every=args.progress_every,
    )
    lines = [f"- File: `{args.pdf}`", f"- Wordlist: `{args.wordlist}`"]
    if args.mask:
        lines.append(f"- Mask: `{args.mask}`")
    if found:
        lines.append(f"- **KẾT QUẢ: `{found}`**")
    else:
        lines.append("- KẾT QUẢ: không tìm thấy")
    write_report("pdf_crack", "PDF User Password Crack", lines)


if __name__ == "__main__":
    main()
