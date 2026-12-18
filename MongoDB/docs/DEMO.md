# Kịch bản demo khi bảo vệ (khoảng 10 phút)

## Chuẩn bị trước buổi bảo vệ (làm ở nhà, 5 phút)

1. Mở Docker Desktop, chờ biểu tượng chuyển sang "Engine running".
2. Mở terminal trong thư mục `MongoDB`, chạy thử một lần:
   ```powershell
   npm run demo -- C3 C5 --auto
   ```
   Thấy bảng tổng kết `3/9` và `9/9` là máy đã sẵn sàng.
3. Mở sẵn các file sau để chiếu khi cần:
   - `docker/c3/mongod.conf` và `docker/c5/mongod.conf` (so sánh cấu hình)
   - `benchmark/extension/charts/attack-matrix.png` (ma trận tấn công đầy đủ C0–C5)
   - `benchmark/charts/average-latency-c0-c4.png` (chi phí hiệu năng)
4. Phóng to chữ terminal (Ctrl + =) để hội đồng đọc được.

## Trình tự demo

| Bước | Làm gì | Nói gì |
|---|---|---|
| 1 | Chiếu `docker/c3/mongod.conf` cạnh `docker/c5/mongod.conf` | "Mỗi cấu hình là một container riêng, cùng dữ liệu 10.000 nhân viên giả, chỉ khác lớp bảo mật." |
| 2 | Chạy `npm run demo` (mặc định C3 rồi C5) | "Đây là C3: đã có mật khẩu, phân quyền và TLS, tức là cấu hình mà nhiều hệ thống coi là đủ an toàn." |
| 3 | Nhấn Enter qua từng tấn công A1–A9 trên C3 | Nhấn mạnh **A3** (nhân viên đọc được lương), **A5** (DBA đọc được), **A6** (trộm ổ đĩa đọc được hết dù có mật khẩu). |
| 4 | Demo tự chuyển sang C5, nhấn Enter qua lại các tấn công | Ở **A5** chỉ ra: root chỉ thấy `Binary(subtype 6)`, còn ứng dụng có khóa vẫn giải mã được lương. Ở **A8**: tra cứu hợp lệ vẫn chạy. |
| 5 | Bảng tổng kết 3/9 → 9/9 | "C5 chặn đủ 9 tấn công. Theo benchmark RCBD, chi phí thêm so với C4 không phân biệt được với 0 (−0,31%)." |
| 6 | (Tuỳ chọn) chiếu biểu đồ hiệu năng | "Lớp tốn nhất là mã hóa trường, khoảng 11–18% trên máy thứ hai; TLS khoảng 3–4%." |

Muốn demo đủ cả bậc không bảo mật: `npm run demo -- C0 C3 C5` (thêm khoảng 20 giây).

## Các lệnh hữu ích

| Lệnh | Tác dụng |
|---|---|
| `npm run demo` | Demo C3 rồi C5, dừng chờ Enter sau mỗi tấn công |
| `npm run demo -- C0 C3 C5` | Demo 3 cấu hình |
| `npm run demo -- C5 --reuse` | Dùng container C5 đang chạy, không dựng lại |
| `npm run demo -- C3 C5 --auto` | Chạy liền không dừng (để kiểm tra trước) |
| `npm run security:test:c5` | 22 test SEC01–SEC22 trên C5 (cần C5 đang chạy) |
| `npm run lab:down` | Tắt mọi container của lab |

Demo không ghi gì vào `benchmark/`; số liệu của báo cáo được giữ nguyên.

## Nếu sự cố

- **Docker không chạy / lỗi mạng**: chiếu `benchmark/extension/attack-matrix/attack-matrix.md` và hình `attack-matrix.png`, đó là kết quả của chính các tấn công này trên cả 6 cấu hình.
- **Cổng 27017 bị chiếm**: `$env:MONGO_HOST_PORT=27027` rồi chạy lại.
- **Báo thiếu `.env` hoặc chứng thư**: `npm run lab:env` và `npm run lab:certs`.
