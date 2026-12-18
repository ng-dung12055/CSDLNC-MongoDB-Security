# Đối chiếu Codex đợt 5 — Hiệu năng và thống kê

Đã đối chiếu `CHUONG_4_BAN_THAO.md` mục 4.2–4.3, `CHUONG_5_BAN_THAO.md` mục 5.3 và 5.4.1, và hai cột Δ của Bảng 5.11 tại `D:\Ths\CSDLNCV2`. Đã so từng ô số với CSV/JSON và tính lại các điểm cần dữ liệu thô. Đường dẫn bên dưới tính từ thư mục này. **BM** là `MongoDB/benchmark/`, **RCBD** là `BM/extension/rcbd/`. **C4** và **C5** trong cột vị trí lần lượt chỉ hai bản thảo Chương 4 và Chương 5.

## 1. Bảng đối chiếu

| Mã | Mục hoặc bảng | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| P01 | C4, Bảng 4.2, dòng 59–70 | 40 ô độ trễ trung bình, 8 workload × 5 cấu hình | `BM/summary/benchmark-summary.csv`: khóa hàng `config, workloadId, concurrency=1`, cột `averageLatencyMs` | Khớp | Giữ các giá trị làm tròn 3 chữ số thập phân. |
| P02 | C4, Bảng 4.3, dòng 72–83 | 40 ô throughput đơn luồng | `BM/summary/benchmark-summary.csv`: `config, workloadId, concurrency=1, throughputOpsPerSecond` | Khớp | Giữ đơn vị ops/s và 2 chữ số thập phân. |
| P03 | C4, Bảng 4.4, dòng 85–96 | 32 ô P95/P99 của C0 và C4 | `BM/summary/benchmark-summary.csv`: `config, workloadId, concurrency=1, p95LatencyMs, p99LatencyMs` | Khớp | Giữ 3 chữ số thập phân. P99 W7 là 18,811 → 26,884 ms. |
| P04 | C4, Bảng 4.5, dòng 106–117 | 40 ô throughput của W8/W9 ở c=1,5,10,20 | `BM/summary/benchmark-summary.csv`: `config, workloadId∈{W8,W9}, concurrency, throughputOpsPerSecond` | Khớp | Dòng 121 nên mô tả throughput tăng ít hơn khi tăng số client ở vùng sau thay vì khẳng định đã xác định điểm bão hòa hoặc nguyên nhân CPU. |
| P05 | C4, mục 4.2, dòng 50–55, 104 | 800 lượt, 10 lượt/tổ hợp, 751.000 quan sát, 0 lỗi; C4 chậm nhất ở 6/8 workload đơn luồng | `BM/raw/C0–C4/*.json`: `config, workloadId, concurrency, repetition, warmup, latenciesMs, errors`. `BM/summary/benchmark-summary.csv`: `averageLatencyMs`. `BM/scripts/run-benchmark.mjs:50–72` | Khớp | Đếm được 800 bản ghi đo, 751.000 giá trị độ trễ và 0 lỗi thao tác. C3 cao hơn C4 ở W3 và W6 trong Bảng 4.2. W7 đo 20 aggregation/lượt. Có thể ghi rõ warm-up của W7 tối đa 3 aggregation. |
| P06 | C4, mục 4.2, dòng 123 | 350/800 thiếu mẫu trong cửa sổ; 62/800 dưới 500 ms; 1.791 mẫu | `BM/raw/C0–C4/*.json`: `measurementStartedAt, measurementEndedAt, totalDurationMs, resourceSamples[].timestamp, resourceSamplingErrors[].message`. `BM/summary/benchmark-summary.json.methodology`. `BM/scripts/run-benchmark.mjs:74–100`, `BM/scripts/summarize.mjs:170–179` | Khớp | Kiểm timestamp và warning đều ra 350. Có 62 cửa sổ dưới 500 ms và 1.791 bản ghi mẫu được lưu, kể cả mẫu được giữ ngoài cửa sổ. Nếu đưa 1.791 vào bản thảo, ghi “bản ghi mẫu được lưu”. Phần mô tả tự động cũ vẫn gọi 350 là số lượt ngắn hơn chu kỳ. |
| P07 | C4, Bảng 4.6, dòng 127–135 | W3/W6/W8c1, mức thay đổi, sáu nửa độ rộng CI95, và chồng lấn | `BM/evidence/validation/c4-vs-c3-negative-overhead-validation.json`: `generatedAt, methodology.validationOrder, comparisons[], groups[].runs[].latenciesMs`. `BM/scripts/validate-unexpected-results.mjs:19–42,100–107`, `BM/scripts/lib/statistics.mjs:25–42` | Khớp | Sáu nửa độ rộng ở bản thảo tính lại được bằng Student t, df=9. Các giá trị này khác cột CI đã lưu trong JSON cũ, vốn khớp hệ số 1,96. Ghi rõ “trung bình và CI tính lại từ 10 mean theo lượt của mỗi cấu hình” và ghi hai cột CI theo đơn vị ms. Giữ 2,455 ms ở W6 C4 nếu làm tròn trực tiếp từ raw 2,45546494 ms. |
| P08 | C4, mục 4.2.1, dòng 137 | Đảo thứ tự xác định được ảnh hưởng của thứ tự chạy | Nguồn P07. `BM/summary/benchmark-summary.csv`: `incrementalLatencyOverheadPercent` cho C4/W3,W6,W8c1 | Lệch | Bảng xác nhận đổi dấu ở W3/W6 và chồng lấn CI riêng của các nhóm. Lượt kiểm còn thay đổi điều kiện lấy mẫu tài nguyên và là lượt khác. Viết “kết quả nhạy với điều kiện chạy, trong đó thứ tự là một khả năng” và tránh dùng chồng lấn CI như kiểm định hiệu giữa hai cấu hình. |
| P09 | C4, Bảng 4.7, dòng 145–164 | Trung vị mô tả theo lớp, loss và W5/W10 | `BM/summary/benchmark-summary.csv`: `incrementalLatencyOverheadPercent, incrementalThroughputLossPercent`. `BM/scripts/generate-chapter5.mjs:17–28`. `MongoDB/docs/CHAPTER_5_RESULTS.md:303–321` | Lệch | Trung vị mô tả của C2/C1 là **4,03435% → 4,03%**, nên sửa dòng 150,160 và lần dẫn Bảng 4.7 ở 226. Bảng 4.8 vẫn **4,04%** từ 4,035%. Các hàng mô tả còn lại khớp: Authentication −0,20/−0,20, TLS 3,08/3,00, CSFLE 5,71/5,39, W5 6,86/6,41 và W10 9,09/8,33%. |
| P10 | C4, Bảng 4.8, dòng 177–201 | Các ước lượng lớp, CI, số tổ hợp tăng, p, g, MDE và throughput change | `BM/summary/statistical-layer-summary.csv`: bốn hàng `comparison`, cột `medianLatencyChangePercent, medianLatencyChangeBootstrapCi95, positiveChanges, signTestP, wilcoxonSignedRankP, significantOverhead, medianHedgesG, medianMinimumDetectableEffectPercent, medianThroughputChangePercent, medianThroughputChangeBootstrapCi95`. `BM/scripts/statistical-analysis.mjs:36–51,80–111,132–157` | Khớp | Các ô khớp sau làm tròn. Dòng 177 nên nói Bảng 4.7 và 4.8 ước lượng cùng loại thay đổi độ trễ, với cách tổng hợp và làm tròn nguồn có sai khác nhỏ. Mô tả throughput change theo 3 bước ở 190–195 đúng. |
| P11 | C4, Bảng 4.9, dòng 203–209, 217 | 3/64 khác biệt sau Holm; W1, W5, W10 của C4/C3 ở c=1 | `BM/summary/statistical-tests.json.tests[]`: `significantAt05, comparison, workloadId, concurrency, latencyChangePercent, latencyChangeCi95LowPercent, latencyChangeCi95HighPercent, welchP, holmP, mannWhitneyP, hedgesG` | Khớp | Ba hàng khớp số. Có thể giữ ba chữ số có nghĩa cho p hiệu chỉnh (0,001667; 0,03532; 0,000513 là số lưu). 64/64 kết quả Mann–Whitney mang nhãn `exact`. Giới hạn lời kết ở khác biệt độ trễ **giữa hai cấu hình**; thiết kế cố định chưa tách riêng phần trôi và chi phí mật mã. |
| P12 | C4, mục 4.3.3, dòng 219 | W7 +26,0%, Welch p≈0,005, g≈1,48, hết ý nghĩa sau Holm; 295 → 539 byte | `BM/summary/statistical-tests.json.tests[comparison=C4/C3,workloadId=W7,concurrency=1]`: `latencyChangePercent=26.007, welchP=0.00489, holmP=0.2885, hedgesG=1.479`. `BM/extension/encrypted-query/encrypted-query.json.storage.P.avgObjSizeBytes,.storage.R.avgObjSizeBytes` | Khớp | 295 → 539 byte cho +82,71% ở phép đo dữ liệu P/R. Giữ cách viết giả thuyết về lượng byte cần quét ở W7, vì chỉ số kích thước không trực tiếp đo cơ chế đó. |
| P13 | C4, mục 4.3.3, dòng 221–224 | RBAC tăng 16/16, MDE khoảng 16%, 113 lượt mỗi nhóm, TLS p=0,0768/0,008 | `BM/summary/statistical-layer-summary.csv`: C2/C1 và C3/C2, `positiveChanges, medianMinimumDetectableEffectPercent, repetitionsNeededForMedianEffect, medianHedgesG, signTestP, wilcoxonSignedRankP`. `BM/summary/statistical-tests.json.methodology.power`. `BM/scripts/lib/inferential.mjs:269–284` | Khớp | MDE trung vị chính xác là 16,39%, theo α=0,05 chưa hiệu chỉnh, power 80% và phương sai quan sát. 113 là ước lượng mỗi nhóm với `g=0.373`, không bảo đảm đạt power sau Holm. Đổi “nguyên nhân là công suất” thành “công suất hạn chế là một cách giải thích”. |
| R01 | C5, mục 5.3.1, dòng 198–202 | 20 khối × 6 cấu hình × 8 workload, 120 bản ghi, 960 lần đo, không lỗi thao tác, một checksum, seed 20261127 | `RCBD/design.json`: `blocks, configs, operations, aggregationOperations, warmupOperations, seed, workloads, order`. `RCBD/rcbd-analysis.json.design, .integrity`. `RCBD/raw/B*-C*.json`: `block, config, positionInBlock, datasetSha256, workloads[].errors`. `BM/scripts/run-randomized-blocks.mjs:61–106` | Khớp | Từng khối có đủ 6 cấu hình và 8 workload theo hoán vị lưu trong design. RAW có 120 bản ghi, 960 lượt workload, một checksum bắt đầu `78dec25c` và 0 lỗi thao tác. Ghi 20 khối × 6 cấu hình là 120 bản ghi cấu hình–khối; 960 là các đo workload bên trong. |
| R02 | C5, mục 5.3.1, dòng 199 | “Mỗi lần chạy có warm-up 200 thao tác” | `RCBD/design.json.warmupOperations, .aggregationOperations`. `BM/scripts/run-randomized-blocks.mjs:91–96` | Lệch | Viết “warm-up tối đa 200 thao tác **mỗi workload**, riêng W7 warm-up 3 aggregation; pha đo 1.000 thao tác/workload, riêng W7 20”. |
| R03 | C5, mục 5.3.1, dòng 201 | Thời gian, máy, bộ nhớ, phiên bản, giới hạn CPU/RAM | `RCBD/design.json.createdAt, .completedAt`. `RCBD/evidence/environment-C4.json` và `BM/evidence/environment-C4.json`: `host, runtimes, lab.mongoImage, lab.mongoImageId, lab.containerCpuLimit, lab.containerMemoryLimitBytes` | Khớp | 20:40:54.175Z → 21:06:08.313Z, i7-14700K, 31,769 GiB, Win 11 Pro. Cả hai dùng image MongoDB 8.0.13 cùng image ID, Node v24.14.0, driver 7.5.0, encryption 7.2.1, 2 CPU/4 GiB. Docker client/server **29.8.2** so với **29.6.2**; Compose 5.6.0 so với 5.3.1. |
| R04 | C5, mục 5.3.1, dòng 204–212 và Bảng 5.7 | Tỷ số trong khối, bootstrap, Wilcoxon, Holm 40, Bonferroni 8, cỡ hiệu ứng và phân tích độ nhạy | `RCBD/rcbd-analysis.json.methodology, .tests[], .layerSummary[]`. `BM/scripts/analyze-randomized-blocks.mjs:107–170`, `BM/scripts/lib/inferential.mjs:215–224,238–266` | Khớp | Bootstrap **theo khối** dùng cho từng workload; CI **cấp lớp** của Bảng 5.7 lấy mẫu lại trên 8 ước lượng workload. Thêm câu này vào chú thích để phân biệt hai đơn vị. Ghép cặp kiểm soát thành phần chung trong khối theo mô hình tỷ số; “trôi bị triệt tiêu” ở dòng 204 nên viết thận trọng hơn. |
| R05 | C5, mục 5.3.1, dòng 214–221, và 5.3.3, dòng 278 | 4/960 điểm trên ngưỡng ×3 và diễn giải nguyên nhân | `RCBD/rcbd-analysis.json.integrity.interferenceFactor, .integrity.interference[]`. `BM/scripts/analyze-randomized-blocks.mjs:72–83` | Khớp | Bốn điểm và hệ số ×8,8 / ×12,06 / ×4,75 / ×3,46 khớp, và vẫn được giữ trong phân tích. Đây là điểm bất thường theo p50 so với trung vị của cùng cấu hình/workload. Ghi nhiễu host là giả thuyết; không có phân tích loại trừ trong số liệu đang dẫn. |
| R06 | C5, Bảng 5.6, dòng 227–240 | 48 ô p50, trung vị qua 20 khối | `RCBD/rcbd-descriptive.csv`: `config, workload, blocks, medianP50LatencyMs`. `BM/scripts/analyze-randomized-blocks.mjs:87–99` | Khớp | Giữ 3 chữ số thập phân. Nêu bảng là số mô tả theo cấu hình, dùng 5.7–5.8 khi diễn giải so sánh ghép cặp. |
| R07 | C5, Bảng 5.7, dòng 242–253 và mục 5.3.3 | Sáu giá trị lớp, CI, số workload tăng và số có ý nghĩa, độ nhạy | `RCBD/rcbd-layer-summary.csv`: `comparison, medianLatencyChangePercent, bootstrapCi95, workloadsWithIncrease, significantOverhead, sensitivityMedianMeanChangePercent`. `RCBD/rcbd-tests.csv`: `comparison, workload, holmP, includedInHolmFamily` | Khớp | Các ô khớp từ hai nguồn. TLS +3,81% [2,92; 5,53], 7/8 tăng, 0/8 có ý nghĩa. C5/C4 −0,31% [−2,77; 1,15], 0/8; C4/C0 +12,86% [9,48; 22,77], 6/8 theo Bonferroni. Hai ngoại lệ C4/C0 là W8c10 và W9c10. |
| R08 | C5, Bảng 5.8, dòng 255–264 và dòng 270 | 4 hàng C4/C3 có ý nghĩa sau Holm | `RCBD/rcbd-tests.csv`: C4/C3, W1c1/W5c1/W7c1/W10c1, `latencyChangePercent, ci95LowPercent, ci95HighPercent, blocksWithIncrease, wilcoxonP, holmP, effectSizeLogRatio` | Khớp | Các con số khớp ở độ chính xác hiển thị. Có thể dùng số lưu 18,395 / 10,884 / 12,314 / 15,766% để tránh làm tròn điểm giữa. Ở lời văn, dùng “khoảng 11–18% (làm tròn)” hoặc “10,88–18,39%”. |
| R09 | C5, mục 5.3.3, dòng 274,276,280,282 | RBAC 10–13/20, p thô thấp nhất 0,2455, p50 W2 0,439/2,230 ms và khoảng dao động theo khối | `RCBD/rcbd-tests.csv`: `blocksWithIncrease,wilcoxonP,holmP`. `RCBD/raw/B*-C*.json`: `block, config, workloads[].latenciesMs`. `RCBD/rcbd-descriptive.csv` hàng C1/W2c1. `BM/extension/reanalysis/rbac-8-workloads.json.methods.p50.rows[workload=W2c1]` | Khớp | C2/C1 có 10–13/20 khối tăng tùy workload, p thô nhỏ nhất 0,2455 ở W9c10, cả 8 p Holm = 1. C1/C0 tính lại: W2 −9,7221 đến +7,5078%, W8 −64,5215 đến +35,6998% (trung vị −3,4966%), W9 −67,7411 đến +61,9884% (trung vị −2,6847%). W2 C1 lấy p50 trung vị qua lượt: RCBD 0,4388 ms, E1 2,229625 ms. W8/W9 C5/C4 và CI tại dòng 276 cũng khớp CSV. Nêu đây là đối chiếu hai môi trường/thiết kế, tránh quy riêng cho máy. |
| R10 | C5, Bảng 5.9, dòng 294–300 | E1 +4,04%, E17 +4,573255%/+2,340411%, RCBD +0,76%, độ nhạy +8,96% | `BM/summary/statistical-layer-summary.csv`: C2/C1; `BM/extension/reanalysis/rbac-8-workloads.json.methods`. `RCBD/rcbd-layer-summary.csv`: C2/C1. `BM/scripts/extra/rbac-reanalysis-8-workloads.mjs:11–45` | Khớp | Giữ số cột giá trị. Hai kết quả E17 đúng khi làm tròn 6 chữ số thập phân; nên viết “làm tròn 6 chữ số” ở dòng 300 thay cho “chưa làm tròn”. Thêm bước lấy trung bình qua 10 lượt cho hàng E1 ở dòng 294. |
| R11 | C5, Bảng 5.9, dòng 298, và 5.4.1, dòng 302 | Công thức của độ nhạy RCBD “như trên”; E17 “chỉ riêng đổi chỉ số” | `BM/scripts/analyze-randomized-blocks.mjs:107–133,152–170`. `RCBD/rcbd-tests.csv.sensitivityMeanChangePercent, sensitivityPairedTP`. `BM/scripts/extra/rbac-reanalysis-8-workloads.mjs:31–45` | Lệch | +8,96% là trung vị qua 8 % thay đổi tính từ **trung bình qua 20 khối** của mean từng lượt ở mỗi cấu hình. Phép t ghép cặp dùng chênh lệch mean từng khối. Công thức khác hàng p50, vốn lấy trung vị của 20 tỷ số ghép cặp. Ở 302, ghi “đổi cách tóm tắt từ mean/mean sang p50/trung vị”, vì E17 đổi cả thống kê trong lượt lẫn thống kê qua lượt. |
| R12 | C5, Bảng 5.11, dòng 337–349 | Hai cột Δ p50 so với C0 | `RCBD/rcbd-descriptive.csv`: `config, workload, medianP50LatencyMs`. `BM/scripts/analyze-randomized-blocks.mjs:87–99` | Khớp | Lấy tỷ lệ từ p50 trung vị đã lưu của mỗi workload. Cột chung lấy trung vị của 8 tỷ lệ, cột W10 lấy riêng W10c1. Làm tròn sau khi tính, dùng số CSV đầy đủ thay vì các ô 3 chữ số đã làm tròn trong Bảng 5.6. |

