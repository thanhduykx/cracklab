# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Windows offline password reset — trợ giúp + dump hash từ registry hive.

Hai chế độ:
  --scan      : quét ổ đĩa tìm file SAM/SYSTEM (thường ở Windows/System32/config)
  --dump      : extract hash LM/NTLM từ SAM + SYSTEM (cần gói impacket tuỳ chọn)
  (mặc định)  : in hướng dẫn boot USB chntpw/Hiren's để reset

Mục tiêu học: hiểu cơ chế lưu mật khẩu Windows (SAM, NTLM hash) từ gốc.
"""
from __future__ import annotations

import argparse
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.report import write_report  # noqa: E402

GUIDE = [
    "## Hướng dẫn offline reset mật khẩu Windows",
    "",
    "1. Tạo USB boot (Rufus + ISO nhỏ như Hiren's BootCD, hoặc dùng Kali Linux live).",
    "2. Boot từ USB → mount ổ Windows (vd /dev/sda3 hoặc C:).",
    "3. Dùng chntpw:",
    "   `chntpw -i /mnt/windows/Windows/System32/config/SAM`",
    "4. Chọn `1` (Edit user data) → chọn user → `1` để xóa mật khẩu (blank).",
    "5. Ghi (`q` → `y`) → reboot. Đăng nhập không cần mật khẩu.",
    "",
    "Cách khác (dùng chính Windows): boot Recovery → Command Prompt →",
    "   `net user <tênuser> <mậtkhảumới>` sau khi mount offline registry edit",
    "   (hoặc exploit Utilman.exe sticky-keys substitution).",
]


def scan_sam_files(drives: list[str] | None = None) -> list[Path]:
    """Tìm SAM hive trên các ổ Windows phổ biến."""
    found: list[Path] = []
    for letter in drives or list(string.ascii_uppercase):
        root = Path(f"{letter}:\\")
        if not root.exists():
            continue
        for sub in (
            "Windows/System32/config/SAM",
            "Windows/System32/config/SOFTWARE",
        ):
            p = root / sub
            if p.is_file():
                found.append(p)
                print(f"[+] Tìm thấy: {p}")
    return found


def dump_hashes(sam_path: Path, system_path: Path) -> list[str]:
    """Extract NTLM hash cần impacket. Trả về danh sách 'user:rid:lm:ntlm'."""
    try:
        from impacket.smbconnection import (  # type: ignore
            NotAvailable,
        )
    except ImportError:
        pass
    try:
        from impacket.examples.secretsdump import LocalOperations  # type: ignore
    except ImportError:
        print("Cần impacket: pip install impacket")
        return []
    try:
        lo = LocalOperations(str(system_path))
        bootkey = lo.getBootKey()
        lo2 = LocalOperations(str(sam_path))
        out = []
        for user in lo2.enumUsers(bootkey):
            rid, uname = user[0], user[1].decode("utf-16-le", errors="ignore")
            hashes = lo2.getUserCredentials(bootkey, rid)
            ntlm = (hashes[2] or "aad3b435b51404ee") if hashes else "?"
            lm = (hashes[1] or "31d6cfe0d16ae931") if hashes else "?"
            out.append(f"{uname}:{rid}:{lm}:{ntlm}")
        return out
    except Exception as e:  # noqa: BLE001
        print(f"Lỗi khi dump: {e}")
        return []


def main() -> None:
    ap = argparse.ArgumentParser(description="CrackLab — Windows offline reset")
    ap.add_argument("--scan", action="store_true", help="quét ổ tìm SAM/SYSTEM")
    ap.add_argument("--dump", action="store_true", help="dump hash (cần impacket)")
    ap.add_argument("--sam", default=None, help="đường dẫn SAM hive")
    ap.add_argument("--system", default=None, help="đường dẫn SYSTEM hive")
    args = ap.parse_args()

    lines: list[str] = []
    if args.scan:
        found = scan_sam_files()
        lines.append(f"## Kết quả scan: {len(found)} hive")
        lines += [f"- `{p}`" for p in found]

    if args.dump:
        sam = Path(args.sam) if args.sam else None
        system = Path(args.system) if args.system else None
        if not (sam and system):
            found = scan_sam_files()
            sam = next((p for p in found if p.name == "SAM"), None)
            system = next((p for p in found if p.name == "SOFTWARE"), None)
        if sam and system:
            hashes = dump_hashes(sam, system)
            lines.append("## Hash dump")
            lines += [f"- `{h}`" for h in hashes]
            if hashes:
                print(f"[+] {len(hashes)} user — xem report.")
        else:
            lines.append("- Không tìm thấy SAM/SYSTEM — chạy với --sam/--system.")

    if not args.scan and not args.dump:
        print("\n".join(GUIDE))
        lines = list(GUIDE)

    write_report("win_reset", "Windows Offline Reset", lines)


if __name__ == "__main__":
    main()
