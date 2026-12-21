# 📖 CrackLab — Hướng dẫn sử dụng chi tiết

> Toàn bộ lệnh chạy trong thư mục `cracklab/`. Nếu thiếu thư viện, lệnh sẽ
> tự báo bạn cần `pip install` gì — luôn có cách chạy thuần Python.

## Chuẩn bị (1 lần)

```powershell
cd C:\Users\duong.THANHDUY\Downloads\cracklab
pip install -r requirements.txt    # rich + pikepdf (tuỳ chọn)
pip install pyzipper               # để TẠO zip demo + crack ZIP AES
pip install impacket               # nếu muốn dump hash Windows
```

Mở menu chính:

```powershell
python cli.py
```

Gõ số để chọn module, gõ `0` để thoát. Mỗi module cũng chạy được trực tiếp
bằng CLI (dưới đây) — nhanh hơn khi đã quen.

---

## 1️⃣ Crack ZIP

**Bước 1 — tạo file luyện tập (nếu chưa có file thật):**

```powershell
python tools/make_demo_zip.py README.md matkhau123
# → tạo README_locked.zip có mật khẩu "matkhau123"
```

**Bước 2 — crack:**

```powershell
python -m modules.zip_crack README_locked.zip wordlists/sample.txt
```

- Không thấy mật khẩu? Bật thêm rules (mặc định đã bật) hoặc dùng wordlist lớn:
  tải **rockyou.txt** (14 triệu mật khẩu, trên GitHub "jackulumen/rockyou"
  hoặc SecLists) → thả vào `wordlists/rockyou.txt` → chạy lại.
- Tốc độ in ra màn hình mỗi 5.000 lần thử (pw/s) — CPU thường ~5.000-20.000 pw/s.

**Tùy chọn:**

| Lệnh | Ý nghĩa |
|---|---|
| `--no-rules` | chỉ thử wordlist gốc, không biến thể |
| thêm từ vào `wordlists/sample.txt` | rule tự áp dụng lên từng từ |

---

## 2️⃣ Gỡ khóa PDF (owner password — khóa in/sửa)

```powershell
pip install pikepdf
python -m modules.pdf_unlock taiban_khoa.pdf
# → tạo taiban_khoa_unlocked.pdf mở thoải mái
```

Nếu file mở bằng **user password** (mật khẩu để mở file):

```powershell
python -m modules.pdf_unlock taiban_khoa.pdf --user matkhaumo
```

---

## 2️⃣b Crack mật khẩu MỞ PDF (user password) — brute-force

Khác mục 2️⃣: PDF **không mở được** nếu không có mật khẩu (mọi trình đọc hỏi password).

```powershell
python -m modules.pdf_crack mat_khoa.pdf wordlists\sample.txt
# hoặc mạnh hơn:
python -m modules.pdf_crack mat_khoa.pdf wordlists\rockyou.txt
```

Biết trước phần đầu mật khẩu? Dùng mask để thu hẹp không gian tìm kiếm:

```powershell
# vd mật khẩu dạng "Duy@<8 chữ số>": chỉ thử chữ số ở 8 vị trí cuối
python -m modules.pdf_crack mat_khoa.pdf --mask "Duy@?d?d?d?d?d?d?d?d"
```

Tốc độ tham khảo: ~50-300 pw/s (pikepdf phải decrypt header mỗi lần thử —
đắt hơn ZIP nhiều). Mask + wordlist hẹp là bạn chiến lược đúng.

---

## 3️⃣ Windows offline reset mật khẩu

**Xem hướng dẫn + cách hoạt động (không cần quyền gì):**

```powershell
python -m modules.win_reset
```

**Quét ổ đĩa tìm file SAM/SYSTEM (học cách Windows lưu mật khẩu):**

```powershell
python -m modules.win_reset --scan
```

**Dump hash NTLM ra để nghịch (cần `pip install impacket`, chạy với quyền Admin):**

```powershell
python -m modules.win_reset --dump
```

Hash NTLM lấy đi là có thể crack bằng chính CrackLab trong tương lai
(roadmap: module `hash_crack.py`).

**Reset thật (offline, cần USB):** boot từ USB (Hiren's/Kali live) → dùng
`chntpw -i` trên file SAM → xóa mật khẩu → reboot. Chi tiết in ra khi chạy
module không tham số.

---

## 4️⃣ Crack WiFi WPA/WPA2

Yêu cầu: **aircrack-ng** (khuyên dùng WSL với Ubuntu hoặc USB Kali live
vì Windows không hỗ trợ monitor mode tốt). Card WiFi phải hỗ trợ monitor mode.

**Workflow (trong WSL/Kali, chạy với sudo):**

```bash
# 1. vào monitor mode (iface thường là wlan0/wlan0mon)
sudo airmon-ng check kill
sudo airmon-ng start wlan0

# 2. bắt handshake (thay <mon>=wlan0mon, <BSSID>=MAC router nhà)
sudo airodump-ng wlan0mon --bssid <BSSID> --channel 6 --write cap_nha

# 3. (trick đen) deauth client để ép handshake — góc màn hình khác:
sudo aireplay-ng -0 5 -a <BSSID> wlan0mon

# 4. sau khi bắt được handshake (airodump hiện "WPA handshake: ...")
```

**Rồi dùng CrackLab chạy crack:**

```powershell
python -m modules.wifi_crack --handshake cap_nha-01.cap --wordlist wordlists/rockyou.txt
```

Chế độ **học thuật** (không aircrack, chậm, để hiểu PMK/handshake):

```powershell
python -m modules.wifi_crack --handshake cap_nha-01.cap --ssid TenWiFiNha --pure
```

⚠️ Chỉ crack WiFi của bạn hoặc được cho phép.

---

## 📊 Reports

Mọi lệnh chạy xong ghi report vào `reports/`:

- `*.md` — đọc trực tiếp
- `*.html` — mở bằng browser, style terminal nền đen chữ xanh

## 🔬 Test toàn bộ

```powershell
python tests\test_basic.py
```

## ⚠️ Đạo đức / Pháp lý

Chỉ crack khóa trên **của bạn** hoặc **có phép**. Truy cập trái phép
máy/mạng/file người khác có thể vi phạm pháp luật (ở VN: Điều 288 BLHS
tội phá hoại/tấn công mạng).
