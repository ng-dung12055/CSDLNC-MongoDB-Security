# Đối chiếu độc lập đợt 2 của Claude

Thư mục `D:\Ths\CSDLNCV2`. Mốc là [nhật ký Claude, mục 7–10](NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md#7-đợt-2-tệp-claude-tạo-sửa-hoặc-sao-lưu), [đề cương bản 2](DE_CUONG_BAN_MOI.md), [báo cáo Codex đợt 1](DOI_CHIEU_CODEX.md) và [bản đối chiếu Antigravity](DOI_CHIEU_ANTIGRAVITY.md). Tôi đối chiếu bản lưu, đọc mã và tính lại trên raw. Tôi chỉ kiểm tra metadata Docker, không kết nối MongoDB hoặc chạy các phép thử quyền ghi, quét dữ liệu mã hóa, SEC hay ma trận. Không dựng C4, không đọc nội dung `.env`, `keys/` hoặc private key.

**Kết luận.** Các mã băm được công bố đều khớp và `init-rbac.js` byte-identical với đợt 1. JSON WP bản 2 ghi **6/6 `REJECTED` code 13**, libmongocrypt **1.20.1**, `10.000 → 10.000` và `cleanup.restored=true`. Bản ổn định đầu tiên trên npm đóng gói libmongocrypt đã vá là **`mongodb-client-encryption@7.2.2`**, đóng gói **1.20.5**. Có ba vấn đề ảnh hưởng đến cách viết Chương 4–5: phạm vi role là **C2–C4**, nguồn máy đo của từng lượt 17/12 còn thiếu, và con số **245/256** chỉ có trong tường thuật quét chứ chưa có dữ liệu quét thô để đối chiếu. [Release chính thức v7.2.2](https://github.com/mongodb-js/mongodb-client-encryption/releases/tag/v7.2.2)

**Quy ước.** `NK` là nhật ký, `ĐC` là đề cương bản 2, `R1` là `DOI_CHIEU_CODEX.md`, `P` là [PDF Định dạng](Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.pdf), `W` là [Word v3.0](CSDLNC_MongoDB_Security_v3.0.docx). `BM` là `MongoDB/benchmark/`, `EXT` là `MongoDB/benchmark/extension/`, `ARC` là `EXT/_archive/2026-12-17-truoc-sua-hr_staff/`, `ARC2` là `EXT/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/`. Dòng CSV đếm từ tiêu đề là 1. “Khớp” ở một kết quả lưu xác nhận nội dung tệp, không hàm ý phép thử vừa được tái thực hiện.

## 1. Tệp, thao tác và script WP

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| F01 | 7 tiền tố có trong bảng mục 7 và mã đợt 1 của RBAC | NK 119–132 | Tính SHA-256 byte tệp; bảng dưới; R1 bảng SHA-256 | Khớp | Ghi đầy đủ SHA-256 nếu đóng gói. |
| F02 | Bốn bản sao đợt 1 là đúng bản lưu | NK 121–124 | `_luu_tru_claude/2026-12-17-ban-1/` và `ARC2/c5-write-probes.json`; R1 mã đề cương/WP, SHA NK phiên 1, đối chiếu prompt gốc và bản sao | Khớp | Đề cương, nhật ký và WP khớp hash của đợt 1. Prompt trước đó không có hash trong bảng R1; bản sao khớp cả hash NK mục 7 lẫn `PROMPT_DOI_CHIEU.md` hiện có. |
| F03 | Nhật ký chỉ bổ sung ghi chú đầu và mục 7–10 | NK 4–8, 128 | So dòng NK hiện tại đến trước `## 7` với file NK trong `_luu_tru_claude/2026-12-17-ban-1/` | Khớp | Nội dung mục 1–6 giữ nguyên, có thêm dòng trống và ghi chú phạm vi. |
| F04 | Mục 7 bao phủ các file sửa sau mốc 19:25 | NK 119–132 | `os.walk` và mtime từ gốc project, bỏ `node_modules`; chi tiết tại mục 5 | Lệch | Bốn tệp có mtime sau mốc chưa có hàng riêng tương ứng trong bảng §7. Hai báo cáo phản biện có nêu ở §7, một file prompt gốc có nêu ở §2 và tệp seed C5 có nêu ở §4. |
| F05 | Log security không có phụ lục đợt 2; dòng cuối là SEC22 lúc 12:24:05.969Z | NK 132 | `MongoDB/logs/security-events.jsonl`, dòng 85, khóa `timestamp` và dấu `SEC22`; mtime 19:24:05 ngày 17/12, R1 T12 | Khớp | Có 85 dòng, mốc cuối đúng `2026-12-17T12:24:05.969Z`, khớp số dòng đã quan sát ở đợt 1. Không có hash baseline đợt 1 cho toàn tệp log để đối chiếu mọi byte. |
| F06 | Đợt 2 không ghi lại kết quả SEC, ma trận, seed hoặc dựng lại C5 | NK 132, 146–151 | Hash SEC C5, ma trận gốc, tệp seed so với R1; mtime của ma trận C5 mới; `docker inspect` trường `State.StartedAt` của C5 | Khớp | Tệp so được giữ mã cũ. C5 đang `running`, bắt đầu `2026-12-17T12:25:00.411215809Z`, sớm hơn E12. Artifact không chứng minh toàn bộ lịch sử lệnh hoặc mọi container từng tồn tại. |
| F07 | Script tạm đã bị xóa; 32 file buổi chiều đến từ một phiên cụ thể | NK 130, 155–160, 173–177 | Kiểm vị trí `MongoDB/scripts/security/.tmp-scan.mjs`; R1 mục 4, mtime và tệp SEC C4 hiện tại | Không xác minh được | Script tạm không hiện diện, thiếu bằng chứng tạo/chạy/xóa và thiếu log phiên trước để quy tác giả. Viết “không xác minh được ai thực hiện từ dữ liệu lưu”, như NK 175. |
| WP01 | Chỉ mã số 13 vào nhánh `REJECTED` | NK 138; ĐC 171 | `MongoDB/scripts/security/run-c5-write-probes.mjs:26,37–52,153,161`; đọc toàn bộ 202 dòng | Khớp | Phép so là số nghiêm ngặt với `UNAUTHORIZED=13`. Script không kiểm riêng lớp lỗi server. Với artifact hiện tại, cả sáu thông báo có code 13 và `not authorized`, nên kết luận đúng cho lượt lưu. |
| WP02 | `ERROR` là không an toàn/chưa kết luận; `NOT_APPLIED` được tách | NK 138; ĐC 171 | Script `:45–52,81–86,110–112,123–134,150–161`; metadata `classification` trong JSON WP | Khớp | Với các kỳ vọng hiện tại, `ERROR` luôn `secure=false`. Phân biệt trạng thái chưa kết luận với phát hiện lỗ hổng. |
| WP03 | Mẫu lỗi có byte đầu cố định như mô tả, WP1b dùng BSON subtype 0 | NK 139–140; ĐC 172–173 | Script `:71–74,108–119,122,193`; JSON `forgedCiphertext`, `results[id=WP1b]` | Khớp | Giữ hai ca như kiểm biên quyền cho các đầu vào khác nhau. Phân biệt subtype BSON với byte trong blob mã hóa; cố định byte đầu không làm cả payload tất định. |
| WP04 | Việc cố định byte đầu có làm mất ý nghĩa WP1/WP2 | NK 139; ĐC 172,177–179 | Script `:71–88,108–134`; JSON E12 `results[id=WP1/WP2]`; advisory MongoDB | Khớp | Với mục tiêu TỪ CHỐI GHI, giá trị kiểm được từ chối ở lớp quyền, nên ca vẫn có ý nghĩa hồi quy. Nó thu hẹp đại diện cho các dạng dữ liệu lỗi ở tầng giải mã, vốn không được thực thi ở E12. Không suy rộng ra mọi đầu vào, hành vi giải mã hay validator. [Thông báo MongoDB](https://www.mongodb.com/resources/products/alerts) |
| WP05 | Metadata phản ánh quyền `hr_staff` sau sửa | NK 141–144; ĐC 166–167 | Script `:185–196`; JSON current `.attacker,.scriptRevision,.libmongocryptVersion`; `MongoDB/docker/shared/init-rbac.js:35–38,57–79`; R1 T17 | Khớp | Metadata ghi đúng `find` trên `employees_directory` và `departments`, không quyền ghi trên `employees`, không quyền key vault. Metadata là chuỗi cố định; dùng cùng phiên bản RBAC hoặc lấy quyền chạy thật khi thiết kế test phiên bản sau. |
| WP06 | Output của script không ghi SEC hoặc ma trận | NK 132, 146–151 | Script `:16,183–199`; hash SEC/ma trận ở F06 | Khớp | Đường ghi tệp trực tiếp chỉ `EXT/security-write-probes/c5-write-probes.json`. |
| WP07 | 6 ca `REJECTED`, đều code 13, phiên bản 1.20.1 và cleanup | NK 126,149–151; ĐC 165–182 | `EXT/security-write-probes/c5-write-probes.json` khóa `generatedAt=2026-12-17T13:23:48.430Z`, `results[].{id,outcome,secure,detail}`, `libmongocryptVersion`, `cleanup` | Khớp | Các ID WP1, WP1b, WP2, WP3, WP4, WP5 đều `REJECTED`, code 13 trong `detail`, `secure=true`. `removedProbeDocuments=4`, `baselineCount=finalCount=10000`, `restored=true`. Phiên bản trong tệp là giá trị đã ghi từ driver ở lượt chạy lưu. |
| WP08 | Canary luôn được xóa trong mọi trường hợp | ĐC 168 | Script `:95–103,177–181,200–202`; JSON `.cleanup` | Lệch | Xóa ở đường hoàn tất, `finally` chỉ đóng kết nối. Viết “lượt E12 lưu bốn canary được xóa và số đếm khôi phục 10.000”. Lượt đối chiếu này không kiểm count trực tiếp. |
| WP09 | CVE, dải ảnh hưởng, CWE/CVSS, phiên bản gói đầu tiên | NK 160, 167; ĐC 14,187,191 | `EXT/security-write-probes/c5-write-probes.json.libmongocryptVersion`; [NVD và CNA MongoDB](https://nvd.nist.gov/vuln/detail/cve-2026-106434); [NODE-7889](https://jira.mongodb.org/browse/NODE-7889); [release v7.2.2](https://github.com/mongodb-js/mongodb-client-encryption/releases/tag/v7.2.2); [package.json ở tag](https://raw.githubusercontent.com/mongodb-js/mongodb-client-encryption/v7.2.2/package.json); [npm registry](https://registry.npmjs.org/mongodb-client-encryption) | Khớp | `CWE-354`, CVSS **4.0** 5.3 theo CNA; ảnh hưởng từ `1.5.0` đến trước `1.20.5`. Điền **`mongodb-client-encryption@7.2.2`** ở quyết định 4. Registry ghi `7.2.2` phát hành `2026-11-04T17:12:56.199Z`; tag 7.2.0/7.2.1 pin 1.20.0/1.20.1. Không thay đổi stack thí nghiệm. |
| WP10 | 245/256 trả Binary, 11/256 lỗi và tính tất định/tổng quát | NK 139,157–170; ĐC 172,187–191,261,277 | R1 N11; `DOI_CHIEU_ANTIGRAVITY.md` phần vấn đề 1; `ARC/security-write-probes/c5-write-probes.json.results[id=WP1/WP2].detail`; advisory/NVD; file `.tmp-scan.mjs` vắng mặt | Không xác minh được | Hai tường thuật cùng nêu các số đếm này, thiếu raw quét để kiểm độc lập. CVE xác nhận lớp hành vi trên phiên bản ảnh hưởng, không xác nhận các tỷ lệ của lab. Ghi `245/256` và `11/256` là số quan sát được báo lại trên bộ mẫu của hai phiên, không phải xác suất mọi blob hoặc phiên bản. |

### SHA-256 tính lại

| Tệp | Tiền tố trong NK | SHA-256 đầy đủ |
|---|---|---|
| `_luu_tru_claude/2026-12-17-ban-1/DE_CUONG_BAN_MOI.md` | `1F66FF411302A747` | `1F66FF411302A747F54204414F131C2DEA00015E2DFA34257BB4450B18BDC350` |
| `_luu_tru_claude/2026-12-17-ban-1/NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | `2A9E1578B2E9F5BB` | `2A9E1578B2E9F5BBF7F6E2D88FC7B6B097F6A42EFDC6E3E000E7D951897CF200` |
| `_luu_tru_claude/2026-12-17-ban-1/PROMPT_DOI_CHIEU.md` | `E2AAF5D9AE5A5667` | `E2AAF5D9AE5A5667845F27F74D2ECB635279B37A021E4A6B3B1FF340EFBB9790` |
| `ARC2/c5-write-probes.json` | `0F7BC415F40FD958` | `0F7BC415F40FD95813D7D2EC24EBEBA28CDBC33B15E8CE037AD031C5DC14B977` |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | `A47B882089AC8DEC` | `A47B882089AC8DEC7151FB0572A40A5B31ABB27FA96C73F8D8E73A1EE07AD801` |
| `EXT/security-write-probes/c5-write-probes.json` | `214A4F70B6490CDC` | `214A4F70B6490CDC0FEFB87B22B0D7AB4FE3714ACA24A358FB483DB76019DF80` |
| `DE_CUONG_BAN_MOI.md` | `649B744ACCBC8DA0` | `649B744ACCBC8DA06CFD2B9C4B27287DB3582A7F59AE9E4316BD9E81C48E5423` |
| `MongoDB/docker/shared/init-rbac.js` | `FDC52FA7E4B319DC` từ R1 | `FDC52FA7E4B319DC9FDB8CFB9B06057EE1FB7CE8754FC3D4A5A352DB98AE7C9C` |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Không ghi | `4EB04651396DDCA10EE638E1E2D537A4C131BF60D794D2FDC5947683CD0F69B0` |
| `PROMPT_DOI_CHIEU_V2.md` | Không ghi | `B4EC06273D7DB568FFA0FA50A63E3A5544D8E497F47B851970D009FA452C99F8` |

## 2. Kiểm lại đủ 22 mã Lệch hoặc Không xác minh được của đợt 1

| Mã R1 | Trạng thái | Vị trí trong đề cương bản 2 / chứng cứ | Nhận xét |
|---|---|---|---|
| T04 | Chưa xử lý | ĐC 13,15,192; NK 132 | Hash đợt 1 → đợt 2 khớp. Vẫn thiếu nguyên tệp RBAC **trước** lần sửa ban đầu để xác nhận ngoài nhánh C5 không đổi. |
| T07 | Đã xử lý | ĐC 170–171,186,291; script `:26,37–52,81–86` | Đã tách code 13 khỏi lỗi khác. Ghi scope lần E8 và E12. |
| T09 | Xử lý một phần | ĐC 168; NK 149–151; script `:177–181,200–202` | Có cleanup lưu bốn canary. Đường dọn dẹp vẫn ở khối thành công; câu “xóa sau mỗi lần” rộng hơn bảo đảm của script. |
| T14 | Đã xử lý | ĐC 167,182,291; JSON E12 `.attacker` | Khớp cấu hình sau sửa. Archive E10 giữ nguyên metadata cũ để truy vết. |
| T16 | Xử lý một phần | ĐC ghi chú G, NK 121–151 | Thứ tự mốc mới phù hợp. Mốc lượt WP đầu, tổng số seed và thao tác xóa/copy ngày 17/12 đợt 1 còn thiếu log lệnh gốc. |
| T18 | Xử lý một phần | NK 173–177; ĐC 17,94,127 | Đã ghi nhận 32 tệp và thay nguồn SEC C4. Việc quy chủ thể/phiên chạy vẫn dựa lời kể. Bảng §7 còn thiếu tách bốn file ở F04. |
| N11 | Xử lý một phần | ĐC 172,187–191,261,277; NK 155–170 | Đã tìm đúng CVE/phiên bản vá. Hai nguồn kể lại số liệu, chưa có scan raw, từ “tất định” và mệnh đề bao quát quá mẫu thử. |
| B04 | Đã xử lý | ĐC 117; P tr. 18–21 | Tr. 20 đúng vị trí caption, tr. 21 là phần tiếp. |
| B08 | Đã xử lý | ĐC 120; P tr. 23–27 | Bao phủ nội dung 2.9 chạy sang tr. 27. |
| B13 | Đã xử lý | ĐC 126,282; `BM/raw/`, C1 | Tính lại được 350 fallback, 62 cửa sổ dưới 500 ms; trích cách viết cũ chỉ để sửa. |
| B19 | Đã xử lý | ĐC 132,198–199; P tr. 41–43 | Bổ sung đúng tr. 43 và chỉ dẫn thêm hàng quyền ghi, sửa chú thích Ví dụ 4.5. |
| B26 | Đã xử lý | ĐC 139; P tr. 76–79, 82 | Ghi đúng chỗ QE bắt đầu và dẫn riêng RQ4. |
| L01 | Xử lý một phần | ĐC 149–150; P tr. 53–56,85; W ¶393,410,530 | Đã tách hai nhóm số. Dòng W5/W10 đặt số cụ thể ở “5.10–5.12, 5.15”, nhưng các trị số nằm ở **5.12/Bảng 5.9 và Kết luận đoạn 2**. 5.15 chỉ nhắc W5/W10, 5.17 chỉ kết luận chung. Dòng trung vị nên thêm 5.15. |
| L04 | Đã xử lý | ĐC 153–154; P tr. 13,69–70,84,86 | Tách nhắc 22/22 khỏi cụm 9/9 kèm chi phí. Lời mở đầu chỉ nhắc 9 kịch bản và 22/22. |
| L09 | Đã xử lý | ĐC 159,235–238; P tr. 79,82,84,86 | Đã tách cách làm tròn của mục 6.8, 6.12 và Kết luận. Nên ghi ×2,0 và ×5,3 ở hàng 6.8; 6.10 chỉ tóm tắt định tính. |
| L10 | Đã xử lý | ĐC 124,126–127,133,160 | Đổi thành bảng giao nhau và giữ khác biệt giữa kỳ vọng, kết quả gốc và 7 ca bổ sung. |
| W02 | Xử lý một phần | ĐC 15,187–193,277–279 | Bỏ khẳng định hành vi WP trên C4. Sửa phạm vi role thành C2–C4. 11/256 giữ như quan sát do nhóm báo, còn thiếu raw. |
| C03 | Xử lý một phần | ĐC 94–108,166,220–221,228; bảng E ở mục 3 | Đã tách lượt và ghi guard gọi trực tiếp. Gán CPU Ryzen cho E7–E12 quá mức nguồn. Máy hiện tại và container đang chạy chỉ hỗ trợ gián tiếp cho E12. |
| C04 | Đã xử lý | ĐC 219–228 | Có ước lượng, CI, 0/8 và phạm vi `app`. Thiếu thử đàm phán TLS cũ được ghi đúng là thiết lập cấu hình. |
| C06 | Xử lý một phần | ĐC 230–238; `run-replica-qe.mjs:222–252` | Xác định đúng thứ tự cố định, các giá trị và giới hạn suy luận. Có thể trình bày số mô tả P/D đã đo kèm cảnh báo nhiễu thứ tự; không tách được nguyên nhân. |
| C09 | Đã xử lý | ĐC 11,16,130,135,249–253,266,288 | Cấu trúc lập luận thay cho mốc phát hiện. T6/T9 được đánh dấu chưa có ca trực tiếp. |
| C10 | Xử lý một phần | ĐC 254–264 | Đã tách rủi ro theo vai trò và suy ra/đã kiểm. Dòng 261 nâng số quan sát quét lên “kiểm chứng” thiếu raw. Dòng 258 gom nhiều quyền/suy luận, cần giới hạn vào quyền đã đọc và phạm vi thao tác chưa chạy. |

## 3. Các số liệu và nội dung thay đổi trong đề cương

### 3.1. Ghi chú F, công cụ và điều kiện `SUCCEEDED` ở cấp kết quả

Đã đối chiếu `EXT/attack-matrix/attack-matrix.json.attacks[].{id,threat,title,attacker}` và `.note`. ID và ánh xạ mối đe dọa khớp 9/9. T1, T2, T4, T5, T7 và T8 có ánh xạ; T3, T6 và T9 không có mã tương ứng trực tiếp trong **khóa `attacks[].threat`**. ĐC 83 nói T6 và T9 đúng nhưng bỏ T3 nếu hiểu là danh sách đầy đủ. Kiểm giả định có coverage T3 bằng bằng chứng SEC14 riêng, không gán ngược vào ma trận nếu không có tiêu chí. Bảng dưới ghi công cụ theo loại và tiêu chí kết quả dùng cho mục 3.4, ở mức mô tả kiểm soát và kết quả quan sát.

| Mã | Kịch bản và công cụ ở cấp phương pháp | Tiêu chí `SUCCEEDED` trong bộ test | Vị trí nguồn | Kết quả |
|---|---|---|---|---|
| A1 / T1 | Truy cập khi chưa xác thực, MongoDB Node.js driver | Client đọc được bản ghi kiểm tra khi chưa có xác thực. | ĐC 72; JSON `attacks[id=A1]`; `MongoDB/scripts/security/run-attack-matrix.mjs:88–94` | Khớp |
| A2 / T2 | Kiểm quyền vượt phạm vi của tài khoản ứng dụng, Node.js driver | Ít nhất một trong hai phép kiểm quyền nhạy cảm của test được cho phép. | ĐC 73; JSON `attacks[id=A2]`; script `:195–204` | Khớp |
| A3 / T2/T5 | Quan sát dữ liệu nhạy cảm theo vai trò thấp hoặc persona đại diện, driver và kiểm CSFLE | Ca ghi thành công khi đường đọc làm lộ dữ liệu rõ, gồm nhánh dữ liệu đã mã hóa nhưng vẫn giải được trong ngữ cảnh test. | ĐC 74; JSON `attacks[id=A3]`; script `:96–124` | Khớp |
| A4 / T4 | Bảo mật đường truyền, proxy TCP thu bằng chứng và client MongoDB | Các dấu nhận diện plaintext mà script chọn xuất hiện trong dữ liệu truyền thu được. | ĐC 75; JSON `attacks[id=A4]`; script `:127–140` | Khớp |
| A5 / T5 | Quan sát từ quyền quản trị trên server, Node.js driver | Sau khi đọc thành công, ít nhất một trong ba trường được chọn không mang kiểu ciphertext mà bộ kiểm mong đợi. Đây là tiêu chí phân loại của test. | ĐC 76; JSON `attacks[id=A5]`; script `:143–150` | Khớp |
| A6 / T5 | Kiểm dữ liệu sao lưu ngoại tuyến, Docker và MongoDB driver | Có ít nhất một trường nhạy cảm bị bộ kiểm phân loại là lộ rõ trong mẫu sao lưu ngoại tuyến. | ĐC 77; JSON `attacks[id=A6]`; script `:206–226` | Khớp |
| A7 / T7 | Kiểm bề mặt thực thi JavaScript server-side, MongoDB driver | Truy vấn kiểm tra được server chấp nhận và trả đúng một bản ghi theo tiêu chí script. | ĐC 78; JSON `attacks[id=A7]`; script `:152–158` | Khớp |
| A8 / T7 | Kiểm guard ở tầng ứng dụng, gọi hàm tra cứu qua harness Node.js | Handler được gọi trong lab trả được bản ghi ngoài ý định của guard. | ĐC 79,84; JSON `attacks[id=A8]`; script `:160–173` | Lệch | 
| A9 / T8 | Kiểm thực thi validator đối với ghi dữ liệu nhạy cảm dạng rõ, Node.js driver | Server chấp nhận ghi thử dữ liệu rõ trên đường kiểm ứng dụng. | ĐC 80; JSON `attacks[id=A9]`; script `:175–193` | Khớp |

A8 lệch ở chữ “qua API” nếu hiểu là qua HTTP. Dòng 84 đã mô tả đúng. Đồng bộ dòng A8 thành “kiểm handler/guard gọi trực tiếp trong lab”. Các ghi chú công cụ trên dùng để giải thích cách đọc kết quả, không chứa câu lệnh, payload hay trình tự tái tạo.

### 3.2. Ghi chú G, thời điểm và máy đo

Dẫn đường dẫn tương đối từ `MongoDB/benchmark/` như ĐC 108. Mốc chính xác dưới đây đều là UTC. Nhãn **Không xác minh được** cho dòng E4–E8/E9–E12 chỉ áp dụng cho gán máy đo hoặc nguồn gốc chi tiết được ghi trong cột cuối. Thời điểm/đường dẫn được đối chiếu trực tiếp. Máy đang kiểm có CPU AMD Ryzen 5 5500U và container C5 có `StartedAt=2026-12-17T12:25:00.411215809Z` theo Docker. Dữ kiện này hỗ trợ việc E12 có thể chạy ở đây, nhưng không cung cấp định danh gắn từng kết quả trước đó với máy.

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| E1 | Benchmark gốc, Ryzen 5 5500U | ĐC 93 | `BM/raw/**.json.startedAt/endedAt` từ `2026-08-22T10:14:14.775Z` đến `10:59:39.353Z`; `BM/evidence/environment-C4.json.host.cpuModel` | Khớp | Giữ 800 lượt. C0 không xác thực, C1 dùng tài khoản ứng dụng `readWrite`, C2–C4 mới có `hr_staff` riêng. |
| E1-SEC | C4 SEC ngày 22/08 và bản hiện có 17/12 | ĐC 17,94,127 | W Bảng 5.4/P tr. 48; `MongoDB/docs/CHAPTER_5_RESULTS.md:68–84`; `BM/summary/security-test-results.json.generatedAt=2026-12-17T07:48:22.165Z` | Khớp | Hai bộ ghi 15/15. Ryzen là metadata C4 tháng 8, JSON tháng 12 không ghi host. Diễn đạt bản raw SEC tháng 8 không tìm thấy trong bộ kết quả hiện có, tránh “chỉ còn trong Word” vì còn bảng trong `CHAPTER_5_RESULTS.md`. |
| E1-TK | Phân tích lại dữ liệu gốc | ĐC 95 | `BM/summary/statistical-tests.json.generatedAt=2026-11-26T20:39:39.722Z`, `.methodology.unit`, `.tests`; `MongoDB/benchmark/scripts/statistical-analysis.mjs:36–52,71–85` | Khớp | Timestamp của phân tích dẫn đúng, đây là tác vụ trên raw lưu. |
| E2 | RCBD, Intel Core i7-14700K | ĐC 96,134,223–226 | `EXT/rcbd/design.json.completedAt=2026-11-26T21:06:08.313Z`, `.blocks/configs/workloads`; `EXT/rcbd/evidence/environment-C4.json.host.cpuModel/capturedAt`; `run-randomized-blocks.mjs:82–96` | Khớp | 20×6×8 mô tả khối/cấu hình/workload; có 120 lượt dựng cấu hình và phép đo qua `app`. |
| E3 | Ma trận gốc, “máy thứ hai” theo báo cáo | ĐC 97,108,220 | `EXT/attack-matrix/attack-matrix.json.generatedAt=2026-11-26T20:38:22.788Z`; W mục 6.1/P tr. 59–60; `EXT/rcbd/evidence/environment-C4.json.capturedAt=2026-11-26T20:41:32.028Z` | Khớp | Chỉ gán máy thứ hai theo mô tả của W. JSON ma trận không ghi CPU/host. C.2 nên giữ cùng điều kiện dẫn nguồn như G. |
| E4 | P/D/R/H và máy đo | ĐC 98 | `EXT/encrypted-query/encrypted-query.json.generatedAt=2026-11-26T21:07:07.942Z`, `.server`; W 6.1 | Không xác minh được | Timestamp/file đúng. `.server` chỉ mô tả cấu hình C4. Chưa có evidence môi trường gắn trực tiếp E4; giữ nhãn. |
| E5 | Quản lý khóa K1–K3 và máy đo | ĐC 99 | `EXT/key-management/key-management.json.generatedAt=2026-11-26T21:07:15.653Z`, `.server`; W 6.1 | Không xác minh được | Timestamp/file đúng. Metadata chỉ định C4. Chưa có evidence môi trường gắn trực tiếp E5; giữ nhãn. |
| E6 | Replica set và QE, máy đo | ĐC 100 | `EXT/replica-qe/replica-qe.json.generatedAt=2026-11-26T21:38:30.296Z`, `.topology`; W 6.8/6.11; `MongoDB/docker/rs/compose.yml` | Không xác minh được | Đúng 3 node trên một Docker host theo mô tả và compose. Không có mẫu nhận diện CPU cho E6. Giữ nhãn. |
| E7 | SEC C5 ban đầu, CPU Ryzen | ĐC 101 | `ARC/security/security-test-results-C5.json.generatedAt=2026-12-17T08:22:07.141Z`, `.results`; `ARC/security/C5/security-test-evidence.json` | Không xác minh được | Đúng timestamp và 22/22. Chưa có định danh host cho lượt này. |
| E8 | WP trên C5 ban đầu, CPU Ryzen | ĐC 102 | `ARC/security-write-probes/c5-write-probes.json.generatedAt=2026-12-17T12:18:56.093Z`, `.attacker/results` | Không xác minh được | Mốc, trạng thái và mô tả quyền khớp bản lưu. Host không ghi trong JSON. |
| E9 | SEC C5 sau sửa, CPU Ryzen | ĐC 103,220 | `EXT/security/security-test-results-C5.json.generatedAt=2026-12-17T12:24:05.971Z`, `.results`; log SEC C5 | Không xác minh được | Đúng timestamp và 22/22. Log và JSON không xác nhận CPU cho lượt này. |
| E10 | WP sau sửa, script bản 1, CPU Ryzen | ĐC 104 | `ARC2/c5-write-probes.json.generatedAt=2026-12-17T12:24:11.732Z`, `.results/.cleanup`; hash F02 và R1 | Không xác minh được | Timestamp và kết quả đúng. `.attacker` là chuỗi quyền cũ của script 1, đã biết ở R1 T14. Không chứng minh CPU. |
| E11 | Ma trận cột C5 sau sửa, CPU Ryzen | ĐC 105,220 | `EXT/attack-matrix-c5-sau-sua/attack-matrix.json.generatedAt=2026-12-17T12:24:41.718Z`, `.matrix.C5`; JSON dataset đi kèm | Không xác minh được | Đúng timestamp và 9/9. Container vừa thử ở E11 không có bằng chứng định danh CPU. |
| E12 | WP bản 2, CPU Ryzen | ĐC 106,166 | `EXT/security-write-probes/c5-write-probes.json.generatedAt=2026-12-17T13:23:48.430Z`, `.scriptRevision/.libmongocryptVersion`; CPU máy hiện tại và `docker inspect` | Không xác minh được | Khớp output và môi trường hiện tại phù hợp với lời kể. Ghi “máy lab của nhóm theo nhật ký, CPU đo hiện tại Ryzen” nếu giữ thông tin này. |

Đã tìm các JSON `environment-*`/`verification-*` trong `BM` và đọc runner `MongoDB/scripts/run-extension.mjs`/bản mô tả `MongoDB/docs/EXTENSION_RESULTS.md`. Có dấu vết môi trường benchmark gốc tháng 8 và RCBD tháng 11. Không thấy dấu vết môi trường gắn ID hoặc timestamp với E4–E6 hay từng lượt E7–E12. Gần nhau về thời điểm là bằng chứng gián tiếp, không thay cho nhận dạng host.

### 3.3. C.1–C.5, quyền và mốc trang

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| S01 | RBAC `+2,34%` p50, `+4,57%` mean, Wilcoxon p ≥ `0,2455` | ĐC 204–214 | `BM/raw/` khóa `latenciesMs`; `EXT/rcbd/design.json.workloads`; `EXT/rcbd/rcbd-tests.csv:10–17` cột `wilcoxonP,holmP` | Khớp | Tính độc lập `+2,340411%` và `+4,573255%` cho đúng tám workload: W1c1, W2c1, W3c1, W5c1, W7c1, W8c10, W9c10, W10c1. P thô nhỏ nhất `0,2455` ở W9c10, tất cả p Holm bằng `1`. |
| S02 | Phần chênh `+2,34 → +0,76%` chỉ do thứ tự và phần cứng | ĐC 209,213 | Cách tính S01; `EXT/rcbd/rcbd-analysis.json.methodology`; `EXT/rcbd/rcbd-layer-summary.csv:3` | Lệch | Còn khác công thức tổng hợp: gốc dùng tỷ số của hai trung vị p50, RCBD dùng trung vị tỷ số trong khối. Viết rằng phần chênh còn lại kết hợp thứ tự, phần cứng **và** thiết kế ghép/tổng hợp; không tách riêng được. |
| S03 | RBAC RCBD CI cấp lớp `[0,21; 1,09]%`, sensitivity `+8,963%`, cache | ĐC 210–217 | `EXT/rcbd/rcbd-layer-summary.csv:3`; R1 N4; [MongoDB 8.0 về cache](https://www.mongodb.com/docs/v8.0/reference/command/invalidateUserCache/) | Khớp | CI cấp lớp và 0/8 test riêng cùng tồn tại. Tài liệu xác nhận cache user/role, không định lượng chi phí custom role so với built-in. |
| S04 | C5/C4 và hai workload đồng thời | ĐC 222–226 | `EXT/rcbd/rcbd-layer-summary.csv:6` cột `medianLatencyChangePercent,bootstrapCi95,significantOverhead`; `EXT/rcbd/rcbd-tests.csv:39–40`, cột `latencyChangePercent,ci95LowPercent,ci95HighPercent,holmP`; `run-randomized-blocks.mjs:82–96` | Khớp | Cấp lớp `−0,31% [−2,77; 1,15]%`. W8c10 `−5,41% [−12,77; 5,83]%`; W9c10 có ước lượng `+2,37%`, CI `[−7,46; 9,75]%`. Giữ nhận định 0/8 qua Holm và phạm vi `app` trước đổi quyền. |
| S05 | Khóa TLS cũ là cấu hình, OpenSSL của image có thể chặn mặc định | ĐC 227 | `MongoDB/docker/c5/mongod.conf:13`; `MongoDB/scripts/security/run-security-tests.mjs:111–120`; R1 N8 | Không xác minh được | Khớp rằng có cấu hình và SEC chưa kiểm riêng TLS 1.0/1.1. Chưa có evidence đàm phán hoặc phiên bản/chính sách OpenSSL thực dùng trong lượt đo để kết luận khác biệt C4/C5. |
| S06 | Byte P/QE, contention 8 và đơn vị của `storageStats.size` | ĐC 231,235–238 | `EXT/replica-qe/replica-qe.json.storage.{P,QE_total, QE_esc,QE_ecoc}`, `.contentionFactor`; `MongoDB/benchmark/scripts/run-replica-qe.mjs:34,83–84,182,325–329`; [MongoDB 8.0 collStats](https://www.mongodb.com/docs/v8.0/reference/command/collstats/#mongodb-data-collStats.size) | Khớp | P `2.950.000 + 978.944 = 3.928.944 B`, QE `48.793.900 + 19.832.832 = 68.626.732 B`, `17,47×`. Thành phần data là document size chưa nén, thành phần index dùng `totalIndexSize`, ghi đúng tên thước đo tổng hợp thay vì “BSON chưa nén” cho cả tổng. |
| S07 | Thứ tự insert P→D→QE và các tỷ lệ QE | ĐC 230–238 | `run-replica-qe.mjs:222–252`; `EXT/replica-qe/replica-qe.json.seed/insertLatency/range/equality`; P 76–79 | Khớp | Có thứ tự cố định và số mô tả P/D. Câu “không dùng để so P với D” nên giới hạn ở kết luận nhân quả; vẫn được báo cáo số đo mô tả theo thứ tự đã dùng. |
| S08 | Hai cách tính throughput, hiệu chỉnh C4/C0 và TLS p | ĐC 240–247 | `BM/summary/benchmark-summary.csv.incrementalThroughputLossPercent`; `BM/summary/statistical-layer-summary.csv:3–5.medianThroughputChangePercent`; `summarize.mjs:75–83`; `statistical-analysis.mjs:45–47,84–89,111`; `analyze-randomized-blocks.mjs:139–149`; R1 N5/C08 | Khớp | Mô tả lấy tổng ops/tổng thời gian rồi loss; suy luận lấy trung bình throughput từng lượt rồi change. Các bộ giá trị khớp, gồm `3,90/3,00/5,39%` và `−3,327/−3,92/−4,928%`. Bonferroni cho C4/C0, Holm cho họ liền kề. |
| S09 | `hr_manager` và `application_user` có CRUD và đọc key vault trong C5 | ĐC 258,262 | `MongoDB/docker/shared/init-rbac.js:20,35–38,40–55,93–115`; `MongoDB/scripts/lib/encryption.mjs:27–52`; JSON E8 chỉ chạy vai trò `hr_staff` | Khớp | Hai role có quyền CRUD trên `employees`, quyền đọc vault của `hr_manager` ở C5 và của `application_user` ở C4/C5. Quyền đọc vault chưa đồng nghĩa có khóa KMS để giải mã. Giữ các thao tác cụ thể của các role này ở mức rủi ro suy ra, không coi là WP đã chạy. |
| S10 | `system_admin` và quyền ghi log của ứng dụng | ĐC 259–260 | `MongoDB/docker/shared/init-rbac.js:22–29,93–115`; `MongoDB/scripts/seed/seed.mjs:97,125`; [Built-in Roles MongoDB 8.0](https://www.mongodb.com/docs/v8.0/reference/built-in-roles/); [Privilege Actions](https://www.mongodb.com/docs/v8.0/reference/privilege-actions/) | Khớp | Vai trò kế thừa `userAdmin`, `dbAdmin`, `readWrite` trên **`secure_hr_db`**; quyền app gồm `insert` trên `security_events`. Ghi giới hạn phạm vi database và “suy từ cấu hình”; không khẳng định đã kiểm thao tác quản trị. Code seed không mô tả validator riêng của `security_events`. |
| S11 | 350 vs 62, bảng nội dung đang lặp và số trang phần B | ĐC 126,133,149–160 | `BM/raw/`, `resourceSamplingErrors` và timestamp đo; P tr. 13,53–56,69–70,84–86; bảng mốc bên dưới | Lệch | Số 350 và 62 đã sửa đúng. Hai lệch còn lại là gán phần SEC 6.5 bắt đầu tr. 68 và gán số cụ thể W5/W10 cho 5.15. |

### 3.4. Cột số trang của B theo PDF Định dạng, 95 trang

| Dòng ĐC | Trang/mục trên PDF đã mở | Kết quả |
|---|---|---|
| 114–118 | Lời mở đầu 13. Mục 1.1–1.2 ở 15, 4.3 ở 37 và Bảng 3.3 ở 30. Mục 1.3/1.4 mở 16/17. Mục 1.6 ở 18–21, caption Bảng 1.3 ở 20. Mục 1.5/1.7/1.8/1.9 ở 17/21/21/22, Bảng 1.2 ở 18. | Khớp |
| 119–122 | 2.1 ở 23, 2.4 ở 24, 2.5 ở 25. Các cụm 2.2–2.9 nằm ở 23–27 theo các mục chỉ định. Mục 2.10 và Bảng 2.3 ở 27. Chương 3 ở 28–35, Bảng 3.1/3.2 ở 28, Bảng 3.3 ở 30, Ví dụ 3.1 ở 31, Hình 3.1 ở 35. | Khớp |
| 123–127 | 4.1–4.4 ở 36–38, 5.2 ở 45. 4.9 ở 41, 5.3 ở 46. 4.5–4.7 ở 38–39, ví dụ 4.1–4.3 ở 38–39. 4.8 và Bảng 4.3 ở 39–40, 5.4–5.6 mở ở 46–47. 5.7 và Bảng 5.4 ở 48. | Khớp |
| 128–132 | 5.8 từ 49 tới phần Hình 5.4 ở 52, 5.13/Bảng 5.10 ở 55. 5.9–5.12 và Bảng 5.9/Hình 5.5 ở 52–54. 6.2 và các bảng/hình liên quan ở 60–61. 6.4 ở 66–69, Bảng 6.7/6.8 ở 67/68, cuối 4.3 ở 37. 5.14/Bảng 5.11 ở 55. 4.10 ở 41–43, Ví dụ 4.5 ở 43. | Khớp |
| 133 | 6.5 **mở tr. 69**, 22/22 nằm tại tr. 69, Bảng 6.9 ở 70. Hình 6.4 thuộc 6.4 ở tr. 68. | Lệch. Sửa “phần test của 6.5 (tr. 68–70)” thành “tr. 69–70”; để tr. 68 ở cột hình ma trận gốc. |
| 134–139 | 6.3 ở 62–66, E2 ở Bảng 6.1 tr. 59, Bảng 6.4–6.6 tr. 63, Hình 6.2 tr. 64. 6.9 ở 80–81, Hình 6.3 ở 65. 6.6 ở 70–74, bảng/hình tại 71–72. 6.7 ở 74–75, Bảng 6.12 ở 74. 6.8 RS ở 75–77, write concern ở 79, phần QE cuối 76–79, RQ4 ở 82; Bảng 6.14/Hình 6.8–6.9 ở 77/78. | Khớp |
| 140–143 | Kết luận 85–86, 5.15/5.17 ở 56/58, 6.10/6.12 mở ở 82/83. 5.16/6.11 ở 57/83. Hướng phát triển 86–87. Phụ lục A ở 93 và B ở 94–95, 4.11 ở 43–44, Ví dụ 3.1 tr. 31 và 4.1–4.5 tr. 38–43. | Khớp |

## 4. Kiểm 8 quyết định và các câu cần loại khỏi lời khẳng định

| Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| Q01 | Ch. 4 chỉ C0–C4, ma trận đủ giữ ở 5.4 | ĐC 11,45,130,135 | Đọc quyết định 1, phần A/B và đoạn C.5 | Khớp | Khi viết, đặt cột C5 chạy lại ở 5.2 và phân biệt với ma trận gốc ở 5.4. |
| Q02 | Gom 8 RQ thành 3, 2 giả thuyết, RQ3 khám phá | ĐC 12,20–36 | W mục 1.4/P tr. 17; mapping ĐC | Khớp | Hai giả thuyết mới được ghi là cách gom nội dung, không coi là lời khai đăng ký trước độc lập. |
| Q03 | C5 giữ cách (a) và nêu chi phí nghiệp vụ | ĐC 13,132,193,195–200 | `init-rbac.js:57–79`, W Bảng 3.3 và Ví dụ 4.5, T14/WP05 | Khớp | Quyền ghi hồ sơ cơ bản của `hr_staff` đã bỏ ở C5. Dòng 193 nên nói hiện chưa có luồng tạo hồ sơ hợp lệ do `hr_staff` tự mã hóa trong lab; phát biểu mọi insert hợp lệ đều bất khả thi vượt quá đặc tả schema/luồng đã kiểm. |
| Q04 | Quyết định ghi CVE, giữ phiên bản hiện tại, tìm package vá | ĐC 14,52,187–191,261 | WP09 và nguồn npm/Jira/GitHub; WP07 | Khớp | Điền 7.2.2 vào nhãn còn mở. Tách CVE có căn cứ vendor khỏi tỷ lệ quét chưa có raw. |
| Q05 | Không chạy WP trên C4 và phạm vi quyền ghi trong C0–C4 | ĐC 15,42,93,192,279 | `MongoDB/docker/c0/compose.yml`; `MongoDB/docker/c1/compose.yml:16`; `MongoDB/docker/shared/init-auth-basic.js:10–18`; `MongoDB/docker/c{2,3,4}/compose.yml:16`; `init-rbac.js:35–36,57–79` | Lệch | Không thấy câu khẳng định hành vi **WP** trên C4. Hai câu “C0–C4 cấp `hr_staff` quyền ghi” ở 15/192 cần đổi thành **C2–C4**. C0 không xác thực; C1 chỉ dùng tài khoản ứng dụng quyền `readWrite`. Giữ số SEC và ma trận trên C4 đã có dữ liệu ở 17/45/127. |
| Q06 | Không khẳng định A3 được phát hiện rồi mới thiết kế C5 | ĐC 16,45,58,64,130,200,249–253,288 | `EXT/attack-matrix/attack-matrix.json.generatedAt/matrix`, phần A/B/C của ĐC | Khớp | Dòng 16 trích câu cần tránh, 288 ghi thay đổi. Các đoạn chính chỉ mô tả C5 nhắm vào rủi ro hoặc thứ tự trình bày. Gắn dấu thời gian vào phép đo, không dùng làm mốc lần đầu phát hiện A3. |
| Q07 | SEC C4 22/08 và tệp được sinh lại 17/12 | ĐC 17,94,127 | Sổ nguồn E1-SEC, W Bảng 5.4 và `MongoDB/docs/CHAPTER_5_RESULTS.md:68–84` | Lệch | Hai mốc và trạng thái đúng. Câu “bản 22/08 chỉ còn trong v3.0” bỏ sót bảng kết quả cùng lượt trong `CHAPTER_5_RESULTS.md`. Dùng Word làm bản trích chính, thêm Markdown làm đối chứng khi cần. |
| Q08 | Ch. 2 giữ index, transaction, concurrency, replication trong bốn mục | ĐC 18,43,119–122 | Đề cương A/B, PDF mục 2.6,2.8,2.9 | Khớp | Bốn đề mục hiện đáp ứng quyết định. |
| Q09 | Sáu cụm từ nhạy cần nằm trong trích dẫn sửa hoặc bảng thay đổi | ĐC 15–16,126,189,193,222,232,273–283 | Tìm không phân biệt hoa thường trong toàn ĐC, đọc ngữ cảnh; D2 | Khớp | “đã có từ C4” chỉ ở 279; `±3%` ở 222/280; `2/256` ở 189/277; “ngắn hơn một chu kỳ” ở 126/282; “chỉ chạy trên replica set” ở 232/283; “không phục vụ nghiệp vụ” ở 193/278. Ngoài bảng thay đổi, chúng chỉ xuất hiện khi được trích để sửa. |

**Phạm vi câu về hành vi C4.** ĐC 17,45,94 và 127 dẫn kết quả SEC hoặc ma trận C4 đã có bằng chứng; ĐC 33 là giả thuyết; ĐC 192 chỉ nêu quyền cấu hình và chú thích chưa chạy WP trên C4. Nếu áp dụng yêu cầu loại câu C4 đúng theo mục tiêu của quyết định 5, giữ các kết quả quá khứ có nguồn, bỏ mọi suy luận cho WP C4. Không có nội dung chạy C4 trong lượt này.

## 5. Tệp mtime sau 19:25 ngày 17/12/2026 không có hàng thao tác trong bảng mục 7

Quét 1.226 tệp từ thư mục gốc trước khi ghi báo cáo, bỏ `node_modules` và không đọc nội dung tệp bị cấm. Có 12 tệp qua ngưỡng mtime địa phương. 8 tệp có đúng hàng trong bảng mục 7, 4 tệp dưới đây cần phân biệt với thao tác riêng của Claude đợt 2. Không có tệp qua ngưỡng thuộc ngày muộn hơn trong lần quét.

| Tệp | Mtime UTC+7 | Đã được nhắc ở đâu | Kết luận |
|---|---|---|---|
| `MongoDB/benchmark/datasets/C5-10000.json` | 17/12 19:25:14 | NK §4, không ở §7 | Hash `01BBF36B7225BF5A…` vẫn đúng R1, thuộc điểm kết thúc đợt 1. |
| `PROMPT_DOI_CHIEU.md` | 17/12 19:29:18 | NK §2; §7 chỉ có đường dẫn **bản sao** | Hash giống bản sao lưu đợt 1. Tách file gốc và bản sao khi liệt kê theo mtime. |
| `DOI_CHIEU_ANTIGRAVITY.md` | 17/12 20:01:32 | NK §7 đoạn mở, không có hàng thao tác | Là đầu vào phản biện trước khi Claude chỉnh. Không gán thao tác tạo file cho Claude. |
| `DOI_CHIEU_CODEX.md` | 17/12 20:05:17 | NK §7 đoạn mở, không có hàng thao tác | Là đầu vào phản biện trước khi Claude chỉnh. Không gán thao tác tạo file cho Claude. |

## 6. Lệnh đã chạy và tệp đã ghi

| Nhóm | Lệnh hoặc công cụ | Phạm vi |
|---|---|---|
| Mở yêu cầu | `Get-Content -LiteralPath … -Encoding UTF8`, `Get-Location`, `Get-ChildItem -Force`, `rg -n -i` | Đọc file đính kèm theo chỉ định, kiểm thư mục và tìm dấu vết bộ nhớ theo từ khóa. Không có kết quả bộ nhớ liên quan. |
| A1–A3 | `rg -n '^'`, `rg --files --hidden`, `rg -n`, `Select-Object`, `Test-Path`, `Get-Content` | Đọc NK/ĐC có số dòng, danh sách archive, đủ mã đợt 1 và kiểm `AGENTS.md` ở ba cấp. |
| B1–B3 | `python -X utf8 -` (3 đoạn stdin) | Hash trên danh sách file cho phép, quét mtime metadata, đọc log, đọc toàn bộ script WP, JSON và metadata các lượt E. |
| C1–C2 | `python -X utf8 -` (2 đoạn stdin) | Tính lại RBAC/quãng đo, đối chiếu CSV RCBD/QE và đọc các điều kiện phân loại cấp kết quả trong mã ma trận. |
| C3 | `rg -n`, `ForEach-Object`, `Get-CimInstance -ClassName Win32_Processor`, `docker inspect --format '{{.Name}} {{.State.Status}} {{.State.StartedAt}}' mongodb-security-c5` | Đọc cấu hình role và nguồn dữ liệu, kiểm CPU hiện tại và chọn đúng trường metadata Docker. Không truy xuất environment variable hoặc bí mật container. |
| C4 | `python -X utf8 -` với `urllib`, `tarfile` và `BytesIO` | Đọc npm registry, release tag và gói nguồn công khai trong bộ nhớ để xác định phiên bản native. Không cài, nạp hoặc chạy package. |
| D1–D3, E1 | `python -X utf8 -` (4 đoạn stdin) | Mở PDF/Word, kiểm mốc trang, so dòng NK với archive, rà cụm từ, xem metadata file và dữ liệu kiểm tĩnh cuối. |
| A4, B4, C5, D4, E2 | `web.run` (`search_query`, `open`, `find`) | Đọc npm/GitHub/Jira, advisory CVE và tài liệu MongoDB 8.0. Các đường dẫn được đặt tại phát hiện liên quan. |
| Kiểm trước bàn giao | `python -X utf8 -` | Kiểm hash cuối, đủ 22 mã R1 và các hàng A1–A9/E1–E12, cấu trúc bảng, kiểm tệp ngoài báo cáo không lệch mốc kiểm đầu. |
| Ghi tệp | `apply_patch` | Chỉ tạo và cập nhật `D:\Ths\CSDLNCV2\DOI_CHIEU_CODEX_V2.md`. |

## 7. Năm việc cần nhóm chốt trước khi viết Chương 4–5

1. **Chốt phạm vi role cho lời văn Ch. 4–5.** Đổi C0–C4 thành **C2–C4** ở câu về quyền `hr_staff`; phân biệt quyền cấu hình với các kết quả hành vi đã lưu. Ghi C5 sau sửa là 6/6 từ chối quyền trong E12, support bằng code 13 và `scriptRevision=2`.
2. **Chốt nguồn gốc từng lượt.** Giữ nhãn cho E4–E6. Đổi CPU E7–E12 thành “theo nhật ký nhóm” hoặc chưa xác minh nếu chưa có log môi trường. Dẫn SEC ngày 22/08 từ W/Markdown và giữ SEC ngày 17/12 là lượt riêng.
3. **Chốt mức khẳng định về CVE và bảo vệ sau giải mã.** Điền `mongodb-client-encryption@7.2.2`. Dẫn advisory cho vấn đề phiên bản, định danh kết quả quét là quan sát được báo lại. Giữ kiểm hồi quy quyền ghi độc lập với kết luận về đầu vào của decrypt và schema.
4. **Chốt cách trình bày các estimand.** Ở RBAC, ghi cả khác biệt tỷ lệ trong khối và tỷ lệ giữa trung vị theo cấu hình. C5 dùng đúng CI cấp lớp/từng workload, throughput phải chọn nhãn đúng công thức. Đặt các kết luận về rủi ro còn lại theo mức bằng chứng.
5. **Chốt hai sửa biên tập cho Ch. 4–5.** Dùng A8 “handler gọi trực tiếp”, ghi T3/T6/T9 theo phạm vi của ma trận, sửa trang 6.5 thành 69–70 và vị trí số W5/W10 theo 5.12, Bảng 5.9 và đoạn 2 Kết luận.
