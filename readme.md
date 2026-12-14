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

- **Card mạng bridge trên máy host (Wireshark):** Thay đổi theo mỗi lần tạo lại mạng `net-10.96.3.0` (hiện tại là `br-a9ee650eda8a`). Kiểm tra nhanh bằng một trong các lệnh sau:
  ```bash
  docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}'
  # Hoặc xem Network ID rồi ghép tiền tố br- (vd: a9ee650eda8a -> br-a9ee650eda8a):
  docker network ls --filter name=net-10.96.3.0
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

> Nếu user chưa thuộc nhóm `wireshark` thì thêm `sudo` trước `wireshark`.

- **1. Kiểm tra tên card mạng bridge hiện tại:**
  ```bash
  docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}'
  # Hoặc xem Network ID rồi ghép tiền tố br-:
  docker network ls --filter name=net-10.96.3.0
  ```
  *(Thay kết quả `br-...` — hiện tại là `br-a9ee650eda8a` — vào `<br-interface>` ở các lệnh dưới, hoặc gán biến `BR_IF=$(docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}')` để dùng `$BR_IF`)*

- **2. Mở Wireshark bắt ngay cho Kịch bản 1 (lọc sẵn `arp`):**
  ```bash
  wireshark -i <br-interface> -k -Y "arp" &
  ```
- **3. Mở Wireshark bắt ngay cho Kịch bản 3 (lọc sẵn `arp` và lưu lượng `nc` cổng `10101`):**
  ```bash
  wireshark -i <br-interface> -k -Y "arp or tcp.port == 10101" &
  ```
- **4. Mở Wireshark bắt toàn bộ trên bridge và tự động lưu ra file `.pcapng`:**
  ```bash
  wireshark -i <br-interface> -k -w kb1_capture.pcapng &
  ```
- **5. Hoặc bắt nhanh bằng `tcpdump` trên host rồi mở lại bằng Wireshark:**
  ```bash
  sudo tcpdump -i <br-interface> -n -w capture.pcap
  ```

---

## 4. Hướng dẫn thực hiện từng bước (kèm bước chụp ảnh)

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

1. Kiểm tra IP/MAC trên từng container bằng `ifconfig`:
   - Trên `User`: chạy `ifconfig` -> **Chụp Ảnh 1** (thấy `10.96.3.10`, MAC `42:b5:d7:b6:2a:07`).
   - Trên `Server`: chạy `ifconfig` -> **Chụp Ảnh 2** (thấy `10.96.3.20`, MAC `3a:34:e9:49:83:e9`).
   - Trên `Attacker`: chạy `ifconfig` -> **Chụp Ảnh 3** (thấy `10.96.3.51`, MAC `e6:f0:bd:4a:fd:5d`).
2. Kiểm tra kết nối `ping` giữa các máy:
   - Trên `User`: chạy `ping -c 3 10.96.3.20` -> **Chụp Ảnh 4**.
   - Trên `Attacker`: chạy `ping -c 3 10.96.3.10` -> **Chụp Ảnh 5**.
   - Trên `Attacker`: chạy `ping -c 3 10.96.3.20` -> **Chụp Ảnh 6**.
3. Kiểm tra bảng ARP ban đầu:
   - Trên `User`: chạy `arp -n` -> **Chụp Ảnh 7** (`10.96.3.20` -> `3a:34:e9:49:83:e9`).
   - Trên `Server`: chạy `arp -n` -> **Chụp Ảnh 8** (`10.96.3.10` -> `42:b5:d7:b6:2a:07`).

### Kịch bản 1 (KB1): ARP Cache Poisoning cơ bản

1. Trên máy host, kiểm tra tên bridge (`docker network inspect net-10.96.3.0 --format 'br-{{slice .Id 0 12}}'`) rồi mở Wireshark:
   ```bash
   wireshark -i <br-interface> -k -Y "arp" &
   ```
2. Trên container `Attacker`, chạy script tấn công:
   ```bash
   python3 /attack/scenario1.py
   ```
