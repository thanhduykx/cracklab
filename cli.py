# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""CrackLab — menu điều khiển chính.

Chạy: python cli.py
Hoặc gọi trực tiếp từng module (xem README).

Cải tiến:
  - Gõ 'f' ở ô nhập file → duyệt 20 file gần nhất trong Downloads, chọn bằng số
  - Dán đường dẫn có ngoặc kép vẫn OK (tự strip)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import core  # noqa: F401,E402 — fix console encoding Windows

DOWNLOADS = Path.home() / "Downloads"

# KHÔNG có "python" ở đầu — subprocess tự dùng sys.executable
MODULES = {
    "1": ("Crack mật khẩu ZIP", ["-m", "modules.zip_crack"]),
    "2": ("Gỡ khóa PDF (owner password)", ["-m", "modules.pdf_unlock"]),
    "3": ("Windows offline reset (hướng dẫn + dump hash)", ["-m", "modules.win_reset"]),
    "4": ("Crack WiFi WPA (aircrack-ng)", ["-m", "modules.wifi_crack"]),
    "5": ("Crack mật khẩu mở PDF (brute-force)", ["-m", "modules.pdf_crack"]),
}

BANNER = r"""
  ██████╗ ██████╗  █████╗  ██████╗██╗  ██╗██╗      █████╗ ██████╗
 ██╔════╝██╔══██╗ ██╔══██╗██╔════╝██║  ██║██║     ██╔══██╗██╔══██╗
 ██║     ██████╔╝ ███████║██║     ███████║██║     ███████║██████╔╝
 ██║     ██╔══██╗ ██╔══██║██║     ██╔══██║██║     ██╔══██║██╔══██╗
 ╚██████╗██║  ██║ ██║  ██║╚██████╗██║  ██║███████╗██║  ██║██████╔╝
  ╚═════╝╚═╝  ╚═╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝
"""


def clean(s: str) -> str:
    """Strip khoảng trắng + ngoặc kép/ngoặc đơn dán từ Explorer."""
    return s.strip().strip('"').strip("'")


def pick_file(exts: tuple[str, ...]) -> str:
    """Duyệt file gần nhất trong Downloads (và cracklab) theo đuôi, chọn bằng số.

    Nhập số để chọn, hoặc dán đường dẫn trực tiếp. Trả về đường dẫn string.
    """
    while True:
        raw = clean(input("Đường dẫn file (hoặc gõ 'f' để duyệt): "))
        if raw.lower() == "f":
            # gom file mới nhất theo đuôi
            candidates: list[Path] = []
            for folder in (DOWNLOADS, ROOT):
                for ext in exts:
                    candidates.extend(folder.rglob(f"*{ext}"))
            # bỏ file thư viện (.venv, node_modules, __pycache__)
            candidates = [
                p for p in candidates
                if not any(part in p.parts for part in (".venv", "node_modules", "__pycache__"))
            ]
            seen: set[Path] = set()
            uniq = [p for p in candidates if not (p in seen or seen.add(p))]
            uniq.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            show = uniq[:20]
            if not show:
                print("  (không thấy file phù hợp trong Downloads)")
                continue
            print()
            for i, p in enumerate(show, 1):
                print(f"  {i:>2}. {p}")
            pick = clean(input("\nChọn số (hoặc dán đường dẫn khác): "))
            if pick.isdigit() and 1 <= int(pick) <= len(show):
                return str(show[int(pick) - 1])
            raw = pick  # người dùng dán đường dẫn khác
        if raw and Path(raw).is_file():
            return raw
        if raw:
            print(f"  Không thấy file: {raw} — thử lại.")
        else:
            print("  Trống — thử lại.")


def pick_wordlist() -> str:
    """Chọn wordlist: mặc định sample, gõ 'r' nếu muốn rockyou (nếu có)."""
    sample = ROOT / "wordlists" / "sample.txt"
    rock = ROOT / "wordlists" / "rockyou.txt"
    raw = clean(input(f"Wordlist [{'sample' if sample.exists() else '?'}=Enter | r=rockyou | đường dẫn]: "))
    if raw.lower() == "r":
        if rock.exists():
            return str(rock)
        print(f"  Chưa có rockyou.txt — tải: xem README.")
        return str(sample)
    if raw and Path(raw).is_file():
        return raw
    return str(sample)


def prompt_args(module: str) -> list[str]:
    """Hỏi tham số tối thiểu cho từng module."""
    if module == "1":
        z = pick_file((".zip",))
        w = pick_wordlist()
        return [z, w]
    if module == "2":
        p = pick_file((".pdf",))
        return [p]
    if module == "5":
        p = pick_file((".pdf",))
        w = pick_wordlist()
        return [p, w]
    if module == "4":
        cap = pick_file((".cap", ".pcap"))
        w = pick_wordlist()
        return ["--handshake", cap, "--wordlist", w]
    return []


def main() -> None:
    print(BANNER)
    print("  CrackLab — phá khóa có đạo đức 😈\n")
    while True:
        for k, (name, _) in MODULES.items():
            print(f"  {k}. {name}")
        print("  0. Thoát")
        choice = clean(input("\nChọn: "))
        if choice == "0":
            break
        if choice not in MODULES:
            print("Không hợp lệ.\n")
            continue
        name, base_cmd = MODULES[choice]
        print(f"\n--- {name} ---")
        args = prompt_args(choice)
        cmd = [sys.executable, *base_cmd, *args]
        try:
            subprocess.run(cmd, cwd=ROOT)
        except KeyboardInterrupt:
            print("\n(dừng — mật khẩu chưa ra, thử lại bất cứ lúc nào)")
        print(f"\n(Report đã lưu vào reports/)\n")


if __name__ == "__main__":
    main()
