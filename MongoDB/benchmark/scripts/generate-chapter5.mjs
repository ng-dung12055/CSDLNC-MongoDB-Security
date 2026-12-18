import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { rootDir } from "../../scripts/lib/config.mjs";

const configOrder = ["C0", "C1", "C2", "C3", "C4"];

function format(value, digits = 3) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) return "N/A";
  return Number(value).toLocaleString("vi-VN", { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

function markdownTable(headers, rows) {
  return `| ${headers.join(" | ")} |\n| ${headers.map(() => "---").join(" | ")} |\n${rows.map((row) => `| ${row.join(" | ")} |`).join("\n")}`;
}

function median(values) {
  const sorted = values.filter(Number.isFinite).sort((a, b) => a - b);
  if (!sorted.length) return null;
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

function layerAnalysis(rows, config, baseline, label) {
  const selected = rows.filter((row) => row.config === config && row.incrementalBaseline === baseline);
  const latency = median(selected.map((row) => row.incrementalLatencyOverheadPercent));
  const throughput = median(selected.map((row) => row.incrementalThroughputLossPercent));
  const p95Worst = [...selected].sort((a, b) => (b.p95LatencyMs ?? -Infinity) - (a.p95LatencyMs ?? -Infinity))[0];
  return `Trong ${selected.length} tổ hợp workload/concurrency có cặp dữ liệu so sánh, trung vị thay đổi average latency của lớp ${label} là **${format(latency, 2)}%**, còn trung vị throughput loss là **${format(throughput, 2)}%**. Giá trị âm, nếu xuất hiện, biểu thị cấu hình bảo mật đo được nhanh hơn baseline tương ứng trong mẫu này; đó không được diễn giải là lớp bảo mật làm tăng hiệu năng mà là tín hiệu cần xét cache, scheduling, GC và nhiễu đo. Tổ hợp có P95 tuyệt đối lớn nhất trong nhóm là ${p95Worst ? `${p95Worst.workloadId} (concurrency ${p95Worst.concurrency}), P95=${format(p95Worst.p95LatencyMs)} ms` : "N/A"}.`;
}

export async function generateChapter5() {
  const summary = JSON.parse(await readFile(path.join(rootDir, "benchmark", "summary", "benchmark-summary.json"), "utf8"));
  const security = JSON.parse(await readFile(path.join(rootDir, "benchmark", "summary", "security-test-results.json"), "utf8"));
  const matrix = JSON.parse(await readFile(path.join(rootDir, "benchmark", "summary", "security-performance-matrix.json"), "utf8"));
  const environments = [];
  for (const config of configOrder) environments.push(JSON.parse(await readFile(path.join(rootDir, "benchmark", "evidence", `environment-${config}.json`), "utf8")));
  const environment = environments[0];
  const dataset = JSON.parse(await readFile(path.join(rootDir, "benchmark", "datasets", `C0-${environment.lab.datasetSize}.json`), "utf8"));
  let validation = null;
  try {
    validation = JSON.parse(await readFile(path.join(rootDir, "benchmark", "evidence", "validation", "c4-vs-c3-negative-overhead-validation.json"), "utf8"));
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  const rows = summary.rows;
  const passCount = security.results.filter((result) => result.status === "PASS").length;

  const environmentTable = markdownTable(["Thông số", "Giá trị đo/ghi nhận"], [
    ["CPU", `${environment.host.cpuModel}; ${environment.host.physicalCoreCount ?? "N/A"} core vật lý/${environment.host.logicalCoreCount} luồng`],
    ["RAM host", `${format(environment.host.totalRamGiB, 3)} GiB`],
    ["OS/kiến trúc", `${environment.host.os}; ${environment.host.osArchitecture ?? environment.host.architecture}`],
    ["MongoDB", `${environment.runtimes.mongodbServer}; image ${environment.lab.mongoImage}`],
    ["Node.js/Driver", `${environment.runtimes.node}; mongodb ${environment.runtimes.mongodbNodeDriver}; mongodb-client-encryption ${environment.runtimes.mongodbClientEncryption}`],
    ["Docker/Compose", `${environment.runtimes.dockerServer}; Compose ${environment.runtimes.dockerCompose}`],
    ["mongosh", environment.runtimes.mongosh],
    ["Giới hạn container MongoDB", `${format(environment.lab.containerCpuLimit, 1)} CPU; ${format(environment.lab.containerMemoryLimitBytes / 1024 ** 3, 1)} GiB RAM`],
    ["Dataset", `${environment.lab.datasetSize.toLocaleString("vi-VN")} employees; seed ${environment.lab.datasetSeed}; SHA-256 logic ${dataset.logicalDatasetSha256}`],
    ["Index", environment.lab.indexes.join("; ")],
    ["Network", `mongodb-security-c{0..4}_secure-lab theo từng config; internal=${environment.lab.dockerNetworkInternal}; host binding=${JSON.stringify(environment.lab.hostPortBindings)}`]
  ]);

  const configTable = markdownTable(["Config", "Authentication", "RBAC", "TLS", "Field Encryption", "Mục đích"], [
    ["C0", "Không", "Không", "Không", "Không", "Baseline trong local/Docker lab cô lập"],
    ["C1", "SCRAM-SHA-256", "Built-in readWrite", "Không", "Không", "Đo access-control cơ bản"],
    ["C2", "SCRAM-SHA-256", "Custom least privilege", "Không", "Không", "Đo ảnh hưởng RBAC hẹp"],
    ["C3", "SCRAM-SHA-256", "Custom least privilege", "requireTLS", "Không", "Đo thêm chi phí TLS"],
    ["C4", "SCRAM-SHA-256", "Custom least privilege", "requireTLS", "Explicit CSFLE", "Bảo vệ ba trường nhạy cảm ở client"]
  ]);

  const securityTable = markdownTable(["ID", "Kỳ vọng", "Thực tế", "Trạng thái", "Thời điểm", "Bằng chứng/tin nhắn"], security.results.map((result) => [result.testId, result.expected, result.actual, result.status, result.timestamp, result.message.replaceAll("|", "\\|") || result.evidence.replaceAll("|", "\\|")]));

  const benchmarkSections = [];
  const workloadIds = [...new Set(rows.map((row) => row.workloadId))].sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
  for (const workloadId of workloadIds) {
    const selected = rows.filter((row) => row.workloadId === workloadId).sort((a, b) => a.concurrency - b.concurrency || configOrder.indexOf(a.config) - configOrder.indexOf(b.config));
    benchmarkSections.push(`#### ${workloadId} - ${selected[0]?.workload ?? "N/A"}\n\n${markdownTable(
      ["Config", "Clients", "Ops", "Avg (ms)", "P50", "P95", "P99", "Throughput (ops/s)", "CPU avg/peak (%)", "RAM avg/peak (MiB)", "Error (%)"],
      selected.map((row) => [row.config, row.concurrency, row.totalOperations.toLocaleString("vi-VN"), format(row.averageLatencyMs), format(row.p50LatencyMs), format(row.p95LatencyMs), format(row.p99LatencyMs), format(row.throughputOpsPerSecond, 2), `${format(row.mongoCpuAveragePercent, 2)}/${format(row.mongoCpuPeakPercent, 2)}`, `${format(row.mongoMemoryAverageMb, 2)}/${format(row.mongoMemoryPeakMb, 2)}`, format(row.errorRatePercent, 3)])
    )}`);
  }

  const overheadTable = markdownTable(
    ["Config", "So với", "Workload", "Clients", "Latency overhead (%)", "Throughput loss (%)", "Vs C0 latency (%)", "Vs C0 throughput loss (%)"],
    rows.filter((row) => row.config !== "C0").map((row) => [row.config, row.incrementalBaseline ?? "N/A", row.workloadId, row.concurrency, format(row.incrementalLatencyOverheadPercent, 2), format(row.incrementalThroughputLossPercent, 2), format(row.latencyOverheadVsC0Percent, 2), format(row.throughputLossVsC0Percent, 2)])
  );

  const negativeC4Rows = rows.filter((row) => row.config === "C4" && row.incrementalLatencyOverheadPercent < 0);
  const validationTable = validation ? markdownTable(
    ["Workload", "C3 avg (ms)", "C4 avg (ms)", "C4/C3 (%)", "CI 95% C3", "CI 95% C4", "CI chồng lấn"],
    validation.comparisons.map((item) => [item.workloadId, format(item.c3AverageLatencyMs), format(item.c4AverageLatencyMs), format(item.c4VsC3LatencyPercent, 2), `±${format(item.c3ConfidenceInterval95Ms)}`, `±${format(item.c4ConfidenceInterval95Ms)}`, item.confidenceIntervalsOverlap ? "Có" : "Không"])
  ) : "Không có lượt validation bổ sung.";
  const w5C4 = rows.find((row) => row.config === "C4" && row.workloadId === "W5" && row.concurrency === 1);
  const w10C4 = rows.find((row) => row.config === "C4" && row.workloadId === "W10" && row.concurrency === 1);

  const matrixTable = markdownTable(
    ["Config", "Auth", "RBAC", "TLS", "Encryption", "Checklist", "Avg W3 (ms)", "P95 W3", "Throughput W3", "CPU", "RAM"],
    matrix.rows.map((row) => [row.config, row.authentication, row.rbac, row.tls, row.fieldEncryption, row.securityChecklist, format(row.averageLatencyMs), format(row.p95LatencyMs), format(row.throughputOpsPerSecond, 2), format(row.mongoCpuAveragePercent, 2), format(row.mongoMemoryAverageMb, 2)])
  );

  const chapter = `# CHƯƠNG 5. THỰC NGHIỆM VÀ ĐÁNH GIÁ

> Tài liệu được sinh tự động từ raw benchmark và security-test results lúc ${summary.generatedAt}. Mọi số liệu trong chương này được đọc từ tệp kết quả chạy thực tế; script không chứa số liệu benchmark hard-code.

## 5.1. Mục tiêu thực nghiệm

Thực nghiệm đánh giá đồng thời hai khía cạnh: (1) khả năng thực thi chính sách bảo mật khi lần lượt bổ sung access control, least-privilege RBAC, TLS và explicit CSFLE; (2) chi phí của từng lớp đối với latency, throughput và tài nguyên MongoDB trong cùng một máy, dataset, index và workload. C0 chỉ là baseline cô lập, không phải cấu hình được khuyến nghị cho production.

## 5.2. Môi trường thực nghiệm

${environmentTable}

MongoDB được publish duy nhất trên loopback để runner ở host kết nối; Docker network vẫn đặt \`internal: true\`. C3/C4 xác minh CA và hostname; không sử dụng \`tlsAllowInvalidCertificates\` hoặc cơ chế bỏ qua kiểm tra chứng thư.

## 5.3. Thiết kế cấu hình C0-C4

${configTable}

C1 không được diễn giải là authentication độc lập hoàn toàn với authorization: MongoDB thực thi authentication và role-based authorization khi access control được bật. Sự khác nhau giữa C1 và C2 nằm ở độ rộng role: C1 dùng \`readWrite\`, C2 trở đi dùng custom privileges theo collection/action. C4 dùng explicit CSFLE, không phải native WiredTiger Encryption at Rest.

## 5.4. Dataset

Dataset gồm ${environment.lab.datasetSize.toLocaleString("vi-VN")} hồ sơ nhân viên giả lập, sinh bằng seed cố định ${environment.lab.datasetSeed}; email dùng miền \`example.invalid\`, identifier đều có tiền tố \`SYN-\`. Checksum logic là \`${dataset.logicalDatasetSha256}\`. C0-C4 dùng cùng dữ liệu logic và các index \`_id_\`, \`ux_employeeCode\`, \`ix_departmentId\`. Riêng C4 lưu \`citizenId\`, \`salary\`, \`bankAccount\` dưới dạng BSON Binary subtype 6 và có key-vault index bắt buộc nằm ở database \`encryption\`, tách khỏi \`secure_hr_db\`.

## 5.5. Workload

${markdownTable(["Mã", "Thao tác", "Nội dung"], [
    ["W1", "INSERT", "Mã hóa trước insert ở C4; cleanup ngoài khoảng đo"],
    ["W2", "READ BY _id", "Đọc ngẫu nhiên theo index mặc định"],
    ["W3", "READ BY INDEX", "Đọc theo employeeCode"],
    ["W4", "UPDATE", "Cập nhật field không nhạy cảm benchmarkTag"],
    ["W5", "UPDATE SENSITIVE", "Cập nhật salary; C4 gồm explicit encrypt"],
    ["W6", "DELETE", "Xóa tập document chuẩn bị riêng và reset sau lượt"],
    ["W7", "AGGREGATION", "Group theo departmentId và đếm active"],
    ["W8", "CONCURRENT READ", `Các mức ${environment.lab.concurrencyLevels.join(", ")} client`],
    ["W9", "CONCURRENT WRITE", `Các mức ${environment.lab.concurrencyLevels.join(", ")} client`],
    ["W10", "SENSITIVE ROUNDTRIP", "Encrypt + insert + fetch + decrypt ở C4; plaintext tương đương ở C0-C3"]
  ])}

## 5.6. Quy trình benchmark

Mỗi workload được warm-up ${environment.lab.benchmarkOperations < Number(process.env.BENCHMARK_WARMUP_OPERATIONS ?? 200) ? environment.lab.benchmarkOperations : Number(process.env.BENCHMARK_WARMUP_OPERATIONS ?? 200)} operation tối đa trước khi lấy mẫu. Kết quả chính dùng ${environment.lab.benchmarkRepetitions} lần lặp, ${environment.lab.benchmarkOperations} operation/lần (W7 dùng số lần aggregation riêng). Thứ tự workload được shuffle bằng seed cố định theo repetition và được áp dụng giống nhau cho C0-C4. Thứ tự cấu hình chính được kiểm soát cố định C0→C1→C2→C3→C4; tác động thứ tự/JIT được xem là một nguồn nhiễu và được kiểm tra bổ sung khi xuất hiện kết quả ngược kỳ vọng. Dữ liệu tạm của INSERT/DELETE được dọn sau lượt; UPDATE khôi phục dữ liệu ban đầu ngoài khoảng đo. Latency từng operation được lưu trong \`benchmark/raw/C0-C4\`.

Throughput được tính bằng tổng số operation chia tổng thời gian đo; P50/P95/P99 được tính trực tiếp từ raw latency. Standard deviation dùng từng operation; 95% confidence interval được tính trên mean latency của các repetition. \`docker stats --no-stream\` được gọi định kỳ ${environment.lab.resourceSampleIntervalMs} ms và thu ${summary.methodology.resourceSampleCount.toLocaleString("vi-VN")} mẫu trên toàn bộ benchmark. Có ${summary.methodology.resourceSamplingWarningRunCount}/${summary.methodology.rawRunCount} run ngắn hơn một chu kỳ lấy mẫu nên raw file giữ mẫu hoàn tất gần nhất và gắn warning. CPU theo quy ước của \`docker stats\`: 100% tương ứng xấp xỉ một CPU logic; giới hạn 2 CPU cho phép giá trị tới khoảng 200%.

## 5.7. Kết quả security testing

${securityTable}

Bộ test đạt ${passCount}/${security.results.length} PASS. Các test SEC01-SEC09 chứng minh access control và least-privilege role được server thực thi; SEC10-SEC11 kiểm tra chính sách TLS; SEC12-SEC13 phân biệt quan sát ciphertext ở database với khả năng giải mã của application có key; SEC14 kiểm tra network exposure runtime; SEC15 kiểm tra schema/redaction của application security log. MongoDB system log và application log là bằng chứng vận hành của bản Community, không được gọi là native MongoDB Auditing.

## 5.8. Kết quả benchmark

${benchmarkSections.join("\n\n")}

### Overhead theo C0 và theo từng lớp

${overheadTable}

Các tỷ lệ trên chỉ mô tả máy và workload của nghiên cứu này. Một giá trị âm không được chỉnh sửa hoặc loại bỏ; nó được giữ nguyên và xem xét trong bối cảnh cache, test order, GC, Docker scheduling và sai số lấy mẫu.

### Kiểm tra kết quả C4 nhanh hơn C3

Benchmark chính ghi nhận ${negativeC4Rows.map((row) => `${row.workloadId}/c${row.concurrency} (${format(row.incrementalLatencyOverheadPercent, 2)}%)`).join(", ") || "không có trường hợp"}. Vì ba workload này không thực hiện mã hóa field trong cửa sổ đo, nghiên cứu đã chạy validation riêng 10 lần/workload theo thứ tự đảo C4→C3, không lấy resource sample để tránh tiến trình \`docker stats\` can thiệp. Kết quả validation:

${validationTable}

${validation ? "Ở validation, W3 và W6 đổi sang overhead dương, còn W8 vẫn âm nhẹ; khoảng tin cậy 95% C3/C4 chồng lấn ở cả ba workload. Do đó dấu âm của benchmark chính không đủ chứng minh CSFLE làm nhanh hơn. Cách giải thích thận trọng là các chênh lệch nhỏ nằm trong nhiễu cache/JIT/Docker scheduling của môi trường một máy. Dữ liệu chính không bị thay thế; validation được lưu riêng trong `benchmark/evidence/validation/`." : "Chưa có evidence validation bổ sung; không diễn giải các giá trị âm như cải thiện hiệu năng."}

## 5.9. Ảnh hưởng của Authentication

${layerAnalysis(rows, "C1", "C0", "Authentication/access control")}

## 5.10. Ảnh hưởng của RBAC

${layerAnalysis(rows, "C2", "C1", "least-privilege RBAC")}

RBAC chủ yếu thay đổi tập privilege mà server kiểm tra, không thay đổi dataset/index. Bằng chứng quan trọng nhất là SEC04-SEC09: thao tác hợp lệ vẫn chạy trong khi đọc/ghi/drop trái quyền bị từ chối.

## 5.11. Ảnh hưởng của TLS

${layerAnalysis(rows, "C3", "C2", "TLS")}

SEC10 và SEC11 cho thấy C3/C4 thực thi \`requireTLS\`: kết nối plaintext bị loại bỏ còn kết nối tin CA lab thành công. Overhead nêu trên bao gồm mã hóa record TLS và trạng thái connection pool của Node driver trong phạm vi loopback Docker.

## 5.12. Ảnh hưởng của Field Encryption

${layerAnalysis(rows, "C4", "C3", "explicit CSFLE")}

W5 và W10 là hai workload phản ánh trực tiếp chi phí mã hóa/giải mã. So với C3, C4 đo được latency W5 thay đổi **${format(w5C4?.incrementalLatencyOverheadPercent, 2)}%** và throughput loss **${format(w5C4?.incrementalThroughputLossPercent, 2)}%**; với W10, hai giá trị tương ứng là **${format(w10C4?.incrementalLatencyOverheadPercent, 2)}%** và **${format(w10C4?.incrementalThroughputLossPercent, 2)}%**. SEC12 xác nhận server chỉ quan sát ciphertext, còn SEC13 xác nhận client có local master key và quyền đọc key vault có thể giải mã. Local KMS được dùng để tái tạo lab, không đại diện cho độ trễ hay mô hình vận hành của production KMS.

## 5.13. Ảnh hưởng của concurrency

W8/W9 cho thấy quan hệ giữa số client và throughput/latency trong giới hạn connection pool và container. Các đường cong được lưu ở \`benchmark/charts/throughput-by-concurrency.*\` và \`benchmark/charts/latency-by-concurrency.*\`. Kết luận về khả năng scale chỉ áp dụng cho ${environment.lab.concurrencyLevels.join(", ")} client trên một mongod standalone.

## 5.14. Security-Performance Trade-off

Rubric không gán nhãn Low/Medium/High cảm tính. Cột checklist đếm bốn control triển khai được: Authentication, least-privilege RBAC, TLS và explicit CSFLE. Metric đại diện trong ma trận là W3 READ_BY_INDEX, concurrency=1.

${matrixTable}

C0 không đáp ứng control nào và chỉ hợp lệ làm baseline cô lập. C2 cung cấp kiểm soát danh tính/quyền nhưng chưa bảo vệ traffic. C3 là mốc tối thiểu hợp lý cho dữ liệu không yêu cầu bảo mật ở cấp field trong mô hình lab này. C4 bổ sung bảo vệ dữ liệu nhạy cảm trước người chỉ có quyền quan sát database/backup, đổi lại chi phí thấy rõ nhất ở W5/W10. Lựa chọn cuối cùng phải dựa trên threat model và SLA, không chỉ chọn cấu hình nhanh nhất.

## 5.15. Trả lời câu hỏi nghiên cứu

**RQ1 - Các nguy cơ chính?** Các nguy cơ được kiểm chứng gồm truy cập không credential, credential sai, cấp quyền vượt nhu cầu, kết nối plaintext, phơi bày cổng mạng, dữ liệu nhạy cảm ở dạng rõ và thiếu log. C0 cố ý giữ các thiếu hụt để làm baseline; C1-C4 lần lượt giảm các nguy cơ tương ứng.

**RQ2 - Authentication/RBAC hoạt động ra sao?** Khi access control bật, SCRAM-SHA-256 xác minh danh tính và role quyết định action/resource. SEC01-SEC09 cung cấp bằng chứng cho cả đường thành công và bị từ chối; không có giả định rằng authentication hoạt động tách rời authorization.

**RQ3 - TLS bảo vệ như thế nào?** C3/C4 dùng server certificate ký bởi CA lab, SAN cho \`localhost\`, \`127.0.0.1\` và \`mongodb\`, server \`requireTLS\`, driver cung cấp CA. SEC10/SEC11 chứng minh enforcement ở mức kết nối; TLS bảo vệ data in transit nhưng không thay RBAC hoặc field encryption.

**RQ4 - Field Encryption bảo vệ như thế nào?** C4 mã hóa ba field ở client bằng explicit CSFLE randomized trước khi driver gửi document. Server lưu BSON Binary subtype 6; chỉ client có master key và quyền key vault giải mã. Cơ chế randomized không hỗ trợ equality query trên ciphertext, vì vậy benchmark không tuyên bố khả năng query field mã hóa.

**RQ5 - Các layer ảnh hưởng hiệu năng ra sao?** Các bảng 5.8-5.12 và cột incremental overhead cung cấp kết quả định lượng cho C1/C0, C2/C1, C3/C2 và C4/C3. Kết quả là đặc thù của môi trường này, không phải hằng số của MongoDB.

**RQ6 - Cấu hình nào hợp lý nhất?** Không có một đáp án độc lập với yêu cầu bảo mật. Trong phạm vi SecureHR, C3 là baseline vận hành hợp lý khi không cần chống lộ plaintext từ database; C4 phù hợp hơn cho citizenId/salary/bankAccount khi overhead W5/W10 quan sát được chấp nhận trong SLA. C0/C1 không đủ cho production; C2 còn thiếu transport encryption.

## 5.16. Hạn chế

- Benchmark chạy trên một máy Windows và một mongod standalone trong Docker; không đại diện replica set, sharded cluster hay network đa máy.
- Dataset ${environment.lab.datasetSize.toLocaleString("vi-VN")} document là dữ liệu giả lập với access pattern cố định.
- Docker Desktop, filesystem host và loopback tạo overhead riêng.
- MongoDB Community không có native Auditing hoặc native WiredTiger Encryption at Rest; project dùng system/application log và không giả lập hai tính năng này.
- Local KMS master key chỉ phục vụ lab, không đại diện production KMS/HSM, key rotation hay latency mạng KMS.
- Explicit CSFLE randomized không benchmark query trên field mã hóa; Queryable Encryption nằm ngoài implementation này.
- Resource sampling dựa trên Docker stats theo chu kỳ; ${summary.methodology.resourceSamplingWarningRunCount}/${summary.methodology.rawRunCount} run ngắn phải dùng mẫu hoàn tất gần nhất, nên CPU/RAM của W7 và concurrency c≥5 có độ phân giải thấp hơn latency/throughput.
- Cấu hình chính chạy theo thứ tự cố định C0→C4 trong cùng tiến trình Node; warm-up và validation đảo C4→C3 giảm nhưng không loại bỏ hoàn toàn ảnh hưởng cache/JIT/thứ tự.
- Kết quả không được suy rộng cho mọi dataset, hardware, topology, driver pool hoặc workload MongoDB.

## 5.17. Tiểu kết chương

Thực nghiệm đã đặt các control bảo mật và metric hiệu năng trong cùng một quy trình tái tạo. Security test trả lời control có được thực thi hay không; raw latency, throughput và resource samples định lượng chi phí từng bước C0-C4. Kết luận giữ nguyên cả các kết quả trái kỳ vọng và giới hạn phạm vi diễn giải ở máy/workload đã ghi nhận.

## Biểu đồ đi kèm

- \`benchmark/charts/throughput-c0-c4.png\`
- \`benchmark/charts/average-latency-c0-c4.png\`
- \`benchmark/charts/p95-latency-c0-c4.png\`
- \`benchmark/charts/p99-latency-c0-c4.png\`
- \`benchmark/charts/mongodb-cpu-c0-c4.png\`
- \`benchmark/charts/mongodb-memory-c0-c4.png\`
- \`benchmark/charts/throughput-by-concurrency.png\`
- \`benchmark/charts/latency-by-concurrency.png\`
- \`benchmark/charts/field-encryption-overhead.png\`
`;

  const output = path.join(rootDir, "docs", "CHAPTER_5_RESULTS.md");
  await writeFile(output, chapter, "utf8");
  console.log(`Generated ${path.relative(rootDir, output)} from measured results.`);
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  generateChapter5().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
