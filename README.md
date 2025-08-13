# 🔐 CrackLab

Bộ công cụ "phá khóa" tự viết — dictionary/mask attack cho ZIP, gỡ khóa PDF,
reset mật khẩu Windows offline, và hướng dẫn crack WiFi bằng aircrack-ng.

> ⚠️ **Dùng có đạo đức:** chỉ phá khóa trên file/máy/mạng **của bạn** hoặc có sự cho phép.
> Việc truy cập trái phép hệ thống của người khác có thể vi phạm pháp luật.

## Cấu trúc

```
cracklab/
├── cli.py                  # menu điều khiển chính
├── core/
│   ├── candidates.py       # sinh ứng viên mật khẩu (dictionary + mask)
│   └── report.py           # ghi report Markdown/HTML vào reports/
├── modules/
│   ├── zip_crack.py        # crack ZIP (stdlib zipfile, không cần cài gì)
│   ├── pdf_unlock.py       # gỡ owner password PDF (pikepdf)
│   ├── pdf_crack.py        # crack user password PDF bằng brute-force (pikepdf)
│   ├── win_reset.py        # offline reset Windows: dump/hash + hướng dẫn chntpw
│   └── wifi_crack.py       # wrap aircrack-ng: bắt handshake → chạy wordlist
├── wordlists/
│   └── sample.txt          # wordlist mẫu (thay bằng rockyou.txt cho mạnh hơn)
├── tests/                  # test cơ bản
├── reports/                # output (gitignore)
├── requirements.txt
└── LICENSE
```

## Cài đặt

```bash
git clone <repo> && cd cracklab
pip install -r requirements.txt
python cli.py
```

Không có gì bắt buộc ngoài Python 3.10+. `pikepdf` chỉ cần cho module PDF;
`aircrack-ng` chỉ cần cho module WiFi (cài riêng, ví dụ qua WSL hoặc Kali).

**Wordlist rockyou.txt (139MB) không có trong repo** — tải riêng:

```bash
# Windows PowerShell
Invoke-WebRequest -Uri "https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt" -OutFile "wordlists\rockyou.txt"
# Linux/Mac
curl -L -o wordlists/rockyou.txt https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt
```

## Cách dùng

```bash
python cli.py                     # menu tương tác
python -m modules.zip_crack secret.zip wordlists/sample.txt
python -m modules.pdf_unlock locked.pdf --out unlocked.pdf
python -m modules.pdf_crack secret.pdf wordlists/rockyou.txt   # mật khẩu MỞ file
python -m modules.win_reset --scan
python -m modules.wifi_crack --handshake cap.cap --wordlist wordlists/sample.txt
```

Mỗi lần chạy xong, kết quả được ghi vào `reports/` dạng Markdown + HTML.

## Roadmap

- [ ] GPU cracking (hashcat integration)
- [ ] Rule-based mangling (best64 tương thích hashcat rules)
- [ ] Crack 7z / RAR (py7zr, rarfile)
- [ ] Benchmark: so tốc độ CPU giữa các thuật toán


<!-- thanhduykx-authorship -->
## Authorship & Copyright

**Thanh Duy-Steve Author** · [@thanhduykx](https://github.com/thanhduykx)

Attribution and copyright information for original contributions is available in [AUTHORSHIP.md](AUTHORSHIP.md).
