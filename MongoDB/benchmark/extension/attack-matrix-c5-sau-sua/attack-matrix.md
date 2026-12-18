| Mã | Tấn công | C5 |
|---|---|:-:|
| A1 | Đọc dữ liệu không xác thực | ✓ bị chặn |
| A2 | Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection) | ✓ bị chặn |
| A3 | Nhân viên quyền thấp đọc citizenId/salary/bankAccount | ✓ bị chặn |
| A4 | Nghe lén đường truyền (passive on-path) | ✓ bị chặn |
| A5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | ✓ bị chặn |
| A6 | Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth | ✓ bị chặn |
| A7 | Server-side JavaScript injection ($where) | ✓ bị chặn |
| A8 | NoSQL operator injection ({"$ne": null}) qua API | ✓ bị chặn |
| A9 | Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa) | ✓ bị chặn |
| | **Số tấn công bị chặn** | **9/9** |
