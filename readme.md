# Thực hành An ninh mạng — Lab02: ARP Cache Poisoning (Đề 2)

- **Sinh viên:** Nguyễn Văn Phương
- **MSSV:** `20235403`
- **Đề thi:** Đề 2 (`Lab02. KB1 + KB3`)
- **Topo mạng:** `10.96.3.0/24` (`x = 96`, `y = 03 -> 3`)

---

## 1. Thông số môi trường

| Máy | Container | Interface | Địa chỉ IP | Địa chỉ MAC |
| :--- | :--- | :--- | :--- | :--- |
| User (`HostA`) | `User` | `eth0` | `10.96.3.10/24` | `42:b5:d7:b6:2a:07` |
| Server (`HostB`) | `Server` | `eth0` | `10.96.3.20/24` | `3a:34:e9:49:83:e9` |
| Attacker (`HostM`) | `Attacker` | `eth0` | `10.96.3.51/24` | `e6:f0:bd:4a:fd:5d` |

- **Card mạng bridge trên máy host (Wireshark):** `br-a9ee650eda8a`
- **Thư mục làm việc:** `Lab02.ARP_Cache_Poisonin/Lab02.ARP_Cache_Poisoning/arp_attack/`

---

## 2. Cấu trúc các file đã chuẩn bị

- `arp_attack/docker-compose.yml`: Cấu hình mạng `net-10.96.3.0` (`10.96.3.0/24`), IP cho 3 container và mount `./attack:/attack` vào `Attacker`.
- `arp_attack/attack/scenario1.py`: Script tấn công **Kịch bản 1** (gửi ARP Reply giả mạo tới `User`).
- `arp_attack/attack/kb3_arp_poison.py`: Script duy trì ARP Cache Poisoning 2 chiều (`User` <-> `Server`) mỗi `0.5s` cho **Kịch bản 3**.
- `arp_attack/attack/mitm.py`: Script tấn công Man-in-the-Middle (**Kịch bản 3**), bắt gói TCP giữa `User` và `Server` và chuyển payload sang chữ in hoa (`upper()`).

---

## 3. Hướng dẫn thực hiện

### Bước 0: Khởi động & kiểm tra hệ thống

```bash
cd Lab02.ARP_Cache_Poisonin/Lab02.ARP_Cache_Poisoning/arp_attack
docker compose up -d
```

Truy cập shell các container (mở các terminal riêng):

```bash
docker exec -it User bash
docker exec -it Server bash
docker exec -it Attacker bash
```

Kiểm tra thông số và kết nối:

```bash
# Trên từng container
ifconfig
arp -n

# Kiểm tra ping giữa các máy
ping -c 3 10.96.3.20   # từ User / Attacker
ping -c 3 10.96.3.10   # từ Server / Attacker
```

---

### Kịch bản 1 (KB1): ARP Cache Poisoning cơ bản

1. Trên máy host, mở **Wireshark** và bắt gói tin trên card `br-a9ee650eda8a` (có thể lọc `arp`).
2. Trên container `Attacker`, chạy script tấn công:
   ```bash
   python3 /attack/scenario1.py
   ```
3. Trên `User` và `Server`, kiểm tra bảng ARP:
   ```bash
   arp -n
   ```
4. Dừng Wireshark, lưu file `.pcap` và chụp ảnh kết quả vào báo cáo.

---

### Kịch bản 3 (KB3): Man-in-the-Middle (MITM)

1. Trên `User` (Terminal 1), bắt lưu lượng:
   ```bash
   tcpdump -i eth0 -n -w /tmp/user_kb3.pcap
   ```
2. Trên `Server` (Terminal 1), bắt lưu lượng:
   ```bash
   tcpdump -i eth0 -n -w /tmp/server_kb3.pcap
   ```
3. Trên `Server` (Terminal 2), mở cổng lắng nghe:
   ```bash
   nc -lp 10101
   ```
4. Trên `User` (Terminal 2), kết nối tới `Server` và gửi thử thông điệp trước khi tấn công:
   ```bash
   nc 10.96.3.20 10101
   ```
5. Trên `Attacker` (Terminal 1), tắt IP forwarding và chạy đầu độc ARP liên tục:
   ```bash
   sysctl net.ipv4.ip_forward=0
   python3 /attack/kb3_arp_poison.py
   ```
