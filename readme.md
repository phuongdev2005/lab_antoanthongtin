# Thực hành An ninh mạng — Lab02: ARP Cache Poisoning (Đề 2)

- **Sinh viên:** Nguyễn Văn Phương
- **MSSV:** `20235403`
- **Đề thi:** Đề 2 (`Lab02. KB1 + KB3`)
- **Topo mạng:** `10.96.3.0/24` (`x = 96`, `y = 03 -> 3`)
- **File báo cáo LaTeX:** `Lab02_Report_NguyenVanPhuong_20235403.tex`

---

## 1. Thông số môi trường

| Máy | Container | Interface | Địa chỉ IP | Địa chỉ MAC |
| :--- | :--- | :--- | :--- | :--- |
| User (`HostA`) | `User` | `eth0` | `10.96.3.10/24` | `42:b5:d7:b6:2a:07` |
| Server (`HostB`) | `Server` | `eth0` | `10.96.3.20/24` | `3a:34:e9:49:83:e9` |
| Attacker (`HostM`) | `Attacker` | `eth0` | `10.96.3.51/24` | `e6:f0:bd:4a:fd:5d` |

- **Card mạng bridge trên máy host (Wireshark):** Thay đổi theo mỗi lần tạo lại mạng `net-10.96.3.0` (hiện tại là `br-a9ee650eda8a`). Kiểm tra nhanh bằng lệnh:
  ```bash
  docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}'
  ```
- **Thư mục làm việc:** `Lab02.ARP_Cache_Poisonin/Lab02.ARP_Cache_Poisoning/arp_attack/`

---

## 2. Cấu trúc các file đã chuẩn bị

- `arp_attack/docker-compose.yml`: Cấu hình mạng `net-10.96.3.0` (`10.96.3.0/24`), IP cho 3 container và mount `./attack:/attack` vào `Attacker`.
- `arp_attack/attack/scenario1.py`: Script tấn công **Kịch bản 1** (gửi ARP Reply giả mạo tới `User`).
- `arp_attack/attack/kb3_arp_poison.py`: Script duy trì ARP Cache Poisoning 2 chiều (`User` <-> `Server`) mỗi `0.5s` cho **Kịch bản 3**.
- `arp_attack/attack/mitm.py`: Script tấn công Man-in-the-Middle (**Kịch bản 3**), bắt gói TCP giữa `User` và `Server` và chuyển payload sang chữ in hoa (`upper()`).
- `Lab02_Report_NguyenVanPhuong_20235403.tex`: File báo cáo LaTeX đã điền sẵn toàn bộ thông số, câu trả lời và giải thích.

---

## 3. Lệnh gọi Wireshark nhanh (chạy trên máy Host)

> Nếu user chưa thuộc nhóm `wireshark` thì thêm `sudo` trước `wireshark`. Các lệnh dưới đây tự động lấy tên card `br-...` của mạng `net-10.96.3.0` nên không cần sửa tay khi dựng lại container.

- **Kiểm tra tên card mạng bridge hiện tại:**
  ```bash
  BR=$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')
  echo "$BR"
  ```
- **Mở Wireshark bắt ngay cho Kịch bản 1 (lọc sẵn `arp`):**
  ```bash
  wireshark -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -k -Y "arp" &
  ```
- **Mở Wireshark bắt ngay cho Kịch bản 3 (lọc sẵn `arp` và lưu lượng `nc` cổng `10101`):**
  ```bash
  wireshark -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -k -Y "arp or tcp.port == 10101" &
  ```
- **Mở Wireshark bắt toàn bộ trên bridge và tự động lưu ra file `.pcapng`:**
  ```bash
  wireshark -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -k -w kb1_capture.pcapng &
  ```
- **Hoặc bắt nhanh bằng `tcpdump` trên host rồi mở lại bằng Wireshark:**
  ```bash
  sudo tcpdump -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -n -w capture.pcap
  ```

---

## 4. Hướng dẫn thực hiện từng bước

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

### Kịch bản 1 (KB1): ARP Cache Poisoning cơ bản

