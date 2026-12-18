# Bản ghi thao tác của Claude ngày 17/12/2026

Bản ghi này phục vụ việc đối chiếu độc lập. Thư mục dự án không dùng git, nên không có diff. Bản ghi liệt kê mọi tệp Claude đã đọc, tạo, sửa hoặc khiến bị ghi đè, kèm mã băm SHA-256 (16 ký tự đầu) và thời gian sửa theo giờ máy (UTC+7) tại thời điểm lập bản ghi. Mọi đường dẫn tính từ `D:\Ths\CSDLNCV2`.

**Bản ghi có hai đợt.**
- Mục 1–6 là đợt 1 (đến khoảng 19:25). Mã băm trong các mục này là mã băm lúc đó; một số tệp đã thay đổi ở đợt 2.
- Mục 7–10 là đợt 2 (khoảng 20:00–20:35), sửa theo kết quả đối chiếu của Codex và Antigravity.
- Bản đợt 1 của tệp này, của đề cương và của prompt được lưu nguyên ở `_luu_tru_claude/2026-12-17-ban-1/`.

## 1. Tài liệu đã đọc (không sửa)

| Tệp | Cách đọc | Giới hạn |
|---|---|---|
| `CSDLNC_MongoDB_Security_v3.0.docx` | Trích toàn bộ đoạn văn và bảng theo thứ tự bằng python-docx | Không xem nội dung ảnh. Số trang lấy từ mục lục lưu sẵn trong tệp, chưa đối chiếu PDF. |
| `Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx` | Cùng cách trích | Văn bản trích ra trùng từng byte với v3.0. Chưa so chi tiết định dạng. |
| `C:\Users\hoang\Downloads\CH14CSDLNC_HoanThien_v2.docx` (báo cáo Cassandra) | Cùng cách trích | Đọc cấu trúc, Chương 1, 3, 5. Không tìm thấy rubric. |
| Một số CSV/JSON trong `MongoDB/benchmark/` | Đọc trực tiếp | Chỉ đọc các tệp được dẫn trong `DE_CUONG_BAN_MOI.md` |
| `MongoDB/scripts/**`, `MongoDB/docker/shared/init-rbac.js` | Đọc trực tiếp | — |

Script trích văn bản nằm ở thư mục tạm của phiên làm việc. Bên đối chiếu nên tự trích lại, không dựa vào bản trích của Claude.

## 2. Tệp Claude tạo mới

| Tệp | Nội dung | Mã băm | Sửa lúc |
|---|---|---|---|
| `DE_CUONG_BAN_MOI.md` | Đề cương đã duyệt: phần A, B, C, kết quả WP1–WP5 | 1F66FF411302A747 | 17/12 19:25 |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | Script thử quyền ghi của hr_staff trên C5 (WP1–WP5) | 1F3DD457ABDC943A | 17/12 19:23 |
| `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` | Kết quả WP1–WP5 **sau khi sửa** (generatedAt 2026-12-17T12:24:11.732Z): cả 5 REJECTED | 0F7BC415F40FD958 | 17/12 19:24 |
| `MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/` | Ma trận tấn công chỉ chạy C5, sau khi sửa (generatedAt 2026-12-17T12:24:41.718Z), kèm `datasets/C5-10000.json` | attack-matrix.json: 208804B96427FFD0 | 17/12 19:24 |
| `MongoDB/benchmark/extension/_archive/2026-12-17-truoc-sua-hr_staff/` | Bản sao bằng chứng trước khi sửa: `security/`, `attack-matrix/`, `security-write-probes/` | xem mục 4 | — |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Bản ghi này | — | — |
| `PROMPT_DOI_CHIEU.md` | Prompt cho Codex và Antigravity | — | — |

## 3. Tệp Claude sửa

### `MongoDB/docker/shared/init-rbac.js` (mã băm sau khi sửa: FDC52FA7E4B319DC, sửa lúc 17/12 19:23)

Chỉ nhánh `hardened` (C5) của role `hr_staff` thay đổi. Nhánh C0–C4 giữ nguyên.

