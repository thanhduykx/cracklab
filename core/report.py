# Copyright (c) Thanh Duy-Steve Author (@thanhduykx) - original contributions. https://github.com/thanhduykx
"""Ghi report Markdown + HTML vào reports/ với timestamp + tên máy."""
from __future__ import annotations

import datetime
import platform
import socket
from pathlib import Path

REPORTS = Path(__file__).resolve().parent.parent / "reports"

CSS = """body{font-family:Consolas,monospace;background:#111;color:#0f0;
margin:2em}h1{color:#0f0;border-bottom:1px solid #0f0}code{background:#222;
padding:.1em .3em}table{border-collapse:collapse}td,th{border:1px solid #333;
padding:.3em .6em}"""


def _stamp() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def write_report(tool: str, title: str, lines: list[str], extra: dict | None = None) -> Path:
    """Ghi 1 report. `lines` là các dòng Markdown (đã có format)."""
    REPORTS.mkdir(exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    md_path = REPORTS / f"{ts}_{tool}.md"

    header = [
        f"# {title}",
        "",
        f"- Thời gian: {_stamp()}",
        f"- Máy: {socket.gethostname()} ({platform.system()} {platform.release()})",
        f"- Tool: cracklab/{tool}",
    ]
    if extra:
        header += [f"- {k}: {v}" for k, v in extra.items()]
    md_path.write_text("\n".join(header + ["", *lines, ""]), encoding="utf-8")

    # HTML gọn: markdown thô + style, đủ dùng, không cần thư viện
    body = "<br>".join(lines).replace("<", "&lt;")
    html_path = REPORTS / f"{ts}_{tool}.html"
    html_path.write_text(
        f"<html><head><meta charset='utf-8'><style>{CSS}</style></head>"
        f"<body><h1>{title}</h1><p>{'<br>'.join(header[2:])}</p><pre>{body}</pre></body></html>",
        encoding="utf-8",
    )
    return md_path