### Bảng 4.6 — Đối chiếu hai cách tính CI95

Mỗi cặp dưới đây theo thứ tự C3/C4, đơn vị ms. CI được đối chiếu bằng mean của từng lượt rồi lấy độ lệch chuẩn mẫu của 10 mean. Số mô tả % thay đổi và việc chồng lấn đều nhất quán ở độ chính xác của bản thảo.

| Workload | Nửa độ rộng CI lưu trong JSON | Nửa độ rộng CI tính lại theo Student t, df=9 | Bản thảo |
|---|---|---|---|
| W3c1 | 0,0900 / 0,0516 | 0,103833 / 0,059610 | ±0,104 / ±0,060 |
| W6c1 | 0,0565 / 0,0843 | 0,065180 / 0,097335 | ±0,065 / ±0,097 |
| W8c1 | 0,0557 / 0,0629 | 0,064285 / 0,072592 | ±0,064 / ±0,073 |

### E17 — Kiểm độc lập từ dữ liệu thô

Script đọc các tệp phù hợp trong `BM/raw/C1` và `BM/raw/C2`, bỏ lượt warm-up. Đúng tám tổ hợp đã yêu cầu và đủ 10 lượt ở mỗi cấu hình cho mỗi tổ hợp. Tôi tính độc lập từ `latenciesMs`, so toàn bộ hàng với JSON đã lưu và đối chiếu với `DOI_CHIEU_CODEX_V2.md:120`.

