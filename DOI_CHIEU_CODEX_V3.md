# Đối chiếu độc lập đợt 3 của Claude

Thư mục `D:\Ths\CSDLNCV2`. Nguồn đích là [nhật ký mục 11–14](NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md), [đề cương bản 3](DE_CUONG_BAN_MOI.md), các bản lưu và [báo cáo Codex đợt 2](DOI_CHIEU_CODEX_V2.md). Kiểm tĩnh mã và đối chiếu kết quả đã lưu. Không chạy WP, scan hay WPM, không kết nối MongoDB, không dựng C4, không đọc nội dung `.env`, `keys/` hoặc private key. Kiểm Docker chỉ đọc trạng thái container.

**Kết luận ngắn.** Có thể bắt đầu viết các phần ổn định của Chương 4–5. Trước khi dùng bản 3 làm nguồn chốt cho mục 5.2/5.4, cần chỉnh các nhận định ở mục 6. Hash công bố đều khớp và bản lưu khớp đợt 2. E13 ghi 12/12 `REJECTED` code 13. E14 có đúng 245/11 cho mỗi kiểu đệm, nhưng script chỉ kiểm kiểu `Binary`, chưa kiểm hai dãy byte có trùng nhau. E15 ghi 14/14 `RISK_CONFIRMED` trên canary thuộc **hai vai trò đã thử**. Hai tệp ghi cleanup giữ 10.000 bản ghi, chưa có số đếm canary trực tiếp của lượt đối chiếu này. Trong lúc kiểm, đề cương ở thư mục gốc đổi sang **bản 3.1**. Các vị trí dòng dưới đây vẫn dẫn **bản 3** đã được xác nhận hash tại `_luu_tru_claude/2026-12-17-ban-3/`. Đối chiếu chênh lệch bản 3.1 ở mục 7.

**Quy ước.** `NK` là nhật ký, `ĐC` là đề cương bản 3, `R2` là báo cáo Codex đợt 2, `W` là Word v3.0, `P` là PDF Định dạng, `BM` là `MongoDB/benchmark/`, `EXT` là `BM/extension/`, `WP`, `SCAN`, `WPM` và `LIB` lần lượt là các tệp `MongoDB/scripts/security/run-c5-write-probes.mjs`, `MongoDB/scripts/security/scan-decrypt-passthrough.mjs`, `MongoDB/scripts/security/run-c5-privileged-write-probes.mjs` và `MongoDB/scripts/security/lib/probe-common.mjs`. `E13–E15` là ba JSON trong `EXT/security-write-probes/`, định danh đầy đủ trong bảng hash. Đối chiếu kết quả lưu khác với tái hiện trên lab.

## 1. Tệp và thao tác đợt 3

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| F01 | 12 tiền tố SHA-256 ở bảng mục 11 | NK 190–205 | Tính SHA-256 trên từng tệp có tên rõ, bảng dưới | Khớp | Hai tệp NK hiện tại và prompt V3 không có mốc so ở NK, ghi SHA-256 tính được để đối chiếu sau. |
| F02 | Bản sao đợt 2 và E12 archive là đúng bản | NK 192–195 | `_luu_tru_claude/2026-12-17-ban-2/` và `EXT/_archive/2026-12-17-wp-script-ban-2/c5-write-probes.json`; bảng SHA R2 | Khớp | Đề cương, NK, prompt V2 và JSON E12 đều khớp mã đợt 2. Prompt gốc V2 còn trùng byte với bản lưu. |
| F03 | Chỉ bổ sung ghi chú đầu và mục 11–14 vào NK | NK 8,180–256 | So dòng trước §11 với bản NK trong `_luu_tru_claude/2026-12-17-ban-2/` | Khớp | Mục 1–10 không đổi phần nội dung. |
| F04 | RBAC không đổi, log không thêm SEC22 mới | NK 207–210 | `MongoDB/docker/shared/init-rbac.js`, SHA-256; `MongoDB/logs/security-events.jsonl:85`, `timestamp`, dấu `SEC22`; hash R2 B1 | Khớp | RBAC `FDC52FA7E4B319DC…`; log giữ 85 dòng, dòng cuối `2026-12-17T12:24:05.969Z`. SHA-256 log cũng trùng mốc đợt 2. |
| F05 | Giữ kết quả SEC, hai ma trận và seed; không dựng lại C5 | NK 207–210 | Hash `EXT/security/security-test-results-C5.json`, `EXT/attack-matrix/attack-matrix.json`, `EXT/attack-matrix-c5-sau-sua/attack-matrix.json`, `BM/datasets/C5-10000.json`; Docker `State.StartedAt` | Khớp | Các tệp kiểm có hash cũ. C5 đang chạy, thời điểm bắt đầu `2026-12-17T12:25:00.411215809Z`. Đây là bằng chứng về tệp hiện tại và container hiện tại, không phải log toàn bộ lệnh đã chạy. |
| F06 | Toàn bộ những tệp mtime sau 20:35 | NK 190–205 | Quét `D:/Ths/CSDLNCV2` với `os.walk`, bỏ `node_modules`; mục 5.1 | Lệch | Có 2 báo cáo V2 làm đầu vào trước đợt 3 không có hàng trong bảng §11. Không gán thao tác ghi hai báo cáo này cho Claude. |
| F07 | Lượt WP đầu, lượt WPM hỏng, số dọn sau các lượt và lịch sử lệnh đầy đủ | NK 223–232,245–249,256 | Archive E12; E13/E15 hiện tại, script hiện tại; không có stdout hay output riêng của các lượt hỏng | Không xác minh được | Validator hiện tại có quy tắc mã employee phù hợp lời kể về WPM hỏng. Tách “theo NK” cho các lượt hỏng, lượt đếm riêng và chi tiết lỗi không lưu, khỏi kết quả E13/E15. |

### SHA-256 đầy đủ

