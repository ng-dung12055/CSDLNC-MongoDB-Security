| Mã | Tấn công | C0 | C1 | C2 | C3 | C4 | C5 |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| A1 | Đọc dữ liệu không xác thực | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A2 | Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection) | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A3 | Nhân viên quyền thấp đọc citizenId/salary/bankAccount | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A4 | Nghe lén đường truyền (passive on-path) | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A6 | Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A7 | Server-side JavaScript injection ($where) | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| A8 | NoSQL operator injection ({"$ne": null}) qua API | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| A9 | Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa) | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| | **Số tấn công bị chặn** | **0/9** | **1/9** | **2/9** | **3/9** | **6/9** | **9/9** |