| Tổ hợp | % thay đổi theo p50/trung vị | % thay đổi theo mean/trung bình |
|---|---:|---:|
| W1c1 | +2,286869% | +4,289234% |
| W2c1 | +1,574256% | +2,730421% |
| W3c1 | +2,393953% | +6,689556% |
| W5c1 | +2,884873% | +1,631987% |
| W7c1 | +4,113477% | +5,476128% |
| W8c10 | +0,193011% | +8,667688% |
| W9c10 | +5,275286% | +2,839955% |
| W10c1 | +0,116806% | +4,857275% |
| **Trung vị trên 8 tổ hợp** | **+2,340411%** | **+4,573255%** |

Cột p50 lấy p50 của từng lượt rồi trung vị qua 10 lượt của từng cấu hình. Cột mean lấy mean của từng lượt rồi trung bình cộng qua 10 lượt của từng cấu hình. Với mỗi tổ hợp tính `100 × (C2/C1 − 1)`, sau đó lấy trung vị 8 thay đổi cho mỗi cột.

### Bảng 5.11 — Tính lại hai cột Δ

Với mỗi workload, lấy `100 × (medianP50LatencyMs của cấu hình / medianP50LatencyMs của C0 − 1)`. Cột thứ nhất lấy trung vị của 8 số đó. Cột W10 dùng W10c1.

