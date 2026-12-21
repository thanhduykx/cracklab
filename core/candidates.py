# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Sinh ứng viên mật khẩu: dictionary + rule + mask.

Cố tình tách khỏi các module crack để tái sử dụng (zip/pdf/wifi cùng dùng).
"""
from __future__ import annotations

import itertools
import string
from collections.abc import Iterator
from pathlib import Path

COMMON_SUBS = {
    "a": "@",
    "e": "3",
    "i": "1",
    "o": "0",
    "s": "$",
    "t": "7",
}


def load_wordlist(path: str | Path) -> list[str]:
    """Đọc wordlist, bỏ dòng rỗng/trùng. Ném lỗi rõ ràng nếu file không tồn tại."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Không tìm thấy wordlist: {p}")
    seen: set[str] = set()
    out: list[str] = []
    with p.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.rstrip("\r\n")
            if w and w not in seen:
                seen.add(w)
                out.append(w)
    return out


def mangle(word: str) -> Iterator[str]:
    """Áp các rule phổ biến: hoa thường, thêm số, thay ký tự, đuôi năm."""
    base = word
    yield base
    yield base.lower()
    yield base.upper()
    yield base.capitalize()
    yield base + "!"
    yield base + "123"
    yield base + "1"
    for year in ("2023", "2024", "2025", "2026"):
        yield base + year
        yield base.capitalize() + year + "!"
    # leetspeak toàn phần
    leet = "".join(COMMON_SUBS.get(c.lower(), c) for c in base)
    if leet != base:
        yield leet


def candidates(
    wordlist_path: str | Path,
    use_rules: bool = True,
    mask: str | None = None,
    mask_maxlen: int = 4,
) -> Iterator[str]:
    """Yield ứng viên. Ưu tiên wordlist; nếu có mask thì thêm mask sau.

    Mask hiện hỗ trợ kiểu đơn giản: '?a' = mọi ký tự in được ASCII,
    '?d' = chữ số, '?l' = chữ thường. Ví dụ mask 'du?l?l?d?d'.
    """
    if wordlist_path:
        for w in load_wordlist(wordlist_path):
            if use_rules:
                yield from mangle(w)
            else:
                yield w

    if mask:
        yield from mask_candidates(mask, max_depth=mask_maxlen)


def _mask_char_set(token: str) -> str:
    if token in ("?d", "d"):
        return string.digits
    if token in ("?l", "l"):
        return string.ascii_lowercase
    if token in ("?u", "u"):
        return string.ascii_uppercase
    if token in ("?a", "a"):
        return string.ascii_letters + string.digits + "!@#$%^&*"
    raise ValueError(f"Mask token không hỗ trợ: {token}")


def mask_candidates(mask: str, max_depth: int = 4) -> Iterator[str]:
    """Sinh mask. mask dạng 'du?l?l?d?d': 'du' cố định + ?l?l?d?d là 4 vị trí.

    Vị trí ?a mở rộng tuỳ độ sâu — để tránh nổ tổ hợp, giới hạn max_depth vị trí
    mở rộng được tính vào tổng. Người dùng tự chịu trách nhiệm độ dài mask.
    """
    # tách literal và token
    parts: list[tuple[str, str]] = []  # (literal, kind)
    i = 0
    while i < len(mask):
        if mask[i] == "?" and i + 1 < len(mask):
            parts.append(("", mask[i + 1]))
            i += 2
        else:
            buf = ""
            while i < len(mask) and mask[i] != "?":
                buf += mask[i]
                i += 1
            if buf:
                parts.append((buf, "lit"))
    pools = [c for _, c in parts if c != "lit"]
    if len(pools) > max_depth:
        raise ValueError(
            f"Mask có {len(pools)} vị trí biến ({max_depth} tối đa) — tổ hợp sẽ nổ."
        )
    literal = "".join(lit for lit, _ in parts)
    charsets = [_mask_char_set(c) for c in pools]
    for combo in itertools.product(*charsets):
        yield literal + "".join(combo)