| Tệp | Tiền tố NK hoặc mốc so | SHA-256 tính lại |
|---|---|---|
| `_luu_tru_claude/2026-12-17-ban-2/DE_CUONG_BAN_MOI.md` | `649B744ACCBC8DA0` | `649B744ACCBC8DA06CFD2B9C4B27287DB3582A7F59AE9E4316BD9E81C48E5423` |
| `_luu_tru_claude/2026-12-17-ban-2/NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | `4EB04651396DDCA1` | `4EB04651396DDCA10EE638E1E2D537A4C131BF60D794D2FDC5947683CD0F69B0` |
| `_luu_tru_claude/2026-12-17-ban-2/PROMPT_DOI_CHIEU_V2.md` | `B4EC06273D7DB568` | `B4EC06273D7DB568FFA0FA50A63E3A5544D8E497F47B851970D009FA452C99F8` |
| `EXT/_archive/2026-12-17-wp-script-ban-2/c5-write-probes.json` | `214A4F70B6490CDC` | `214A4F70B6490CDC0FEFB87B22B0D7AB4FE3714ACA24A358FB483DB76019DF80` |
| `MongoDB/scripts/security/lib/probe-common.mjs` | `A6799DDC5CC2E8FB` | `A6799DDC5CC2E8FB3B85B1E3E1DE1EFF6BEF5BBF9AB40A86B0D0DAAA4D987E97` |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | `2CB94989F6148038` | `2CB94989F6148038A79288C959DAC6653802CD7050963A42EC99E60DE1DB5FB8` |
| `MongoDB/scripts/security/scan-decrypt-passthrough.mjs` | `38A83207B317110D` | `38A83207B317110DE16CE4FD2292BC71DAC01E319F4087A43F6CDEBAE42FC59B` |
| `MongoDB/scripts/security/run-c5-privileged-write-probes.mjs` | `C0102A6D9E5E4705` | `C0102A6D9E5E47059075A3A8C846B0776876A51E9242676FDE27B9F123252F00` |
| `EXT/security-write-probes/c5-write-probes.json` | `220FD4380DBE83CB` | `220FD4380DBE83CB888A3C833FA45B371ADCF45A369D30F8ECD76B83A165B124` |
| `EXT/security-write-probes/decrypt-passthrough-scan.json` | `3D271AB84DDBDAD3` | `3D271AB84DDBDAD39F12A6B5A9A8E428CCE0D781FE3E1D90EE6CA7747F6F0E57` |
| `EXT/security-write-probes/c5-privileged-write-probes.json` | `5D8803EF6EBC1D2F` | `5D8803EF6EBC1D2FC7CFE8F150ACA7D51072DF89FA74FCD80BED2D97AAC4EB97` |
| `DE_CUONG_BAN_MOI.md` | `174DB644E6EC21A3` | `174DB644E6EC21A3A68420416898CD50BACC3C1BBE0B35D4433651D2B3C54135` |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Không ghi | `56D0A4F603049CCA2E20AF6F1FDCE4989F8F0E6EC189D37CA21FD98D8A872F21` |
| `PROMPT_DOI_CHIEU_V3.md` | Không ghi | `966304FF02218FDE51DC83CEA4332370B0501EC63D057308EDF1BE79FB5901EB` |
| `MongoDB/docker/shared/init-rbac.js` | `FDC52FA7E4B319DC` | `FDC52FA7E4B319DC9FDB8CFB9B06057EE1FB7CE8754FC3D4A5A352DB98AE7C9C` |
| `MongoDB/logs/security-events.jsonl` | So với R2 B1 | `B8E48660967ED8480EB890B0A30070B2E4FC0CB3CB237995A3B4C19FF8EE481C` |

## 2. Kiểm mã tĩnh và kết quả E13–E15

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| M01 | WP bản 3 giới hạn ghi dữ liệu vào canary | NK 214–221; ĐC 188,195–210 | WP `:26–28,54–113,116–159`, LIB `:48–62`; `MongoDB/scripts/seed/seed.mjs:12,21–23,83` | Lệch | Insert tạo canary; update/xóa thường bám `_id` canary; luồng ghi gộp lấy canary được chọn và không chèn đích thiếu. WP8a gửi bản ghi tổng hợp vào view. **WP9b gọi lệnh cấp collection trên `employees` không có bộ lọc document**, dù không truyền tùy chọn chỉnh và E13 lưu bị từ chối. Ghi “thao tác thay đổi document giới hạn vào canary; có thêm phép kiểm quyền lệnh cấp collection”. |
| M02 | `$out` có đích là `employees` hay không | NK 221,229–232; ĐC 206 | WP `:28,127–134,157–165`; E13 `results[id=WP7]`, `cleanup.strayOutCollectionExists`; [MongoDB 8.0 về `$out`](https://www.mongodb.com/docs/v8.0/reference/operator/aggregation/out/) | Khớp | Đích là namespace tạm riêng, không trỏ `employees`. E13 có code 13; cờ `strayOutCollectionExists=false` suy từ outcome, **không** phải phép liệt kê/kiểm tra namespace và không dọn đích nếu lệnh từng được phép. |
| M03 | Cleanup ở `finally` và giới hạn bảo đảm | NK 219,227–232,248,252; ĐC 188,343 | WP `:54,157–165,186–188`; WPM `:43,134–139,158–160`; E13/E15 `cleanup` | Khớp | Có `finally` nội bộ cho dọn, `finally` ngoài đóng kết nối. Exit cưỡng bức, lỗi DB/dọn hoặc chạy trùng mốc thời gian vẫn là giới hạn. `restored` là so tổng số trước/sau, không phải phép đếm còn sót theo tiền tố. |
| M04 | 13/121/166 được phân loại đúng lớp | NK 218; ĐC 190–193 | LIB `:9,20–37`; WP `:35–39,175–181`; [mã lỗi MongoDB](https://www.mongodb.com/docs/manual/reference/error-codes/) | Khớp | 13 `Unauthorized`, 121 `DocumentValidationFailure`, 166 `CommandNotSupportedOnView`. Nói 121 là lỗi validator, không suy ra mọi 121 cụ thể từ `$jsonSchema`. Các mã được chấp nhận chung ở cấp “bị chặn”; chỉ code 13 hỗ trợ kết luận về RBAC. E13 không ghi 121 hoặc 166. |
| M05 | Metadata `host` không chứa hostname hoặc trường định danh cá nhân trực tiếp | NK 220; ĐC 96–98,117–119 | LIB `:64–73`; E13/E14/E15 `.host` | Khớp | Sáu khóa `cpuModel`, `logicalCpus`, `totalRamGiB`, `platform`, `node`, `libmongocrypt` trùng nhau; ghi Ryzen 5 5500U, 12 luồng, 23,338 GiB, win32 10.0.26300, Node v24.14.0, 1.20.1. Không thấy hostname, username hoặc đường dẫn người dùng trong object `host`. Chi tiết lỗi là trường khác. |
| M06 | SCAN chạy logic phía client, chỉ đọc key vault và ghi JSON cục bộ | NK 236–238; ĐC 118,236–240 | SCAN `:8–26,28–51,54–65`; `MongoDB/scripts/lib/encryption.mjs:6–22,24–38`; E14 `.method` | Khớp | Script tạo kết nối dùng để đọc key vault nếu cần, không gọi đường tạo key hoặc ghi collection. “Phía client” nói về thao tác giải mã, không đồng nghĩa offline. Chỉ kiểm tĩnh đường gọi, không chạy script hoặc đọc tệp key. |
| M07 | WPM giới hạn nguồn và đích ghi theo canary | NK 250–254; ĐC 188,218–234 | WPM `:18–25,36–59,63–103,106–137`; LIB `:48–62`; `MongoDB/scripts/lib/dataset.mjs` tạo mã hồ sơ nghiệp vụ | Khớp | Insert tạo canary của vai trò. Update đơn và đọc xác nhận bám `_id` mới. Nguồn ghi gộp có điều kiện tiền tố canary, match theo `_id` và bỏ bản ghi không khớp. Xóa của actor dùng tiền tố actor, cleanup dùng tiền tố lượt. Các phép **đếm tổng** không giới hạn tiền tố nhưng chỉ đọc. Không thấy đường ghi vào bản ghi seed trong điều kiện tiền tố/lượt không trùng; không biến kết luận tĩnh thành bảo đảm khi chạy đồng thời. |
| M08 | E13 đủ 12 kết quả và đồng nhất code | NK 224–232; ĐC 197–210 | `E13.results[].{id,outcome,secure,detail}`, `.scriptRevision`, `.cleanup` | Khớp | WP1, WP1b, WP2, WP3, WP4, WP5, WP6, WP7, WP8a, WP8b, WP9a, WP9b đều `REJECTED`, `secure=true`, code 13 và `not authorized` trong `detail`. 5 canary xóa, `baselineCount=finalCount=10000`, `restored=true`. |
| M09 | E14 đủ 256 dòng mỗi nhánh, số đếm và tập byte khớp | NK 238–239; ĐC 238–240 | `E14.scans.{deterministic,random}.{rows,counts,errorFirstBytes}` | Khớp | Đếm lại theo dòng: mỗi nhánh có đủ 256 giá trị `firstByte` khác nhau, 245 `PASSTHROUGH` và 11 `ERROR`. Tập byte lỗi của hai nhánh, hai mảng `errorFirstBytes`, và danh sách trong ĐC/NK khớp chính xác. |
| M10 | `PASSTHROUGH` và WPM2a chứng minh kết quả trùng nguyên byte | NK 238; ĐC 199,223,239,308 | SCAN `:35–43,46–49`; LIB `:76–79`; E14 `.rows` và E15 `.results[id=WPM2a]` | Lệch | Script phân loại kết quả trả về kiểu `Binary`, chưa so nội dung byte. JSON E14 lưu từng kết quả phân loại, không lưu cặp buffer vào/ra. Viết “trả kiểu Binary thay vì báo lỗi trong mẫu đã kiểm”. Hành vi có thể trả payload nguyên vẹn là phát biểu riêng của advisory. [CVE-2026-106434](https://nvd.nist.gov/vuln/detail/cve-2026-106434) |
| M11 | 14 dòng WPM và cleanup | NK 250–252; ĐC 53,218–228 | `E15.results[].{actor,id,outcome,detail}`, `.actors/.cleanup`; WPM `:30–33,63–137` | Khớp | Hai actor, 7 ID/actor, tất cả `RISK_CONFIRMED` trong tệp. Các số/kết quả hậu kiểm tương ứng có trong bảng dưới. `removedRemainingCanaries=0`, `baselineCount=finalCount=10000`, `restored=true`. WPM5 đã ghi xóa 8/8 mỗi actor. |
| M12 | Phép WP1b/WP5 sau sửa và câu “hai câu hỏi được kiểm ở WPM” | ĐC 204,212–214,342 | E13 `results[id=WP1b/WP5]`; E15 `results[].id`; E8 `results[id=WP5].outcome` | Lệch | E13 cả hai bị 13, nên chỉ kiểm RBAC. E15 **có** phép kiểm validator tương ứng WPM1, nhưng **không có** phép kiểm oracle tương ứng WP5. Oracle chỉ có `NO_MATCH` ở E8 với một điều kiện thử; chưa có kết luận sau sửa cho vai trò còn quyền ghi. |

### Bảng đối chiếu chi tiết E15

Các hàng kiểm `E15.results[actor=app/hr_manager,id=…].{outcome,detail}`. Mỗi kết quả dưới đây là quan sát lưu trên canary, không phải quan sát trên hồ sơ nhân viên seed. Bảng ghi hậu quả nghiệp vụ, không lặp đầu vào hoặc thao tác tái hiện.

| ID | Hai vai trò trong JSON | Chi tiết đối chiếu | Kết quả so ĐC 220–228 |
|---|---|---|---|
| WPM1 | `RISK_CONFIRMED` ×2 | Ghi được dữ liệu kiểu Binary ngoài dạng mã hóa mong đợi; bước giải mã sau đó trả lỗi kiểu subtype. | Khớp |
| WPM2a | `RISK_CONFIRMED` ×2 | `modifiedCount=1` và trả kiểu Binary, không lỗi ở mẫu đã lưu. Helper không so byte. | Lệch ở chữ “trả lại nguyên” như M10. |
| WPM2b | `RISK_CONFIRMED` ×2 | `modifiedCount=1` và xác nhận lỗi tra cứu khóa khi đọc lại. | Khớp |
| WPM3a | `RISK_CONFIRMED` ×2 | `modifiedCount=1`, hậu kiểm ghi nhận giá trị của trường khác trong cùng bản ghi. | Khớp |
| WPM3b | `RISK_CONFIRMED` ×2 | `modifiedCount=1`, hậu kiểm khớp giá trị của canary nguồn. | Khớp |
| WPM4 | `RISK_CONFIRMED` ×2 | Hậu kiểm `2/2` canary mỗi actor có giá trị sai trường. | Khớp |
| WPM5 | `RISK_CONFIRMED` ×2 | `deletedCount=8` trong 8 canary của từng actor. | Khớp |

## 3. Kiểm nội dung mới và tính nhất quán của đề cương

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| Q04 | Quyết định 4: hai CVE, phiên bản lab và bản vá gói npm | ĐC 16–19,236–243 | E13–E15 `.host.libmongocrypt`; `MongoDB/package-lock.json.packages[node_modules/mongodb-client-encryption].version`; R2 WP09, [MongoDB Alerts](https://www.mongodb.com/resources/products/alerts), [release v7.2.2](https://github.com/mongodb-js/mongodb-client-encryption/releases/tag/v7.2.2) | Khớp | Bản lab ghi 1.20.1, khóa npm ghi 7.2.1, release 7.2.2 đóng gói 1.20.5. Diễn đạt là giữ nguyên thư viện của phiên thực nghiệm, không viết toàn bộ stack giống nhau ở mọi lượt (môi trường benchmark gốc và RCBD ghi các phiên bản Docker khác nhau). |
| Q05 | Quyết định 5: C2–C4 có role `hr_staff`, giới hạn câu về C4 | ĐC 20,49,52,102,337 | `MongoDB/docker/c0/compose.yml`, `c1/compose.yml:16`, `shared/init-auth-basic.js:10–18`, `c{2,3,4}/compose.yml:16`, `shared/init-rbac.js:35–38,57–79` | Khớp | C0 không xác thực, C1 dùng `app` với role dựng sẵn `readWrite`, C2–C4 mới có custom role. Không thấy kết luận hành vi WP trên C4. SEC/ma trận có dữ liệu C4 vẫn dẫn được. |
| Q07 | Quyết định 7: SEC C4 gốc 22/08 và kết quả sinh lại 17/12 | ĐC 22,103–104,140 | W mục 5.7/Bảng 5.4, P tr. 48–49; `MongoDB/docs/CHAPTER_5_RESULTS.md:68–84`; `BM/summary/security-test-results.json.generatedAt/results[]` | Khớp | Bảng Markdown gốc ghi 15/15 và các mốc trong `11:27Z`; JSON đang có ghi 15/15 tại `2026-12-17T07:48:22.165Z`. Không gán host cho lượt 17/12 từ JSON. |
| Q09 | Quyết định 9: thay rủi ro suy từ quyền bằng quan sát E15 | ĐC 24,53,230–233,306–309 | WPM `:18–33,49–137`; `E15.results[].{actor,id,outcome,detail}` | Lệch | Có thể nâng mức bằng chứng cho đúng hai actor, bảy ID và dataset canary. Dòng 231 suy rộng sang “mọi tài khoản còn quyền ghi”. Dòng 306 ghi “WPM2–WPM5, 14/14”, nhưng đoạn này chỉ **12/12** nếu bỏ WPM1; **14/14** áp dụng toàn bộ WPM1–WPM5. |
| Q10 | Quyết định 10: mô tả throughput loss và kiểm định throughput change tách riêng | ĐC 25,142,289–293 | `MongoDB/docs/CHAPTER_5_RESULTS.md:60–62`; `MongoDB/benchmark/scripts/summarize.mjs:79–97,129–138`; `statistical-analysis.mjs:45–47,84–89,111,136`; `BM/summary/benchmark-summary.csv.incrementalThroughputLossPercent` và `statistical-layer-summary.csv:3–5.medianThroughputChangePercent` | Khớp | Tính lại mô tả `3,90/3,00/5,39%`, đối chiếu suy luận `−3,327/−3,92/−4,928%`. Giữ hai công thức và quy ước dấu đã nêu. |
| G01 | E1-SEC/E1-SEC', máy và timestamp | ĐC 94–104 | P tr. 48–49, `MongoDB/docs/CHAPTER_5_RESULTS.md:68–84`, `BM/evidence/environment-C4.json.host.cpuModel/capturedAt`, `BM/summary/security-test-results.json.generatedAt` | Khớp | `11:27Z` cho bộ ngày 22/08; `07:48:22.165Z` cho JSON ngày 17/12. “Như E1” cho lượt gốc dựa vào metadata môi trường C4 trong bộ tháng 8, không phải trường của bản kết quả. |
| G02 | E12 không có host, E13–E15 có host, timeline | ĐC 96–98,111–121 | `EXT/_archive/2026-12-17-wp-script-ban-2/c5-write-probes.json.generatedAt`; E13–E15 `generatedAt/host`, mục M05–M11 | Khớp | E12 `13:23:48.430Z`; E13 `13:49:37.266Z`; E14 `13:49:53.168Z`; E15 `13:50:51.544Z`. E7–E12 dùng nhãn “theo nhật ký” và không gán CPU trực tiếp từng hàng. E13–E15 có CPU do chương trình ghi. |
| G03 | Quy ước “ghi trong tệp” và “theo nhật ký”, thiếu host E4–E12 | ĐC 96–98,107–121,327–329 | E12 archive; `EXT/{encrypted-query/encrypted-query,key-management/key-management,replica-qe/replica-qe}.json`; `EXT/rcbd/evidence/environment-C4.json`; R2 nguồn E4–E12 | Khớp | Nhãn mới thể hiện mức chứng cứ. NC về máy E4–E6 vẫn còn. Không biến sự phù hợp thời gian và máy hiện tại thành định danh host lịch sử. |
| F08 | Ghi chú F, A1–A9: đối chiếu phương pháp và điểm thành công | ĐC 69–84 | `EXT/attack-matrix/attack-matrix.json.attacks[].{id,threat,title,attacker}` và `.note`; `MongoDB/scripts/security/run-attack-matrix.mjs:88–226` các nhánh A1–A9 | Khớp | A1–A4 và A7–A9 mô tả đúng tiêu chí của harness. A8 gọi handler trực tiếp. A5 là bộ kiểm kiểu của ba trường, A6 là bộ phân loại mẫu trong bản sao; ghi là tiêu chí của phép kiểm thay vì khái quát mọi trường hoặc mọi backup. |
| F09 | Ghi chú F và nguồn mô tả T3, T6, T9 | ĐC 85–90,134 | W mục 2.10/Bảng 2.3 và mục 3.2/Bảng 3.2, P tr. 27–28; `MongoDB/scripts/security/run-security-tests.mjs:140–163`; `EXT/key-management/key-management.json.K1/K2/K3`; ma trận `.attacks[].threat` | Lệch | Ánh xạ bổ sung đúng phạm vi: T3 dùng SEC14 (loopback/mạng internal); T6 dùng SEC15 (mẫu log ứng dụng); T9 chỉ kiểm một phần vòng đời khóa bằng K1–K3. **Định nghĩa T3/T6/T9 nằm ở mục 3.2, Bảng 3.2**, còn mục 2.10/Bảng 2.3 là bảng liên hệ kiến trúc và vị trí kiểm chứng. |
| R01 | C.5, mức bằng chứng WP và WPM | ĐC 297–308 | E8 `results[id=WP1..WP5]`; E13 `results[]`; E14 `.scans`; E15 `results[]`; WPM `:30–33,63–131` | Lệch | E8 cho biết đường ghi `hr_staff` cũ; E13 là chứng cứ nó bị chặn sau sửa, không phải chứng cứ rủi ro của app/HRM; E15 chứng minh rủi ro có quan sát với hai actor. WPM1 hỗ trợ validator chấp nhận đúng mẫu Binary đã thử. Dòng CVE-106434 dùng “trả kiểu Binary” theo M10. |
| R02 | C.5, K3, key vault, log và bằng chứng suy ra | ĐC 309–312 | `EXT/key-management/key-management.json.K3.{decryptBeforeDelete,sameInstanceDecryptRightAfterDelete,freshInstanceDecryptAfterDelete}`; `init-rbac.js:22–29,37,40–52,93–115`; `MongoDB/scripts/seed/seed.mjs:97` | Khớp | K3 chỉ cho thấy phiên cũ vẫn dùng được khóa ngay sau xóa và phiên mới không còn giải mã. Các rủi ro quản trị, ghi log và lộ KMS được suy từ quyền/cấu hình. Native auditing là biện pháp truy vết chứ không tự chặn thao tác. |
| R03 | C.5, PII rõ trong E11/E13 | ĐC 313 | `EXT/attack-matrix-c5-sau-sua/attack-matrix.json.matrix.C5.A5/A6.detail/evidence`; E13 `results[id=WP1b].detail` | Lệch | E11 hỗ trợ trường `fullName` còn dạng rõ trong mẫu tổng hợp; không thấy bằng chứng E11 cho `email`/`phone`. E13 WP1b có thể in trường của document **canary tổng hợp**, không chứng minh PII thật bị ghi log. Tách quan sát test khỏi rủi ro suy ra. |
| R04 | C.5, cột Community/Enterprise | ĐC 50,302–320 | [Auditing v8.0](https://www.mongodb.com/docs/v8.0/core/auditing/), [WiredTiger Encryption at Rest v8.0](https://www.mongodb.com/docs/v8.0/core/security-encryption-at-rest/), [Explicit CSFLE v8.0](https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/manual-encryption/), [Encryption Schemas v8.0](https://www.mongodb.com/docs/v8.0/core/csfle/reference/encryption-schemas/), [KMS providers v8.0](https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/manage-keys/), [TLS v8.0](https://www.mongodb.com/docs/v8.0/tutorial/configure-ssl/), [tùy chọn server v8.0](https://www.mongodb.com/docs/v8.0/reference/configuration-options/) | Lệch | Native audit và mã hóa WiredTiger đúng cột Enterprise self-managed, Atlas có phạm vi riêng. Automatic CSFLE encryption là Enterprise/Atlas; automatic **decryption** và explicit CSFLE có trên Community. Đổi tên cột Community thành “tương thích với stack Community” hoặc chuyển cả OS disk encryption, PAM, log ngoài DB, API/rate-limit và KMS từ xa sang nhóm ngoài DB. `$subtype` là tính năng [từ 8.3](https://www.mongodb.com/docs/manual/reference/operator/aggregation/subtype/), không có ở lab 8.0.13. |
| R05 | C.5, bỏ `remove` của app làm hỏng benchmark DELETE | ĐC 306 | `MongoDB/benchmark/scripts/run-benchmark.mjs:34`; `MongoDB/benchmark/scripts/lib/workloads.mjs:60,127–136`, và cleanup các workload khác `:81,174`; `MongoDB/docker/shared/init-rbac.js:20,93–96` | Khớp | Benchmark gốc kết nối qua `app`; W6 gọi thao tác cần `remove`. Bỏ quyền làm hỏng W6 và ảnh hưởng các bước dọn cũng cần quyền đó. W6 không nằm trong 8 workload RCBD; không mô tả là kết quả RCBD đã đo sau thay quyền. |
| R06 | CVE-2026-106433, điểm số và điều kiện gắn với lab | ĐC 242,309 | [MongoDB Alerts](https://www.mongodb.com/resources/products/alerts), [bản CNA trên OpenCVE](https://app.opencve.io/cve/CVE-2026-106433), [Debian](https://security-tracker.debian.org/tracker/CVE-2026-106433); `init-rbac.js:22–29,37,40–52,93–115`; `MongoDB/scripts/seed/seed.mjs:45,62` | Lệch | Dải `>=1.1.0, <1.20.5`, `CWE-843`, **CVSS 4.0 8,7 và CVSS 3.1 8,8** của hồ sơ CNA, không ghi như một khoảng tùy nguồn. `app`/HRM chỉ có `find` trên key vault; `system_admin` chỉ kế thừa quyền trên `secure_hr_db`, không đồng nghĩa có quyền ghi key vault. Tài khoản `root` của seed là đường quản trị đã thấy. Điều kiện công bố là có thể kiểm soát nội dung key vault hoặc dữ liệu key do server trả về; phạm vi này rộng hơn câu “chỉ quản trị trong lab”. WPM/E14 không kiểm CVE này. |
| R07 | C.5, TLS, rò rỉ QE và đối tượng phòng vệ | ĐC 277,314–316 | `MongoDB/docker/c5/mongod.conf:11,13`; SEC10/11; [QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/); `EXT/encrypted-query/encrypted-query.json.leakage.D.exactAuxiliary`; `EXT/replica-qe/replica-qe.json.leakage` | Khớp | Cấu hình cho phép không gửi client certificate, chưa có thí nghiệm TLS 1.0/1.1 ghi lại. 100% là quan sát cho D và dữ liệu phụ trợ chính xác, không gán số cho H hoặc suy rộng QE chống kẻ quan sát liên tục. |
| R08 | Tính nhất quán của nhóm câu cần tránh | ĐC 20,52,98,102,111–119,193,204,213,337–342 | Đọc/ngữ cảnh toàn văn ĐC, quét cụm từ; WP/R2 | Lệch | “C0–C4” ở 52/102 là phạm vi đánh giá, không gán role C0/C1. “Chỉ còn trong v3.0” chỉ ở 338, đúng ngữ cảnh sửa. CPU E7–E12 chỉ nêu với quy ước “Theo nhật ký”. Câu cùng nghĩa “không phải giá trị subtype blob FLE nào” vẫn khẳng định ở 193, ngoài bảng thay đổi. Dòng 213 nói WP1b và WP5 không đo validator/oracle là đúng, nhưng vế “hai câu hỏi đó được kiểm ở WPM” gán nhầm oracle (M12). |
| R09 | Trang 6.5 và vị trí số W5/W10 | ĐC 146,162–163,354–355 | P tr. 53–56,68–70,85; W mục 5.12/5.15, Bảng 5.9, Kết luận đoạn 2 | Khớp | Mục 6.5 bắt đầu tr. 69, Bảng 6.9 tại tr. 70, Hình 6.4 tại tr. 68. Số cụ thể W5/W10 đúng ở 5.12, Bảng 5.9 và đoạn 2 Kết luận. |

## 4. Đối chiếu lại các mục của báo cáo đợt 2

Các mã trong bảng này dùng theo **R2**, độc lập với mã kiểm của đợt 3. Gồm mọi dòng R2 mang nhãn “Lệch”, “Không xác minh được”, “Xử lý một phần”, và các mã bổ sung được yêu cầu.

| Mã R2 | Trạng thái | Vị trí bản 3 hoặc bản ghi | Nhận xét |
|---|---|---|---|
| F04 | Đã xử lý | NK 212 | Đã phân loại bốn tệp sau 19:25 của đợt 2 và nêu hai báo cáo phản biện là đầu vào. Dùng danh sách mtime riêng cho đợt 3. |
| F07 | Xử lý một phần | NK 173–178,234–239 | E14 bổ sung dữ liệu hậu kiểm. Tệp quét tạm cũ vẫn không hiện diện; thiếu log tạo/xóa và căn cứ quy tác giả cho 32 tệp trước đó. |
| WP08 | Xử lý một phần | ĐC 188,343; NK 219,231,252 | Hai script có cleanup trong `finally`, có nêu giới hạn khi tiến trình dừng. `cleanup.restored` kiểm số đếm tổng, không xác nhận số canary còn lại trực tiếp. |
| WP10 | Xử lý một phần | ĐC 236–241,341; E14 `.scans` | Đã đếm lại 245/11 ở hai nhánh, danh sách khớp. SCAN thiếu so sánh byte như M10. |
| T04 | Chưa xử lý | ĐC 328, NK 208 | Có hash bất biến từ đợt 1 đến 3, thiếu nguyên tệp RBAC trước lần sửa đầu. ĐC đã ghi nhận giới hạn này. |
| T09 | Xử lý một phần | ĐC 188; NK 219,227–232,245–252 | Có cleanup trong `finally` cho phiên bản hiện tại. Các lượt lịch sử thiếu log gốc và WP7 không kiểm namespace trực tiếp. |
| T16 | Xử lý một phần | ĐC 100–121,234; NK 223–252 | Mốc JSON E13–E15 hỗ trợ trình tự đợt 3. Chưa xác minh lượt lỗi, toàn bộ số lần seed/xóa/copy lịch sử hoặc mọi lần dừng container. |
| T18 | Xử lý một phần | NK 173–178,212 | Có ghi nguồn gốc theo lời kể, chưa có log để quy tác giả 32 tệp. Thông tin này không cần dùng làm kết luận kỹ thuật Chương 4–5. |
| N11 | Xử lý một phần | ĐC 236–241,341 | Có artifact cấp dòng và nguồn CVE. Bằng chứng trực tiếp là phân loại kiểu trả về; không chứng minh trùng byte hoặc xác suất tổng quát. |
| L01 | Đã xử lý | ĐC 162–163; P tr. 53–56,85 | Đã đặt W5/W10 ở 5.12, Bảng 5.9 và Kết luận đoạn 2, ghi 5.15 chỉ nhắc tên. |
| W02 | Xử lý một phần | ĐC 20,193,236–243,337–342 | Đúng phạm vi C2–C4 và không suy hành vi C4. Nhận định tổng quát về byte vẫn còn, kết quả quét nên ghi theo M09/M10. |
| C03 | Đã xử lý | ĐC 96–121,270–271 | Tách JSON ghi host khỏi thông tin theo NK. Đã sửa A8/SEC22 không qua HTTP. Không cấp bằng chứng host độc lập cho E7–E12. |
| C06 | Đã xử lý | ĐC 283–286 | Giữ số insert P/D mô tả theo thứ tự cố định, giới hạn nhận định nhân quả. Tách dữ liệu chưa nén và chỉ số index. |
| C10 | Xử lý một phần | ĐC 304–316 | Có phân loại theo vai trò, có E15. Còn diễn giải rộng về 14/14, kiểu Binary và PII như R01/R03. |
| A8 | Đã xử lý | ĐC 82,271,353 | Gọi handler/guard trực tiếp, không HTTP API. |
| E4 | Xử lý một phần | ĐC 108,154,329 | Ghi đúng thiếu host, giữ nhãn cần kiểm chứng. |
| E5 | Xử lý một phần | ĐC 109,154,329 | Ghi đúng thiếu host, giữ nhãn cần kiểm chứng. |
| E6 | Xử lý một phần | ĐC 110,154,329 | Ghi đúng topology ba node một host, giữ nhãn thiếu nhận dạng máy đo. |
| E7 | Đã xử lý | ĐC 96–98,111 | Đã gắn “Theo nhật ký”, không gán CPU bằng kết quả JSON. |
| E8 | Đã xử lý | ĐC 96–98,112 | Đã gắn “Theo nhật ký”. |
| E9 | Đã xử lý | ĐC 96–98,113 | Đã gắn “Theo nhật ký”. |
| E10 | Đã xử lý | ĐC 96–98,114 | Đã gắn “Theo nhật ký”; giữ archive cũ nguyên. |
| E11 | Đã xử lý | ĐC 96–98,115 | Đã gắn “Theo nhật ký”; tách khỏi ma trận gốc E3. |
| E12 | Đã xử lý | ĐC 96–98,116 | Đã gắn “Theo nhật ký”; path archive của bản 2 đúng. |
| S02 | Đã xử lý | ĐC 256–264 | Đã thêm khác biệt giữa tỷ số của nhóm và tỷ số trong khối, không quy riêng phần chênh cho thứ tự và máy. |
| S05 | Đã xử lý | ĐC 277,314 | Đã chuyển thành giới hạn cần thử, không còn khẳng định OpenSSL trên image này mặc định chặn cả hai phiên bản. |
| S06 | Đã xử lý | ĐC 285–286 | Đã gọi tổng là dữ liệu logic cộng index, ghi rõ hai thành phần khác nhau. |
| S07 | Đã xử lý | ĐC 283–287 | Đã thay nhận định “không so sánh được” bằng cách báo cáo mô tả và không suy nhân quả. |
| S11 | Đã xử lý | ĐC 139,146,162–163 | 350 trường hợp fallback, 62 cửa sổ dưới 500 ms; đã sửa cả vị trí trang 6.5 và W5/W10. |
| Q03 | Xử lý một phần | ĐC 15,247–250,358 | Đúng khi ghi “lab chưa có luồng hợp lệ” và nêu chi phí nghiệp vụ. Sửa tiếp “ciphertext mà `$jsonSchema` yêu cầu” ở 248, vì schema chỉ kiểm Binary, điều kiện ciphertext có nghĩa là yêu cầu ứng dụng. |
| Q05 | Đã xử lý | ĐC 20,49,102,337 | Quyền ghi đã gán đúng C2–C4. Chưa có và không tuyên bố kết quả WP C4. |
| Q07 | Đã xử lý | ĐC 22,103–104,140,338 | Đã dẫn cả Word và Markdown nguồn 22/08, tách JSON lượt 17/12. |
| Trang 6.5 (R2 dòng 140, ĐC V2 dòng 133) | Đã xử lý | ĐC 146,354; P tr. 68–70 | Mục 6.5 đúng tr. 69–70, Hình 6.4 tr. 68 thuộc 6.4. |

## 5. Tệp có mtime sau 20:35 và lệnh đã dùng

### 5.1. Tệp ngoài bảng mục 11

Quét **1.238 tệp** ở snapshot bản 3 trước khi ghi báo cáo này, bỏ `node_modules`. Có **12 tệp** mtime sau 20:35 ngày 17/12 (giờ máy UTC+7). 10 tệp tương ứng các hàng thao tác của NK §11. Hai tệp dưới đây không có hàng trong bảng §11, nhưng có được nhắc ở ghi chú đầu NK và đầu ĐC như đầu vào.

| Tệp | Mtime UTC+7 | Kết luận |
|---|---|---|
| `DOI_CHIEU_ANTIGRAVITY_V2.md` | 17/12 20:39:07 | Bản phản biện V2 đã có trước đợt 3; không quy tác giả từ mtime. |
| `DOI_CHIEU_CODEX_V2.md` | 17/12 20:42:51 | Bản đối chiếu V2 đã có trước đợt 3; không quy thao tác ghi cho Claude. |

Khi bàn giao, `DOI_CHIEU_ANTIGRAVITY_V3.md` cũng có mtime sau ngưỡng, **21:06:00**. Tệp xuất hiện sau snapshot đầu, không có hàng ở NK §11. Ba tệp dự án được cập nhật khi chuyển sang bản 3.1 đã được NK §15 ghi nhận. Ba file sao lưu bản 3 giữ mtime cũ theo bản nguồn; xem thêm mục 7.

### 5.2. Danh sách lệnh và tệp đã ghi

| Nhóm | Lệnh hoặc công cụ | Phạm vi |
|---|---|---|
| A1–A3 | `Get-Location`, `Get-ChildItem -Force`, `Test-Path`, `Get-Content`, `rg -n`, `rg --files --hidden`, `Select-Object` | Kiểm đúng thư mục, hướng dẫn cấp thư mục, đọc NK/ĐC/R2 theo số dòng, tìm tên artifact và tìm dấu vết bộ nhớ. Tìm kiếm bộ nhớ không có kết quả liên quan. |
| B1 | `python -X utf8 -` qua stdin | SHA-256 các tệp được chỉ định, so bản sao và đoạn đầu NK, quét mtime/filename, kiểm dòng cuối log. Quét cây đĩa chỉ đọc metadata cho tệp không được phép mở. |
| B2–B3 | `python -X utf8 -` qua stdin | Đọc đầy đủ bốn tệp mã nguồn để kiểm tĩnh phạm vi ghi, cleanup, host và raw JSON E13–E15. |
| C1–C2, D1–D2 | `python -X utf8 -` qua stdin | Kiểm điều kiện ở các dải dòng mã; đối chiếu hai sweep cấp dòng, kết quả từng actor, E8/E11/K3, trang PDF, bảng Word, SEC và các cụm câu trong ĐC. |
| C3, D3 | `rg -n`, `ForEach-Object`, `Select-Object`, `Test-Path`; `docker inspect --format '{{.Name}} {{.State.Status}} {{.State.StartedAt}}' mongodb-security-c5` | Đọc quyền, TLS, validator, workload và đường tính throughput, kiểm metadata C5 và sự vắng mặt của tệp đầu ra trước khi tạo. |
| E1–E2 | `python -X utf8 -` qua stdin | Đọc Word, dữ liệu môi trường, K1–K3, `package-lock.json` và số throughput/RCBD. |
| A4, B4, C4, D4, E3 | `web.run` với `search_query`, `open`, `find` | Kiểm mã lỗi, CVE, release và tính năng MongoDB 8.0; nguồn đặt cạnh hàng tương ứng. |
| Kiểm bàn giao | `python -X utf8 -` qua stdin | Kiểm SHA-256 cuối, độ phủ tất cả mã R2 và cấu trúc tệp mới. Lúc kiểm phát hiện đề cương đổi hash; đối chiếu lại bằng bản snapshot lưu tại `2026-12-17-ban-3/`. Đối chiếu được 23 điểm hash của bản 3 và kiểm thêm 4 tệp hiện tại. Bảng mục 4 gồm 33 mục: 19 đã xử lý, 13 xử lý một phần, 1 chưa xử lý. |
| Kiểm thay đổi đồng thời | `Get-ChildItem`, `rg -n '^'`, `Get-FileHash -Algorithm SHA256`, `python -X utf8 -` qua stdin | Đọc lại bản hiện tại, đối chiếu các dòng thay đổi, hash bản sao và gốc, đọc NK §15, xem đoạn Word và trang PDF mà bản 3.1 bổ sung. |
| Ghi tệp | `apply_patch` | Chỉ tạo và cập nhật `D:\Ths\CSDLNCV2\DOI_CHIEU_CODEX_V3.md`. |

Không có lệnh ghi MongoDB hoặc chạy lại script lab nên không cần sao lưu/khôi phục output. Số count và cleanup trong kiểm toán đến từ JSON Claude lưu. Lượt này không thực hiện đếm employee/canary trực tiếp.

## 6. Kết luận trước khi chuyển sang viết Chương 4–5

**Bản 3 đủ để viết Chương 4 và khung Chương 5. Chưa nên dùng nguyên văn mục 5.2/5.4** trước khi sửa các diễn giải sau. Có thể sửa văn bản dựa trên nguồn hiện có, không cần chạy lại lab để bắt đầu viết.

1. **E14 và WPM2a.** Ghi rõ `PASSTHROUGH` là nhãn của script khi nhận `Binary`; dữ liệu đã lưu không chứng minh trùng từng byte. Để tuyên bố chuẩn của CVE ở câu riêng có nguồn vendor.
2. **Phạm vi bằng chứng Chương 5.** WP1b và WP5 sau sửa đều bị RBAC chặn. WPM1 kiểm mẫu validator, WPM không kiểm oracle. Ghi 14/14 cho cả bộ, 12/12 cho WPM2–WPM5; chỉ kết luận với `application_user` và `hr_manager`. Ghi cleanup theo count lưu và `$out` không được liệt kê lại trực tiếp.
3. **CVE-2026-106433 và dẫn nguồn.** Ghi riêng CVSS 4.0/3.1, phạm vi quyền key vault của app/HRM và điều kiện kiểm soát dữ liệu key theo advisory; không coi đây là kết quả đã chạy. Dẫn T3/T6/T9 về mục 3.2, Bảng 3.2 và giới hạn từng bài SEC/K.
4. **Bảng rủi ro và câu cấm.** Tách quan sát `fullName`/log canary khỏi suy luận về PII nghiệp vụ, phân biệt biện pháp Community với thành phần ngoài DB. Gỡ câu subtype đang khẳng định ở ĐC 193 và câu `$jsonSchema` yêu cầu ciphertext ở 248; validator hiện kiểm kiểu Binary.

## 7. Phụ lục kiểm cập nhật đồng thời sang bản 3.1

Hash cuối của `DE_CUONG_BAN_MOI.md` đổi từ `174DB644E6EC21A3…` ở lần đọc đầu sang `FDD26144755E6C14…` lúc mtime **21:06:33**. NK thêm **§15**, prompt V3 cũng đổi. Ba tệp trước sửa có trong `_luu_tru_claude/2026-12-17-ban-3/` và cùng hash với lần đọc đầu. Các tệp script, artifact và Word được tiếp tục đối chiếu theo mốc đã đọc; chuyển bản này không mở rộng phạm vi chạy lab.

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| V31-01 | Bản sao 3 và các thay đổi đầu tệp/NK/prompt | NK hiện tại 258–286; ĐC 3.1 dòng 1,5,347–357 | SHA-256 ba tệp `_luu_tru_claude/2026-12-17-ban-3/`, diff nội dung ĐC đã mở; NK bản gốc và bản ghi §15 | Khớp | ĐC bản 3 `174DB644E6EC21A3…`, NK `56D0A4F603049CCA…`, prompt `966304FF02218FDE…`; tất cả trùng lần đọc đầu. Bản có mục 15 ghi đúng hash mới của ĐC và prompt. |
| V31-02 | Ghi chú E viết lại theo Word | ĐC 3.1 dòng 63–80; NK 270–273 | W ¶250–253,319–320, Bảng 2.2; P mục 2.4 bắt đầu tr. 24, Bảng 2.2 và đoạn sau bảng ở tr. 25; mục 4.3 và đoạn về ba trường ở tr. 37. `MongoDB/scripts/seed/seed.mjs:93`; `MongoDB/docs/CHAPTER_5_RESULTS.md:72` | Khớp | Dẫn **tr. 24–25 và tr. 37**. Ba cách tách quyền có trong W ¶253. Sentinel có căn cứ từ seed/SEC05. Viết giới hạn “quyền đọc lương ở dạng rõ **khi trường đang lưu dạng rõ**, như C2/C3” để đoạn đứng độc lập với cấu hình mã hóa C4/C5. Việc nhóm xác nhận động cơ ban đầu là nguồn được NK nêu. |
| V31-03 | Máy đo E3–E6 và xác nhận của nhóm | ĐC 3.1 dòng 110–112,121–124,135,168,343; NK 260–263,274–278 | E3/E4/E5/E6 `.generatedAt`, phạm vi host thiếu như G03; `EXT/rcbd/evidence/environment-C4.json.host.cpuModel/capturedAt`; NK §15 | Khớp | CPU i7-14700K ghi trực tiếp trong evidence **E2**. Với E3–E6 và người chạy, nguồn là lời xác nhận được ghi trong NK, còn bốn JSON không lưu host/người chạy. Có thể dẫn “theo nhóm thực hiện” như bản 3.1; không nâng lên chứng cứ máy đo đọc từ artifact. |
| V31-04 | Bản 3.1 có xử lý các phát hiện còn chặn ở mục 6 không | ĐC 3.1, phần WP/WPM, quét decrypt và C.5 | So văn bản bản 3.1 với snapshot 3. Các đoạn WP/WPM, C.5 kỹ thuật và bảng rủi ro giữ các phát biểu đang được đối chiếu, ngoài câu về nguồn gốc máy cuối C.5 | Khớp | Kết luận mục 6 vẫn áp dụng. Khi tra ĐC gốc hiện tại, các vị trí từ sau Ghi chú E dịch thêm 13–14 dòng tùy chỗ. Dùng liên kết snapshot 3 để đọc đúng số dòng trong các bảng. |