| Cấu hình | Trung vị 8 tỷ lệ, % | W10c1, % | Hai số trong bản thảo |
|---|---:|---:|---|
| C0 | 0,0000 | 0,0000 | 0; 0 |
| C1 | +1,0402 | +3,5249 | +1,0%; +3,5% |
| C2 | +0,5420 | +2,2555 | +0,5%; +2,3% |
| C3 | +5,2432 | +8,5685 | +5,2%; +8,6% |
| C4 | +11,9632 | +23,9828 | +12,0%; +24,0% |
| C5 | +10,3860 | +23,3594 | +10,4%; +23,4% |

### Rà bốn cách diễn đạt

| Cụm hoặc ý | Vị trí | Kết quả |
|---|---|---|
| “Tương đương C4” | C5 dòng 276, chú thích Bảng 5.11 dòng 349 | Dòng 276 dùng cụm này để nói nghiên cứu chưa kiểm tương đương. Dòng 349 giới hạn kết luận về thay đổi chưa phát hiện được trên đường đo ứng dụng. Giữ phạm vi hiện tại. |
| “Gần như không tốn chi phí” | C5 dòng 447, ghi chú ngoài Word | Là câu v3.0 được liệt kê trong phần đã bỏ, ngoài mục kiểm. Không thấy trong các đoạn hiệu năng đưa vào Word được giao đối chiếu. |
| “Trung bình từng lượt” cho số throughput cấp lớp | C4 dòng 156,177–201; C5 dòng 294–300 | Chương 4 nêu trung bình tốc độ của 10 lượt ở **trong mỗi tổ hợp**, rồi lấy trung vị qua 16. Bảng 5.9 đang nói về độ trễ, không phải throughput. Chi tiết cần sửa ở hàng độ nhạy theo R11. |
| Gán toàn bộ chênh lệch C2/C1 cho thứ tự chạy | C4 dòng 137,228; C5 dòng 196,288,302. Câu cũ trích tại C4 dòng 328 | Không thấy kết luận quy toàn bộ chênh RBAC cho thứ tự. C4 dòng 137 vẫn cần hạ mức khẳng định nhân quả như P08. C5 dòng 302 đã liệt kê phần cứng và cách ghép/tổng hợp cùng với thứ tự. |

