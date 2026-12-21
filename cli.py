"""CrackLab — menu điều khiển chính.

Chạy: python cli.py
Hoặc gọi trực tiếp từng module (xem README).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MODULES = {
    "1": ("Crack mật khẩu ZIP", ["python", "-m", "modules.zip_crack"]),
    "2": ("Gỡ khóa PDF (owner password)", ["python", "-m", "modules.pdf_unlock"]),
    "3": ("Windows offline reset (hướng dẫn + dump hash)", ["python", "-m", "modules.win_reset"]),
    "4": ("Crack WiFi WPA (aircrack-ng)", ["python", "-m", "modules.wifi_crack"]),
    "5": ("Crack mật khẩu mở PDF (brute-force)", ["python", "-m", "modules.pdf_crack"]),
}

BANNER = r"""
 ██▀███   ▒█████   ██▀███  ▓█████▄  ▄▄▄       ███▄ ▄███▓ ▄▄▄       ██▀███  ▓█████▄
▓██ ▒ ██▒▒██▒  ██▒▓██ ▒ ██▒▒██▀ ██▌▒████▄    ▓██▒▀█▀ ██▒▒████▄    ▓██ ▒ ██▒▒██▀ ██▌
▓██ ░▄█ ▒▒██░  ██▒▓██ ░▄█ ▒ ░██   █▌▒██  ▄█  ▒▓██    ▓██░▒██  ▄█  ▒▓██ ░▄█ ▒ ░██   █▌
▒██▀▀█▄  ▒██   ██░▒██▀▀█▄   ░▓█▄   ▌▒██▀▀██▄ ▒▓██  ▒██░░▓██▀▀█▄  ▒▓██▀▀█▄   ░▓█▄   ▌
░██▓ ▒██▒░ ████▓▒░░██▓ ▒██▒ ░▒████▓ ░██▄ ▄▄▄█░▒██▒ ▒██▒ ░██▄ ▄▄▄█ ░██▓ ▒██▒ ░▒████▓
"""


def prompt_args(module: str) -> list[str]:
    """Hỏi tham số tối thiểu cho từng module."""
    if module == "1":
        z = input("File .zip: ").strip()
        w = input("Wordlist [wordlists/sample.txt]: ").strip() or "wordlists/sample.txt"
        return [z, w]
    if module == "2":
        p = input("File .pdf: ").strip()
        return [p]
    if module == "5":
        p = input("File .pdf cần mật khẩu: ").strip()
        w = input("Wordlist [wordlists/sample.txt]: ").strip() or "wordlists/sample.txt"
        return [p, w]
    if module == "4":
        cap = input("File .cap handshake: ").strip()
        w = input("Wordlist [wordlists/sample.txt]: ").strip() or "wordlists/sample.txt"
        return ["--handshake", cap, "--wordlist", w]
    return []


def main() -> None:
    print(BANNER)
    print("  CrackLab — phá khóa có đạo đức 😈\n")
    while True:
        for k, (name, _) in MODULES.items():
            print(f"  {k}. {name}")
        print("  0. Thoát")
        choice = input("\nChọn: ").strip()
        if choice == "0":
            break
        if choice not in MODULES:
            print("Không hợp lệ.\n")
            continue
        name, base_cmd = MODULES[choice]
        print(f"\n--- {name} ---")
        args = prompt_args(choice)
        cmd = base_cmd + args
        subprocess.run([sys.executable, *cmd], cwd=ROOT)
        print(f"\n(Report đã lưu vào reports/)\n")


if __name__ == "__main__":
    main()