6. Trên `Attacker` (Terminal 2), chạy script MITM:
   ```bash
   python3 /attack/mitm.py
   ```
7. Trên `User`, nhập thông điệp chữ thường (ví dụ: `hello server`) và kiểm tra bên `Server` nhận được chữ in hoa (`HELLO SERVER`).
8. Dừng `tcpdump` trên `User` và `Server`, copy file `.pcap` ra máy host nếu cần:
   ```bash
   docker cp User:/tmp/user_kb3.pcap ./
   docker cp Server:/tmp/server_kb3.pcap ./
   ```

---

### Phòng chống tấn công (tham khảo)

Thiết lập ánh xạ ARP tĩnh trên `User` để ngăn bị đầu độc:

```bash
arp -s 10.96.3.20 3a:34:e9:49:83:e9
```

---

## 4. Quy cách nộp bài

- Báo cáo + các tệp lưu lượng `.pcap` (mỗi file không quá 5MB) nén thành tệp `.zip` theo định dạng:
  `STT_Hovaten_MSSV_Malop.zip` (ví dụ: `XX_NguyenVanPhuong_20235403_<Malop>.zip`).

---

## 5. Nội dung trả lời chi tiết cho báo cáo

### Kịch bản 1 (KB1)
- **Số thứ tự (No.):** *(Điền số `No.` trên Wireshark)*
- **Địa chỉ nguồn:** MAC `e6:f0:bd:4a:fd:5d` (`Attacker`) | Sender IP: `10.96.3.20` (giả mạo `Server`)
- **Địa chỉ đích:** MAC `42:b5:d7:b6:2a:07` (`User`) | Target IP: `10.96.3.10` (`User`)
- **Loại gói tin:** `ARP Reply` (`op = 2` / `is-at`)
- **Đặc điểm khác thường:** Gói ARP Reply khai báo IP `10.96.3.20` (`Server`) gắn với MAC `e6:f0:bd:4a:fd:5d` (`Attacker`), sai lệch so với MAC thật của `Server` (`3a:34:e9:49:83:e9`), và được gửi đơn phương dù `User` không gửi ARP Request trước đó.
- **Máy bị tấn công & hậu quả:** Máy `User` (`10.96.3.10`) bị đầu độc bảng ARP Cache (`10.96.3.20` -> `e6:f0:bd:4a:fd:5d`), khiến mọi lưu lượng từ `User` gửi tới `Server` bị chuyển hướng về `Attacker`.

### Kịch bản 3 (KB3)
- **Gói tin tấn công:** `Attacker` chạy `kb3_arp_poison.py` gửi liên tục (`0.5s`/lần) 2 gói `ARP Reply` (`op = 2`):
  1. Tới `User` (`10.96.3.10`): `10.96.3.20 is at e6:f0:bd:4a:fd:5d`
  2. Tới `Server` (`10.96.3.20`): `10.96.3.10 is at e6:f0:bd:4a:fd:5d`
- **Hậu quả:** Cả `User` và `Server` đều bị đầu độc bảng ARP Cache (đều ánh xạ IP đối phương sang MAC `Attacker`), toàn bộ lưu lượng TCP hai chiều đi qua `Attacker` (Man-in-the-Middle).
- **Thay đổi thông điệp & giải thích:** Trước khi tấn công, `Server` nhận nguyên vẹn thông điệp `User` gửi (vd: `hello server`). Sau khi tấn công, thông điệp `Server` nhận bị đổi thành chữ in hoa (`HELLO SERVER`) do `Attacker` tắt `ip_forward` (`net.ipv4.ip_forward=0`) và chạy `mitm.py` bắt gói TCP chiều `User -> Server`, gọi `data.upper()`, xóa checksum cũ để Scapy tính lại rồi gửi tới `Server`.

### Phòng chống tấn công (nếu có)
- **Lệnh trên `User`:** `arp -s 10.96.3.20 3a:34:e9:49:83:e9`
- **Kết quả & giải thích:** Tấn công không thành công trên `User` vì ánh xạ ARP tĩnh (cờ `CM` trong `arp -n`) không bị ghi đè bởi các gói `ARP Reply` giả mạo.