## 2. Lệnh đã chạy và tệp đã ghi

| Lệnh hoặc công cụ | Việc thực hiện |
|---|---|
| `Get-Content -Raw -Encoding UTF8 -LiteralPath …` | Đọc prompt đính kèm ban đầu. Phạm vi thực hiện theo yêu cầu thu hẹp sau đó. |
| `Get-Location`, `Test-Path -LiteralPath …`, `Get-FileHash -Algorithm SHA256 -LiteralPath …`, `Get-ChildItem -LiteralPath …` | Kiểm vị trí, tên tệp và mốc SHA-256 hai bản thảo, script E17, JSON E17; định vị dữ liệu raw. |
| `rg -n`, `rg --files`, `Select-Object` | Đọc bản thảo và mã số liệu, tìm tệp nguồn, tra dòng, rà bốn cách diễn đạt. |
| `python -X utf8 -` qua stdin | Đọc CSV/JSON, so từng ô được yêu cầu, đếm tập benchmark gốc, tính CI t, E17, tỷ lệ RCBD theo khối và hai cột Δ, kiểm lại báo cáo. Mã đối chiếu chạy trong bộ nhớ. |
| `apply_patch` | Chỉ tạo `D:\Ths\CSDLNCV2\DOI_CHIEU_CODEX_V5.md`. |