Trước khi sửa (dòng 60–64):

```js
    ? [
        directory,
        { resource: { db: "secure_hr_db", collection: "employees" }, actions: ["insert", "update"] },
        { resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
      ]
```

Sau khi sửa:

```js
    ? [
        // C5 (revised 17/12/2026): no insert/update on the base employees collection.
        // ... (4 dòng chú thích)
        directory,
        { resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
      ]
```

### `MongoDB/scripts/security/run-c5-write-probes.mjs` (tệp của Claude, sửa hai lần sau lần chạy đầu)

1. **Sau lần chạy thứ nhất:** thêm hàm `describeDecrypt`. Lần chạy đầu ghi "hr_manager decrypt unexpectedly succeeded" cho WP1 và WP2. Kiểm tra riêng cho thấy `ClientEncryption.decrypt` trả lại nguyên một BinData subtype 6 không nhận ra, thay vì báo lỗi: 5/5 mẫu ngẫu nhiên đều trả lại nguyên, còn mẫu có byte đầu 1 hoặc 2 thì báo lỗi "not all keys requested were satisfied". **Kết quả của lần chạy thứ nhất không được lưu riêng**, vì lần chạy thứ hai đã ghi đè.
2. **Trước khi chạy lại sau khi sửa:** hàm `record` coi `REJECTED` là kết quả an toàn cho mọi phép thử. Trước đó, WP5 bị từ chối sẽ bị đánh dấu nhầm là lỗ hổng.

## 4. Tệp bị ghi đè hoặc khôi phục do các lệnh Claude chạy

| Tệp | Điều đã xảy ra | Mã băm hiện tại |
|---|---|---|
| `MongoDB/benchmark/extension/security/security-test-results-C5.json` và `.csv`, `security/C5/*` | Bị ghi đè bởi `npm run security:test:c5` sau khi sửa (generatedAt 2026-12-17T12:24:05.971Z, 22/22 PASS). Bản trước (generatedAt 2026-12-17T08:22:07Z) nằm trong `_archive/.../security/`. | hiện tại 677BDAC5294D55F8; bản lưu trữ 07B06EAF198127BD |
| `MongoDB/benchmark/extension/attack-matrix/` | Bị lệnh `security:attack-matrix -- C5` ghi đè. Claude chép kết quả mới sang `attack-matrix-c5-sau-sua/`, rồi khôi phục thư mục gốc từ `_archive`. | attack-matrix.json 128A6BAF4BCE6292, trùng bản lưu trữ, generatedAt 2026-11-26T20:38:22.788Z |
| `MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/datasets/` | Lúc chép thư mục có kèm C0–C4-10000.json cũ. Claude đã xóa năm tệp này, chỉ giữ C5-10000.json mới. | — |
| `MongoDB/benchmark/datasets/C5-10000.json` | Bị ghi đè sau mỗi lần `npm run seed -- C5` (ba lần). Checksum logic vẫn là `78dec25ca9ceb4b4…`. | 01BBF36B7225BF5A |
| `MongoDB/logs/security-events.jsonl` | Được ghi thêm sự kiện khi chạy SEC01–SEC22 | — |
| `_archive/.../security-write-probes/c5-write-probes.json` | Kết quả WP1–WP5 **trước khi sửa**, lần chạy thứ hai (generatedAt 2026-12-17T12:18:56.093Z): ACCEPTED, ACCEPTED, ACCEPTED, REJECTED, NO_MATCH | 6CEA46905477D7F8 |

## 5. Lệnh đã chạy trên lab, theo thứ tự