1. Trên máy host, mở Wireshark bằng lệnh:
   ```bash
   wireshark -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -k -Y "arp" &
   ```
2. Trên container `Attacker`, chạy script tấn công:
   ```bash
   python3 /attack/scenario1.py
   ```
3. Trên `User` và `Server`, kiểm tra bảng ARP:
   ```bash
   arp -n
   ```
4. Dừng Wireshark, lưu file `.pcapng` / `.pcap` và chụp ảnh kết quả vào báo cáo.

### Kịch bản 3 (KB3): Man-in-the-Middle (MITM)

1. Trên `User` (Terminal 1), bắt lưu lượng (nếu cần nộp file `.pcap` riêng):
   ```bash
   tcpdump -i eth0 -n -w /tmp/user_kb3.pcap
   ```
2. Trên `Server` (Terminal 1), bắt lưu lượng:
   ```bash
   tcpdump -i eth0 -n -w /tmp/server_kb3.pcap
   ```
3. Trên máy host, mở Wireshark bắt gói:
   ```bash
   wireshark -i "$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')" -k -Y "arp or tcp.port == 10101" &
   ```
4. Trên `Server` (Terminal 2), mở cổng lắng nghe:
   ```bash
   nc -lp 10101
   ```
5. Trên `User` (Terminal 2), kết nối tới `Server` và gửi thử thông điệp **trước khi tấn công**:
   ```bash
   nc 10.96.3.20 10101
   ```
6. Trên `Attacker` (Terminal 1), tắt IP forwarding và chạy đầu độc ARP liên tục:
   ```bash
   sysctl net.ipv4.ip_forward=0
   python3 /attack/kb3_arp_poison.py
   ```
7. Trên `Attacker` (Terminal 2), chạy script MITM:
   ```bash
   python3 /attack/mitm.py
   ```
8. Trên `User`, nhập thông điệp chữ thường (ví dụ: `hello server`) và kiểm tra bên `Server` nhận được chữ in hoa (`HELLO SERVER`).
9. Dừng `tcpdump` trên `User` và `Server`, copy file `.pcap` ra máy host nếu cần:
   ```bash
   docker cp User:/tmp/user_kb3.pcap ./
   docker cp Server:/tmp/server_kb3.pcap ./
   ```

### Phòng chống tấn công (tham khảo)

Thiết lập ánh xạ ARP tĩnh trên `User` để ngăn bị đầu độc:

```bash
arp -s 10.96.3.20 3a:34:e9:49:83:e9
```

---

## 5. Danh sách chi tiết các ảnh cần chụp

### Phần 1: Triển khai và cấu hình hệ thống (8 ảnh)
1. **Ảnh 1 (`User`):** Chạy `ifconfig` trên `User` (thấy `10.96.3.10`, MAC `42:b5:d7:b6:2a:07`).
2. **Ảnh 2 (`Server`):** Chạy `ifconfig` trên `Server` (thấy `10.96.3.20`, MAC `3a:34:e9:49:83:e9`).
3. **Ảnh 3 (`Attacker`):** Chạy `ifconfig` trên `Attacker` (thấy `10.96.3.51`, MAC `e6:f0:bd:4a:fd:5d`).
4. **Ảnh 4 (`User -> Server`):** Chạy `ping -c 3 10.96.3.20` trên `User`.
5. **Ảnh 5 (`Attacker -> User`):** Chạy `ping -c 3 10.96.3.10` trên `Attacker`.
6. **Ảnh 6 (`Attacker -> Server`):** Chạy `ping -c 3 10.96.3.20` trên `Attacker`.
7. **Ảnh 7 (`User`):** Chạy `arp -n` trên `User` trước khi tấn công (`10.96.3.20` -> `3a:34:e9:49:83:e9`).
8. **Ảnh 8 (`Server`):** Chạy `arp -n` trên `Server` trước khi tấn công (`10.96.3.10` -> `42:b5:d7:b6:2a:07`).