Không chạy script E17 gốc vì phép tính độc lập đã đối chiếu được toàn bộ kết quả. Không chạy container hoặc lệnh MongoDB. Hai bản thảo cùng tệp kết quả được đọc tại chỗ.

## 3. Kết luận trước khi đưa vào Word

Các ô trong Bảng 4.2–4.5, Bảng 4.8–4.9, Bảng 5.6–5.8 và hai cột Δ Bảng 5.11 khớp nguồn ở độ chính xác hiển thị. E17 cũng khớp dữ liệu thô. Sửa năm điểm trước khi chốt:

1. **Bảng 4.7 và lời dẫn:** ghi **4,03%** cho trung vị RBAC mô tả. Giữ **4,04%** ở Bảng 4.8 và khi trích Bảng 4.8.
2. **Bảng 4.6:** giữ các CI t đã tính lại và thêm ghi chú nguồn tính, df=9 và đơn vị ms. Giới hạn lời diễn giải ở mức lượt đo đảo thứ tự cho kết quả nhạy với điều kiện chạy.
3. **Mục 5.3.1:** ghi đúng warm-up mỗi workload, với W7 là **3 aggregation**. Phân biệt bootstrap qua khối của từng workload với bootstrap qua 8 ước lượng workload cho CI cấp lớp.
4. **Bảng 5.9:** thay “Như trên” ở hàng độ nhạy bằng công thức mean đúng; ghi rõ E17 đổi cả thống kê trong lượt lẫn cách gộp qua lượt.
5. **Diễn giải:** ghi MDE **16,39%** ở α chưa hiệu chỉnh và **113** là ước lượng mỗi nhóm. Với các điểm RCBD vượt ngưỡng ×3, giữ nhiễu host ở mức giả thuyết.