1. `node scripts/security/run-c5-write-probes.mjs` trên container C5 đang chạy sẵn (lần 1, rồi lần 2 sau khi sửa phép kiểm). Mỗi lần tạo 5 document canary và xóa hết; số employee giữ ở 10.000.
2. Sửa `init-rbac.js`.
3. Sao lưu vào `_archive/2026-12-17-truoc-sua-hr_staff/`.
4. `npm run lab:up -- C5 --fresh`, rồi `npm run seed -- C5`.
5. `npm run security:test:c5`: 22/22 PASS.
6. `node scripts/security/run-c5-write-probes.mjs`: 0/5 lỗ hổng; 4 canary được tạo và xóa (WP1 bị từ chối nên không tạo document).
7. `npm run security:attack-matrix -- C5`: 9/9 bị chặn. Script tự gỡ container C5 khi chạy xong.
8. Chép kết quả sang `attack-matrix-c5-sau-sua/` và khôi phục `attack-matrix/`.
9. `npm run lab:up -- C5 --fresh`, rồi `npm run seed -- C5`, để trả lab về trạng thái đang chạy như lúc bắt đầu.

## 6. Nhận định Claude đưa ra cần được kiểm chứng

| Mã | Nhận định | Căn cứ Claude dùng |
|---|---|---|
| N1 | Phần chữ của bản Định dạng trùng hoàn toàn với v3.0 | So mã băm của hai bản trích |
| N2 | Không file nào có rubric; phiếu chấm chỉ có ô trống | Tìm từ khóa và đọc phần đầu ba file |
| N3 | Số trang trong phần B lấy từ mục lục lưu sẵn của v3.0 | Trường TOC trong v3.0 |
| N4 | RCBD cho RBAC +8,963% nếu tính theo trung bình; CI95 theo p50 là [0,21; 1,09]% | `extension/rcbd/rcbd-layer-summary.csv` |
| N5 | Hàng C4/C0 của Bảng 6.5 dùng Bonferroni trong 8 workload, không phải Holm | `rcbd-analysis.json` → `methodology.multipleComparisons`; `rcbd-tests.csv` cột `includedInHolmFamily` |
| N6 | Throughput trong Bảng 5.9 lệch với `statistical-layer-summary.csv` | So trực tiếp |
| N7 | Tỉ lệ nạp QE khoảng 210 và dung lượng khoảng 17,47 lần | `replica-qe.json` → `seed.*.durationMs`, `storage.*` |
| N8 | Không có SEC nào kiểm tra `disabledProtocols: TLS1_0,TLS1_1` | Danh sách SEC trong `run-security-tests.mjs` |
| N9 | Trước khi sửa, hr_staff ở C5 làm giả, ghi đè và tráo được ciphertext (WP1–WP3) | `_archive/.../c5-write-probes.json` |
| N10 | Tráo được ciphertext vì ba trường dùng chung một DEK và ciphertext CSFLE không gắn với tên trường | `scripts/lib/encryption.mjs` (một `keyAltName`), kết quả WP3 |
| N11 | `ClientEncryption.decrypt` trả lại nguyên BinData subtype 6 không nhận ra, thay vì báo lỗi | Kiểm tra riêng ở mục 3; chưa đối chiếu tài liệu libmongocrypt |
| N12 | Ở C4, hr_staff cũng có `insert`/`update` trên `employees`, nên lỗ hổng có thể đã có từ C4 | `init-rbac.js` nhánh không hardened. **Chưa chạy WP trên C4.** |
| N13 | RCBD đo bằng tài khoản `app`, nên việc sửa quyền hr_staff không làm thay đổi kết quả RCBD | `benchmark/scripts/run-randomized-blocks.mjs:82` |
| N14 | Sau khi sửa, SEC01–SEC22 vẫn 22/22, WP1–WP5 bị chặn hết, cột C5 của ma trận vẫn 9/9 | Các tệp ở mục 2 và 4 |

## 7. Đợt 2: tệp Claude tạo, sửa hoặc sao lưu

Đợt 2 bắt đầu sau khi Claude đọc [DOI_CHIEU_CODEX.md](DOI_CHIEU_CODEX.md) và [DOI_CHIEU_ANTIGRAVITY.md](DOI_CHIEU_ANTIGRAVITY.md). Nhóm duyệt các mặc định sau:
- Giữ cách (a).
- Ghi CVE vào báo cáo, không nâng cấp thư viện.
- Không chạy WP trên C4.
- Không khẳng định trình tự thời gian A3 → C5.
- Dẫn SEC C4 theo v3.0 và ghi rõ tệp hiện có sinh ngày 17/12.