3. Dừng bắt gói trên Wireshark, chọn gói `ARP Reply` (`10.96.3.20 is at e6:f0:bd:4a:fd:5d`), mở rộng **Ethernet II** và **Address Resolution Protocol (reply)** ở khung dưới -> **Chụp Ảnh 9** *(và ghi lại số `No.` để điền vào báo cáo)*.
4. Trên `User` (và `Server`), kiểm tra bảng ARP:
   ```bash
   arp -n
   ```
   -> **Chụp Ảnh 10** (`User` bị đổi `10.96.3.20` sang MAC `e6:f0:bd:4a:fd:5d`).
5. Lưu file `.pcapng` / `.pcap` trên Wireshark (tùy chọn lưu kết quả).

### Kịch bản 3 (KB3): Man-in-the-Middle (MITM)

1. Trên `User` (Terminal 1), bắt lưu lượng:
   ```bash
   tcpdump -i eth0 -n -w /tmp/user_kb3.pcap
   ```
2. Trên `Server` (Terminal 1), bắt lưu lượng:
   ```bash
   tcpdump -i eth0 -n -w /tmp/server_kb3.pcap
   ```
3. Trên máy host, mở Wireshark bắt gói (dùng `<br-interface>` vừa kiểm tra):
   ```bash
   wireshark -i <br-interface> -k -Y "arp or tcp.port == 10101" &
   ```
4. Trên `Server` (Terminal 2), mở cổng lắng nghe:
   ```bash
   nc -lp 10101
   ```
5. Trên `User` (Terminal 2), kết nối tới `Server` và gửi thử thông điệp **trước khi tấn công** (vd: `hello server`):
   ```bash
   nc 10.96.3.20 10101
   ```
   - **Chụp Ảnh 13:** Terminal `User` gửi `hello server` (hoặc gói TCP trên `User`).
   - **Chụp Ảnh 14:** Terminal `Server` nhận nguyên văn `hello server` (hoặc gói TCP trên `Server`).
6. Trên `Attacker` (Terminal 1), tắt IP forwarding và chạy đầu độc ARP liên tục:
   ```bash
   sysctl net.ipv4.ip_forward=0
   python3 /attack/kb3_arp_poison.py
   ```
7. Trên Wireshark (lọc `arp`), thấy các cặp gói `ARP Reply` gửi liên tục mỗi `0.5s` -> **Chụp Ảnh 11**.
8. Trên `User` và `Server` (mở terminal phụ), kiểm tra bảng ARP:
   ```bash
   arp -n
   ```
   -> **Chụp Ảnh 12** (cả hai máy đều trỏ MAC đối phương về `e6:f0:bd:4a:fd:5d`).
9. Trên `Attacker` (Terminal 2), chạy script MITM:
   ```bash
   python3 /attack/mitm.py
   ```
10. Trên `User`, nhập lại thông điệp chữ thường (vd: `hello server`) và quan sát kết quả bên `Server` (`HELLO SERVER`):
    - **Chụp Ảnh 15:** Terminal `User` gửi `hello server` (hoặc gói TCP trên `User`).
    - **Chụp Ảnh 16:** Terminal `Server` nhận `HELLO SERVER` (hoặc gói TCP trên `Server`).
11. Dừng `tcpdump` trên `User` và `Server`, copy file `.pcap` ra máy host nếu cần:
    ```bash
    docker cp User:/tmp/user_kb3.pcap ./
    docker cp Server:/tmp/server_kb3.pcap ./
    ```

### Phòng chống tấn công (nếu bài thi yêu cầu thêm)

1. Trên `User`, thiết lập ánh xạ ARP tĩnh rồi kiểm tra lại bằng `arp -n`:
   ```bash
   arp -s 10.96.3.20 3a:34:e9:49:83:e9
   arp -n
   ```
   -> **Chụp Ảnh 17** (thấy cờ `CM` ở dòng `10.96.3.20`).
2. Trên `Attacker`, chạy lại tấn công:
   ```bash
   python3 /attack/scenario1.py
   ```
3. Trên `User`, kiểm tra lại bảng ARP bằng `arp -n` -> **Chụp Ảnh 18** (`10.96.3.20` vẫn giữ nguyên MAC thật `3a:34:e9:49:83:e9`).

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