### Phần 2: Kịch bản 1 — KB1 (2 ảnh)
9. **Ảnh 9 (Wireshark):** Chọn gói `ARP Reply` (`10.96.3.20 is at e6:f0:bd:4a:fd:5d`), mở rộng **Ethernet II** và **Address Resolution Protocol (reply)** ở khung dưới để thấy rõ `No.`, `Sender MAC/IP`, `Target MAC/IP`.
10. **Ảnh 10 (`User`):** Chạy `arp -n` trên `User` sau khi chạy `scenario1.py` (thấy `10.96.3.20` bị đổi thành MAC `e6:f0:bd:4a:fd:5d`).

### Phần 3: Kịch bản 3 — KB3 (6 ảnh)
11. **Ảnh 11 (Wireshark):** Danh sách các cặp gói `ARP Reply` lặp lại mỗi `0.5s` khi chạy `kb3_arp_poison.py`.
12. **Ảnh 12 (`User` & `Server`):** Chạy `arp -n` trên cả `User` và `Server` (cả hai đều trỏ MAC đối phương về `e6:f0:bd:4a:fd:5d`).
13. **Ảnh 13 (`User` trước tấn công):** Terminal `User` gửi `hello server` qua `nc 10.96.3.20 10101` (hoặc gói TCP trên `User`).
14. **Ảnh 14 (`Server` trước tấn công):** Terminal `Server` nhận nguyên văn `hello server` qua `nc -lp 10101` (hoặc gói TCP trên `Server`).
15. **Ảnh 15 (`User` sau tấn công):** Terminal `User` gửi `hello server` khi đang chạy `mitm.py`.
16. **Ảnh 16 (`Server` sau tấn công):** Terminal `Server` nhận được `HELLO SERVER`.

### Phần 4: Phòng chống tấn công (2 ảnh — nếu cần)
17. **Ảnh 17 (`User`):** Chạy `arp -s 10.96.3.20 3a:34:e9:49:83:e9` và `arp -n` (thấy cờ `CM`).
18. **Ảnh 18 (`User`):** Chạy lại `scenario1.py` trên `Attacker`, rồi chạy `arp -n` trên `User` (MAC của `Server` vẫn giữ nguyên `3a:34:e9:49:83:e9`).

---

## 6. Nội dung trả lời chi tiết và giải thích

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
- **Thay đổi thông điệp & giải thích:**
  - *Trước khi tấn công:* `Server` nhận nguyên vẹn thông điệp `User` gửi (vd: `hello server`).
  - *Sau khi tấn công:* Thông điệp `Server` nhận bị đổi thành chữ in hoa (`HELLO SERVER`).
  - *Giải thích:* Do ARP Cache Poisoning 2 chiều, lưu lượng TCP giữa `User` và `Server` đi qua `Attacker`. Trên `Attacker`, lệnh `sysctl net.ipv4.ip_forward=0` tắt chuyển tiếp tự động của kernel để gói gốc không đi thẳng tới `Server`. Script `mitm.py` bắt gói TCP chiều `User -> Server`, gọi `data.upper()` để đổi payload sang chữ hoa, xóa `IP.chksum` và `TCP.chksum` cũ để Scapy tính lại checksum hợp lệ rồi gửi tới `Server`. Chiều `Server -> User` được chuyển tiếp nguyên vẹn để duy trì phiên kết nối.

### Phòng chống tấn công (nếu có)
- **Lệnh trên `User`:** `arp -s 10.96.3.20 3a:34:e9:49:83:e9`
- **Kết quả & giải thích:** Tấn công không thành công trên `User` vì ánh xạ ARP tĩnh (cờ `CM` trong `arp -n`) không bị ghi đè bởi các gói `ARP Reply` giả mạo từ `Attacker`.

---

## 7. Quy cách nộp bài

- Báo cáo + các tệp lưu lượng `.pcap` (mỗi file không quá 5MB) nén thành tệp `.zip` theo định dạng:
  `STT_Hovaten_MSSV_Malop.zip` (ví dụ: `XX_NguyenVanPhuong_20235403_<Malop>.zip`).