Chi tiết các quyết định nằm ở `DE_CUONG_BAN_MOI.md`, mục "Quyết định đã chốt".

| Tệp | Thao tác | Mã băm sau thao tác | Giờ máy |
|---|---|---|---|
| `_luu_tru_claude/2026-12-17-ban-1/DE_CUONG_BAN_MOI.md` | Bản sao đợt 1 của đề cương, chép trước khi sửa | 1F66FF411302A747 (trùng mã băm đợt 1 ở mục 2) | — |
| `_luu_tru_claude/2026-12-17-ban-1/NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Bản sao đợt 1 của bản ghi này | 2A9E1578B2E9F5BB | — |
| `_luu_tru_claude/2026-12-17-ban-1/PROMPT_DOI_CHIEU.md` | Bản sao prompt đợt 1 | E2AAF5D9AE5A5667 | — |
| `MongoDB/benchmark/extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/c5-write-probes.json` | Bản sao kết quả WP sau sửa RBAC, script bản 1, chép trước khi chạy bản 2 | 0F7BC415F40FD958 (trùng mã băm ở mục 2) | — |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | Viết lại thành bản 2 (mục 8) | A47B882089AC8DEC | 17/12 20:23 |
| `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` | Bị bản 2 ghi đè, generatedAt 2026-12-17T13:23:48.430Z | 214A4F70B6490CDC | 17/12 20:23 |
| `DE_CUONG_BAN_MOI.md` | Viết lại thành bản 2. Có bảng "Thay đổi so với bản 1" ở cuối tệp. | 649B744ACCBC8DA0 | 17/12 20:30 |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Thêm ghi chú đầu tệp và mục 7–10 | — | — |
| `PROMPT_DOI_CHIEU_V2.md` | Prompt đối chiếu đợt 2 | — | — |
| `MongoDB/scripts/security/.tmp-scan.mjs` | Script tạm quét 256 byte đầu (mục 9). Đã tạo, chạy rồi xóa trước khi bắt đầu đợt 2. | Không còn | — |

Đợt 2 không sửa `init-rbac.js`. Đợt 2 không chạy SEC, ma trận tấn công, seed hay benchmark. Đợt 2 không dựng lại container nào. Container `mongodb-security-c5` vẫn chạy từ cuối đợt 1. `MongoDB/logs/security-events.jsonl` không được ghi thêm ở đợt 2: dòng cuối vẫn là SEC22 lúc 12:24:05.969Z.

## 8. Script WP bản 2

Các thay đổi so với bản 1, theo góp ý của Codex (T07, T14) và Antigravity (vấn đề 1):

1. **Phân loại kết quả.** Chỉ lỗi server có `code` 13 (Unauthorized) mới được tính là `REJECTED`. Lỗi khác là `ERROR` (không kết luận được) và bị tính `secure: false`. Ghi được thực thi nhưng `modifiedCount` = 0 là `NOT_APPLIED`.
2. **Ciphertext giả tất định.** 96 byte ngẫu nhiên, byte đầu ép về 0x00. 0x00 không phải subtype blob FLE nào, nên trên libmongocrypt < 1.20.5 luôn được trả lại nguyên.
3. **Thêm WP1b**, insert BinData subtype 0.
4. **Metadata.**
   - Sửa chuỗi `attacker` theo quyền sau ngày 17/12.
   - Thêm các khóa `scriptRevision`, `libmongocryptVersion` (đọc từ `MongoCrypt.libmongocryptVersion`, ra 1.20.1), `classification`, `forgedCiphertext`, `wp5Assumption`.
5. **Ghi mã lỗi.** Chi tiết của mỗi phép thử có kèm mã lỗi.

Lệnh đã chạy, trên container C5 đang chạy sẵn, từ `MongoDB/`: `node scripts/security/run-c5-write-probes.mjs`.

Kết quả:
- 6/6 bị từ chối với code 13 (WP1, WP1b, WP2, WP3, WP4, WP5).
- 0/6 không an toàn.
- 4 canary được tạo và xóa. Số employee là 10.000 trước và sau.

Trong thông báo lỗi của WP1b, server in lại nội dung BinData subtype 0 (byte ngẫu nhiên của canary). Đây không phải dữ liệu thật.

## 9. Kiểm chứng lại nhận định N11 (trước đợt 2)

Antigravity báo rằng con số "2/256" ở đợt 1 là sai. Claude đã tự quét lại:
- **Cách quét:** gọi `ClientEncryption.decrypt` qua hr_manager trên C5, lần lượt với 256 giá trị byte đầu của một BinData subtype 6 dài 96 byte. Dùng script tạm `.tmp-scan.mjs`, đã xóa sau khi chạy.
- **Kết quả:** 245/256 trả lại nguyên, 11/256 gây lỗi (byte 1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17). Khớp với Antigravity.
- **CVE:** tra cứu xác nhận đây là CVE-2026-106434 (MONGOCRYPT-966). Lỗi được vá từ libmongocrypt 1.20.5. Nguồn: https://security-tracker.debian.org/tracker/CVE-2026-106434 và https://app.opencve.io/cve/CVE-2026-106434.

## 10. Đính chính các nhận định ở mục 6 và ghi chú bổ sung

| Mã | Đính chính |
|---|---|
| N3 | Số trang trong đề cương bản 2 đã chuyển sang số trang PDF theo đối chiếu của Codex |
| N11 | Đúng trên libmongocrypt 1.20.1. Đây là lỗ hổng đã công bố (CVE-2026-106434), không phải hành vi chuẩn. Xác suất lỗi khi byte ngẫu nhiên là 11/256; con số "1 hoặc 2, khoảng 2/256" ở mục 3 là sai. |
| N12 | Chỉ là quyền trong cấu hình. Không có bằng chứng hành vi trên C4; nhóm quyết định không chạy WP trên C4. |
| N13 | Đúng về kỹ thuật, nhưng phải ghi kèm phạm vi: RCBD chạy ngày 26/11 trên RBAC trước sửa, và không đo đường truy cập của hr_staff/auditor |
| Mục 3, ý 1 | Câu "5/5 mẫu ngẫu nhiên đều trả lại nguyên" chỉ là quan sát trên 5 mẫu. Xác suất đúng ở mục 9. |
| Đề cương đợt 1 | Có các câu sai hoặc vượt bằng chứng: "không phục vụ nghiệp vụ hợp lệ nào", "đã có từ C4", "±3%", "350/800 run ngắn hơn một chu kỳ", "QE chỉ chạy trên replica set". Tất cả đã sửa trong bản 2. |

**32 tệp có mtime 17/12 từ 14:47 đến 15:25 không do Claude sửa trong phiên này.**
- Codex liệt kê các tệp này ở DOI_CHIEU_CODEX.md, mục 4. Trong số đó có `.env`, `certs/generated/*`, `keys/generated/local-master-key.bin`, kết quả SEC C4 trong `benchmark/summary/`, `benchmark/datasets/C4-10000.json`, `scripts/demo.mjs`, `package.json`, `docs/DEMO.md`, `docs/CAU_HOI_BAO_VE.md`, `logs/demo/*` và ảnh demo.
- Theo ngữ cảnh mà Claude được cung cấp, đó là việc của một phiên làm việc trước (chuẩn bị demo). Claude không có bản ghi lệnh của phiên đó, nên không xác minh được ai hay công cụ nào đã chạy.
- Hệ quả: tệp kết quả SEC01–SEC15 của C4 ngày 22/08 không còn trong thư mục. Tệp hiện có sinh lúc 2026-12-17T07:48:22.165Z, 15/15 PASS.
- Claude không đọc nội dung `.env`, khóa hay private key.
