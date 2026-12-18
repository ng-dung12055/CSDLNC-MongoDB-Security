"""Chapter 6 – in-depth evaluation. Every number is read from the experiment JSON files."""
from docx_helpers import find_para, p_value, pct, vn

LAYER_NAMES = {
    "C1/C0": "Authentication", "C2/C1": "Least-privilege RBAC", "C3/C2": "TLS", "C4/C3": "Explicit CSFLE",
    "C5/C4": "Hardening C5", "C4/C0": "Tổng C4 so với C0",
}
WORKLOAD_NAMES = {
    "W1c1": "W1 Insert", "W2c1": "W2 Read _id", "W3c1": "W3 Read index", "W5c1": "W5 Update nhạy cảm",
    "W7c1": "W7 Aggregation", "W8c10": "W8 Read c=10", "W9c10": "W9 Write c=10", "W10c1": "W10 Roundtrip",
}


def chapter6(doc, w, D, R, charts):
    stats, rcbd, attack, eq, km, sec5, env = D["stats"], D["rcbd"], D["attack"], D["eq"], D["km"], D["sec5"], D["env"]
    anchor = find_para(doc, "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", "Heading 1")
    w.before(anchor)
    w.h1("CHƯƠNG 6. ĐÁNH GIÁ CHUYÊN SÂU VÀ CẤU HÌNH TĂNG CƯỜNG")

    # ---------------- 6.1 ----------------
    w.h2("6.1. Mục tiêu và thiết kế đánh giá mở rộng")
    w.para("Chương 5 trả lời câu hỏi “overhead bao nhiêu” bằng thống kê mô tả trên một chuỗi chạy có thứ tự cố định C0→C4, và kiểm chứng chính sách bảo mật trên riêng C4. "
           "Chương này bổ sung bốn câu hỏi mà phân tích mô tả chưa trả lời được: (1) chênh lệch hiệu năng có vượt nhiễu đo hay không (mục 6.2); (2) chênh lệch có còn tồn tại "
           "khi loại bỏ ảnh hưởng của thứ tự chạy hay không (mục 6.3); (3) mỗi lớp thực sự chặn được tấn công nào (mục 6.4–6.5); và (4) phải đánh đổi những gì khi cần truy vấn "
           "trên dữ liệu mã hóa và quản lý vòng đời khóa (mục 6.6–6.7); cuối cùng, mục 6.8 mở rộng sang replica set có bảo mật nội bộ cụm và Queryable Encryption. "
           "Mọi số liệu đều do script sinh ra; dữ liệu raw của Chương 5 không bị sửa.")
    w.caption("Bảng 6.1. Các thí nghiệm mở rộng")
    w.table(["Mã", "Thí nghiệm", "Câu hỏi", "Dữ liệu", "Máy đo"], [
        ["E0", "Thống kê suy luận", "RQ5, RQ8", "800 raw run gốc (C0–C4)", "Máy gốc (Ryzen 5 5500U)"],
        ["E1", "Ma trận tấn công", "RQ1, RQ7", "9 tấn công × 6 cấu hình C0–C5", "Máy thứ hai"],
        ["E2", "Tái lập RCBD", "RQ5, RQ8", f"{rcbd['design']['blocks']} khối × {len(rcbd['design']['configs'])} cấu hình × {len(rcbd['design']['workloads'])} workload", "Máy thứ hai"],
        ["E3", "Truy vấn trên trường mã hóa", "RQ4", f"4 phương án × {vn(eq['datasetSize'], 0)} document", "Máy thứ hai"],
        ["E4", "Quản lý khóa", "RQ4", f"{km['K1']['encryptedDocuments']} document, {km['K1']['deks']} DEK; {km['K2']['subjects']} chủ thể dữ liệu", "Máy thứ hai"],
        ["E5", "Replica set + Queryable Encryption", "RQ3, RQ4", f"3 node; 3 phương án × {vn(D['rq']['datasetSize'], 0)} document", "Máy thứ hai"],
    ], widths=[700, 2300, 1300, 2971, 1800])
    host, rt = env["host"], env["runtimes"]
    w.para(f"Máy thứ hai: {host['cpuModel']} ({host['physicalCoreCount']} nhân/{host['logicalCoreCount']} luồng), {vn(host['totalRamGiB'], 1)} GiB RAM, {host['os']}; "
           f"Docker {rt['dockerServer']}, Compose {rt['dockerCompose']}, MongoDB {rt['mongodbServer']} (cùng image mongo:8.0.13-noble), Node.js {rt['node'].lstrip('v')}, driver {rt['mongodbNodeDriver']}. "
           f"Giới hạn container giữ nguyên {vn(env['lab']['containerCpuLimit'], 0)} CPU và {vn(env['lab']['containerMemoryLimitBytes'] / 1024 ** 3, 0)} GiB RAM. Mọi lần dựng đều seed lại "
           f"dataset với checksum logic {R['checksum_short']}…, trùng với nghiên cứu gốc. Do cổng 27017 của máy bị dịch vụ khác chiếm, lab được publish ở 127.0.0.1:27027; "
           "binding vẫn chỉ ở loopback.")

    # ---------------- 6.2 ----------------
    w.h2("6.2. Phân tích thống kê suy luận trên 800 raw run")
    w.para("Đơn vị phân tích là latency trung bình của từng lần lặp (n = 10 cho mỗi cấu hình và tổ hợp workload/concurrency), vì các operation trong cùng một lần lặp không độc lập. "
           "Mỗi bước bổ sung lớp bảo mật (C1/C0, C2/C1, C3/C2, C4/C3) được so sánh trên 16 tổ hợp, tổng cộng 64 phép kiểm định. Kiểm định chính là Welch t-test hai phía [27]; "
           "Mann–Whitney U chính xác dùng để kiểm tra độ vững; Hedges' g đo cỡ hiệu ứng; p-value được hiệu chỉnh Holm–Bonferroni trên toàn bộ họ 64 phép [28]. Ở cấp độ lớp, "
           "trung vị của 16 thay đổi được ước lượng khoảng tin cậy bằng bootstrap 10.000 lần, kèm kiểm định dấu và Wilcoxon signed-rank. Cách làm này theo khuyến nghị đánh giá "
           "hiệu năng có kiểm định thống kê của Georges và cộng sự [24].")
    w.caption("Bảng 6.2. Kết quả kiểm định theo lớp bảo mật (dữ liệu gốc, thứ tự cố định)")
    rows = []
    for layer in stats["layerSummary"]:
        rows.append([
            f"{layer['comparison']} {LAYER_NAMES[layer['comparison']]}",
            pct(layer["medianLatencyChangePercent"], 2, sign=True),
            layer["medianLatencyChangeBootstrapCi95"].replace(".", ","),
            layer["positiveChanges"],
            p_value(layer["wilcoxonSignedRankP"]),
            f"{layer['significantOverhead']}/16",
            vn(layer["medianHedgesG"], 2),
            pct(layer["medianMinimumDetectableEffectPercent"], 1),
        ])
    w.table(["Lớp", "Δ latency trung vị", "CI95 bootstrap (%)", "Tổ hợp tăng", "Wilcoxon p", "Có ý nghĩa (Holm)", "g trung vị", "MDE trung vị"], rows,
            widths=[1900, 1050, 1300, 900, 1100, 1000, 850, 971], align=["left"] + ["center"] * 7)
    w.figure(charts / "forest-original-layers.png", "Hình 6.1. Thay đổi latency và CI 95% Welch của 64 phép so sánh trên dữ liệu gốc", 16.5)
    sig = [t for t in stats["tests"] if t["significantAt05"]]
    w.caption("Bảng 6.3. Các khác biệt còn có ý nghĩa sau hiệu chỉnh Holm")
    w.table(["So sánh", "Workload", "Δ latency", "CI95 của Δ", "Welch p", "Holm p", "Mann–Whitney p", "Hedges g"], [
        [t["comparison"], f"{t['workloadId']} c={t['concurrency']}", pct(t["latencyChangePercent"], 2, sign=True),
         f"[{vn(t['latencyChangeCi95LowPercent'], 2)}; {vn(t['latencyChangeCi95HighPercent'], 2)}]", p_value(t["welchP"]), p_value(t["holmP"]),
         p_value(t["mannWhitneyP"]), vn(t["hedgesG"], 2)] for t in sig
    ], widths=[1000, 1000, 1050, 1600, 1150, 1100, 1200, 971], align=["center"] * 8)
    w7 = next(t for t in stats["tests"] if t["comparison"] == "C4/C3" and t["workloadId"] == "W7")
    rbac = next(l for l in stats["layerSummary"] if l["comparison"] == "C2/C1")
    w.para(f"Kết quả cho thấy ba điểm. Thứ nhất, chỉ {len(sig)}/64 khác biệt có ý nghĩa sau hiệu chỉnh, và cả {len(sig)} đều là C4/C3 ở {', '.join(t['workloadId'] for t in sig)}: "
           "đúng các workload thực hiện mã hóa hoặc giải mã ở client trong cửa sổ đo. Đây là bằng chứng mạnh nhất của nghiên cứu: chi phí mật mã phía client của CSFLE là "
           "overhead duy nhất tách khỏi nhiễu ở mức từng workload với n = 10.")
    w.para(f"Thứ hai, aggregation W7 tăng {pct(w7['latencyChangePercent'], 1)} ở C4/C3 (Welch p = {p_value(w7['welchP'])}, g = {vn(w7['hedgesG'], 2)}) nhưng không còn ý nghĩa sau Holm. "
           f"Workload này không mã hóa gì, nên cơ chế hợp lý là kích thước document tăng (mục 6.6 đo được dữ liệu C4 lớn hơn {pct(R['storage_r_pct'], 1)}), khiến pipeline phải quét nhiều byte hơn.")
    w.para(f"Thứ ba, overhead RBAC xuất hiện ở {rbac['positiveChanges']} tổ hợp (Wilcoxon p = {p_value(rbac['wilcoxonSignedRankP'])}) nhưng không tổ hợp nào có ý nghĩa riêng lẻ. "
           f"Nguyên nhân là công suất kiểm định: hiệu ứng nhỏ nhất phát hiện được với 10 lần lặp là khoảng {pct(rbac['medianMinimumDetectableEffectPercent'], 0)}, lớn hơn nhiều so với "
           f"hiệu ứng quan sát được khoảng {pct(rbac['medianLatencyChangePercent'], 0)}. Muốn phát hiện g ≈ {vn(rbac['medianHedgesG'], 2)} với công suất 80% cần khoảng "
           f"{rbac['repetitionsNeededForMedianEffect']} lần lặp mỗi nhóm. Vì vậy các con số “RBAC +4,03%, TLS +3,08%” ở Chương 5 nên được hiểu là xu hướng nhỏ và nhất quán về hướng, "
           "chưa phải overhead đã được chứng minh cho từng workload. Do thứ tự chạy cố định, xu hướng này còn có thể chứa thành phần trôi theo thời gian; mục 6.3 kiểm tra điều đó.")

    # ---------------- 6.3 ----------------
    design = rcbd["design"]
    w.h2("6.3. Tái lập bằng thiết kế khối ngẫu nhiên đầy đủ (RCBD)")
    w.para(f"Trong thiết kế gốc, cấu hình chạy theo thứ tự C0→C4 nên mọi trôi chậm (nhiệt độ CPU, trạng thái máy ảo Docker Desktop, tải nền) bị lẫn với hiệu ứng cấu hình. "
           f"Thí nghiệm tái lập dùng {design['blocks']} khối; trong mỗi khối, cả {len(design['configs'])} cấu hình C0–C5 được chạy một lần theo một hoán vị ngẫu nhiên có seed, mỗi lần "
           f"trên container dựng mới và dataset seed lại. Mỗi lần chạy warm-up rồi đo {len(design['workloads'])} workload ({', '.join(WORKLOAD_NAMES.get(x, x) for x in design['workloads'])}) "
           f"với {vn(design['operationsPerWorkload'], 0)} operation mỗi workload (aggregation {design['aggregationOperations']}), thứ tự workload cũng ngẫu nhiên theo khối. "
           f"Tổng cộng {rcbd['integrity']['records']} lần dựng, {rcbd['integrity']['operationErrors']} lỗi operation, một checksum dataset duy nhất.")
    inter = rcbd["integrity"]["interference"]
    w.para("Phân tích được thực hiện trong từng khối nên trôi ở cấp khối bị triệt tiêu. Khi kiểm tra dữ liệu, "
           f"{len(inter)} trong {rcbd['integrity']['records'] * len(design['workloads'])} lần đo workload có median latency cao hơn "
           f"{rcbd['integrity']['interferenceFactor']} lần mức thông thường của chính cấu hình đó ("
           + "; ".join(f"khối {x['block']} {x['config']} {x['workload'].replace('c', ' c=')} ×{vn(x['factor'], 1)}" for x in inter)
           + "), dấu hiệu nhiễu từ máy host chứ không phải từ cấu hình. Những lần đo này kéo trung bình số học và t-test cặp đi rất xa, nên đề tài chọn "
           "chỉ số vững làm phân tích chính: latency trung vị (p50) của mỗi lần đo; thay đổi tương đối trong khối r = p50(cấu hình mới)/p50(cấu hình cũ) − 1; "
           "ước lượng là trung vị của r qua 20 khối với CI 95% bootstrap theo khối; kiểm định Wilcoxon signed-rank chính xác và hiệu chỉnh Holm cho "
           f"{sum(1 for t in rcbd['tests'] if t['includedInHolmFamily'])} phép so sánh cặp liền kề. Không loại bỏ lần đo nào; phân tích theo trung bình được giữ làm phân tích độ nhạy.")
    w.caption("Bảng 6.4. Latency trung vị p50 (ms, trung vị qua 20 khối) theo cấu hình trong RCBD")
    configs = design["configs"]
    desc = {(d["config"], d["workload"]): d for d in rcbd["descriptive"]}
    w.table(["Workload"] + configs, [[WORKLOAD_NAMES.get(wl, wl)] + [vn(desc[(c, wl)]["medianP50LatencyMs"], 3) for c in configs] for wl in design["workloads"]],
            widths=[2071] + [1166] * len(configs), align=["left"] + ["center"] * len(configs))
    w.caption("Bảng 6.5. Kết quả theo lớp trong RCBD (p50, Wilcoxon, Holm), phân tích độ nhạy và so sánh với nghiên cứu gốc")
    w.table(["Lớp", "Δ p50 trung vị", "CI95 bootstrap (%)", "Workload tăng", "Có ý nghĩa (Holm)", "Δ theo trung bình (độ nhạy)", "Nghiên cứu gốc"], [
        [f"{l['comparison']} {LAYER_NAMES.get(l['comparison'], '')}", pct(l["medianLatencyChangePercent"], 2, sign=True), l["bootstrapCi95"].replace(".", ","),
         l["workloadsWithIncrease"], f"{l['significantOverhead']}/{l['workloads']}", pct(l["sensitivityMedianMeanChangePercent"], 2, sign=True),
         pct(R["stats_layers"][l["comparison"]]["medianLatencyChangePercent"], 2, sign=True) if l["comparison"] in R["stats_layers"] else "—"]
        for l in rcbd["layerSummary"]
    ], widths=[2300, 1100, 1450, 1000, 1050, 1150, 1021], align=["left"] + ["center"] * 6)
    w.caption("Bảng 6.6. Chi tiết các so sánh cặp có ý nghĩa trong RCBD")
    sig_rcbd = [t for t in rcbd["tests"] if t["verdict"] != "Không khác biệt có ý nghĩa" and t["comparison"] != "C4/C0"]
    w.table(["So sánh", "Workload", "Δ p50", "CI95 bootstrap", "Khối tăng", "Wilcoxon p", "Holm p", "Cỡ hiệu ứng"], [
        [t["comparison"], WORKLOAD_NAMES.get(t["workload"], t["workload"]), pct(t["latencyChangePercent"], 2, sign=True),
         f"[{vn(t['ci95LowPercent'], 2)}; {vn(t['ci95HighPercent'], 2)}]", t["blocksWithIncrease"], p_value(t["wilcoxonP"]), p_value(t["holmP"]), vn(t["effectSizeLogRatio"], 2)]
        for t in sig_rcbd
    ] or [["—", "Không có so sánh nào có ý nghĩa", "", "", "", "", "", ""]], widths=[900, 1700, 1000, 1500, 900, 1050, 1050, 971], align=["center"] * 8)
    w.figure(charts / "rcbd-relative-latency.png", "Hình 6.2. Latency tương đối so với C0 trong cùng khối (RCBD)", 16)
    w.figure(charts / "layer-overhead-original-vs-rcbd.png", "Hình 6.3. Overhead trung vị theo lớp: nghiên cứu gốc và bản tái lập RCBD", 16)
    for text in R["rcbd_discussion"]:
        w.para(text)

    # ---------------- 6.4 ----------------
    w.h2("6.4. Ma trận tấn công thực nghiệm C0–C5")
    w.para("SEC01–SEC15 chứng minh chính sách của C4 hoạt động nhưng không cho biết lớp nào đóng mối đe dọa nào. Ma trận tấn công chạy cùng 9 tấn công trên cả sáu cấu hình, "
           "mỗi cấu hình được dựng mới và seed cùng dataset. Một tấn công được ghi là “thành công” khi đạt mục tiêu (đọc được dữ liệu, sửa được dữ liệu, thực thi được mã); "
           "“bị chặn” khi một control cụ thể ngăn được, và control đó được ghi lại từ thông báo lỗi hoặc bằng chứng thực tế.")
    w.caption("Bảng 6.7. Các tấn công và cách thực hiện")
    how = {
        "A1": "Client không credential gọi find trên employees",
        "A2": "Tài khoản ứng dụng đọc salaries và drop một collection canary",
        "A3": "hr_staff (C1: tài khoản dùng chung) đọc 3 trường nhạy cảm; ở C4 thử giải mã cả khi có master key",
        "A4": "Proxy TCP thụ động chụp lưu lượng một lần đọc document, tìm chuỗi citizenId/bankAccount/fullName",
        "A5": "root đọc document; kiểm tra trường nhạy cảm là plaintext hay BSON Binary subtype 6",
        "A6": "fsyncLock, sao chép volume, chạy mongod --noauth trên bản sao rồi đọc document",
        "A7": "Tài khoản ứng dụng gửi filter $where chứa JavaScript",
        "A8": "Gửi {\"$ne\": null} vào handler tra cứu theo employeeCode và email",
        "A9": "Tài khoản ứng dụng insert salary/citizenId/bankAccount dạng rõ",
    }
    w.table(["Mã", "Mối đe dọa", "Tấn công", "Cách thực hiện"], [[a["id"], a["threat"], a["title"], how[a["id"]]] for a in attack["attacks"]],
            widths=[600, 900, 3300, 4271])
    w.figure(charts / "attack-matrix.png", "Hình 6.4. Ma trận tấn công thực nghiệm trên sáu cấu hình", 16.5)
    mcfg = list(attack["matrix"].keys())
    w.caption("Bảng 6.8. Control chặn từng tấn công (“—” = tấn công thành công)")
    w.table(["Mã"] + mcfg, [[a["id"]] + [attack["matrix"][c][a["id"]]["control"] for c in mcfg] for a in attack["attacks"]],
            widths=[600] + [1411] * len(mcfg), align=["center"] * (len(mcfg) + 1))
    a4c0 = attack["matrix"]["C0"]["A4"]["evidence"]
    a4c3 = attack["matrix"]["C3"]["A4"]["evidence"]
    a6c3 = attack["matrix"]["C3"]["A6"]["evidence"]
    a3c4 = attack["matrix"]["C4"]["A3"]["detail"]
    blocked = [sum(1 for a in attack["attacks"] if attack["matrix"][c][a["id"]]["outcome"] == "BLOCKED") for c in mcfg]
    w.para(f"Số tấn công bị chặn tăng đơn điệu {' → '.join(str(b) for b in blocked)} (trên 9) từ C0 đến C5, và mỗi bước khớp với đúng một nhóm control: Authentication đóng A1; "
           "least-privilege RBAC đóng A2; TLS đóng A4; CSFLE đóng đồng thời A3, A5 và A6; C5 đóng A7, A8 và A9.")
    w.para(f"Nghe lén (A4): ở C0–C2, proxy chụp {vn(a4c0['bytesCaptured'], 0)}–{vn(attack['matrix']['C2']['A4']['evidence']['bytesCaptured'], 0)} byte và thấy nguyên văn citizenId, "
           f"bankAccount và fullName. Ở C3, {vn(a4c3['bytesCaptured'], 0)} byte chụp được bắt đầu bằng bản ghi TLS handshake và không chứa chuỗi nào. "
           "SCRAM-SHA-256 không gửi mật khẩu, nhưng kết quả truy vấn vẫn đi dạng rõ nếu không có TLS.")
    w.para(f"Đánh cắp đĩa (A6): mongod --noauth trên bản sao volume của C3 đọc được citizenId = \"{a6c3.get('citizenIdValue')}\" và salary kiểu number, dù C3 đã bật authentication, "
           "least privilege và TLS. Authentication chỉ bảo vệ đường truy cập qua mongod, không bảo vệ file dữ liệu. Ở C4 cả ba trường là binary subtype 6. Đây là bằng chứng thực "
           "nghiệm cho nhận định ở mục 3.7: với Community không có Encryption at Rest, CSFLE là lớp duy nhất bảo vệ trường nhạy cảm trong backup và trên đĩa.")
    w.para("Lỗ hổng phân quyền cấp trường (A3): ở C2 và C3, hr_staff đọc được lương dạng rõ dù SEC05 (đọc collection salaries) báo PASS. Nguyên nhân là RBAC của MongoDB cấp quyền "
           "ở mức collection, trong khi salary được nhúng trong employees. Bài học về phương pháp: một security test PASS chỉ chứng minh điều nó kiểm tra; mục tiêu bảo vệ dữ liệu "
           f"phải được kiểm chứng ở mức dữ liệu. Ở C4, hr_staff chỉ thấy ciphertext và việc giải mã thất bại vì không có quyền find trên key vault ({a3c4.split(':')[0]}). "
           "C5 đóng lỗ hổng ngay ở tầng phân quyền bằng view.")
    w.para("Ba tấn công còn thành công ở C4 (A7, A8, A9) đều dùng chính tài khoản ứng dụng hợp lệ, nên authentication, RBAC, TLS và CSFLE đều không chặn được. Điều này xác nhận "
           "giả thuyết H5: mô hình C0–C4 tập trung vào ai truy cập và dữ liệu đi/nằm ở đâu, nhưng chưa kiểm soát nội dung yêu cầu và tính toàn vẹn của dữ liệu được ghi.")

    # ---------------- 6.5 ----------------
    w.h2("6.5. Cấu hình C5: kết quả kiểm thử và chi phí")
    passed = sum(1 for r in sec5["results"] if r["status"] == "PASS")
    w.para(f"C5 chạy toàn bộ SEC01–SEC22; kết quả {passed}/{len(sec5['results'])} PASS. SEC01–SEC15 giữ nguyên ý nghĩa, riêng SEC04 kiểm tra hr_staff đọc view thay cho collection gốc. "
           "Bảng 6.9 trình bày bảy test bổ sung.")
    w.caption("Bảng 6.9. Kết quả SEC16–SEC22 trên C5")
    w.table(["ID", "Kỳ vọng", "Kết quả thực tế", "Trạng thái"], [
        [r["testId"], r["expected"], r["actual"] if r["actual"] != "Rejected" else f"Rejected: {r['message'][:70]}", r["status"]]
        for r in sec5["results"] if int(r["testId"][3:]) >= 16
    ], widths=[800, 3700, 3671, 900])
    c5 = next((l for l in rcbd["layerSummary"] if l["comparison"] == "C5/C4"), None)
    if c5:
        w.para(f"Về chi phí, RCBD cho trung vị thay đổi latency p50 C5/C4 là {pct(c5['medianLatencyChangePercent'], 2, sign=True)} (CI95 bootstrap {c5['bootstrapCi95'].replace('.', ',')}%), "
               f"với {c5['significantOverhead']}/{c5['workloads']} workload tăng có ý nghĩa. {R['c5_cost_sentence']}")

    # ---------------- 6.6 ----------------
    w.h2("6.6. Truy vấn trên trường mã hóa, chi phí lưu trữ và rò rỉ tần suất")
    w.para("C4 dùng randomized CSFLE nên server không thể tìm nhân viên theo citizenId. Thí nghiệm E3 so sánh bốn phương án trên cùng server C4 (auth + TLS như nhau): "
           "P – plaintext có index (tương đương C3); D – deterministic CSFLE có index trên ciphertext; R – randomized CSFLE như C4, tra cứu bằng cách quét và giải mã ở client; "
           "H – randomized CSFLE kèm blind index HMAC-SHA-256 có index. Mỗi phương án nạp 10.000 document; P, D, H đo 5 × 1.000 lần tra cứu, R đo 5 × 5 lần do mỗi lần tra cứu "
           "phải giải mã trung bình một nửa collection. Kết quả trả về được đối chiếu đúng nhân viên ở mọi lần tra cứu.")
    w.caption("Bảng 6.10. Tra cứu theo citizenId và chi phí lưu trữ")
    w.table(["Phương án", "Latency TB (ms)", "P95 (ms)", "So với P", "Kế hoạch thực thi", "Docs examined", "avgObjSize (B)", "Dữ liệu so với P"], [
        [f"{r['variant']} – {r['label']}", vn(r["meanLatencyMs"], 3), vn(r["p95LatencyMs"], 3), f"×{vn(r['slowdownVsPlaintext'], 2)}", r["planStage"], str(r["docsExamined"]),
         vn(r["avgObjSizeBytes"], 0), pct(r["dataSizeVsPlaintextPercent"], 1, sign=True)] for r in eq["rows"]
    ], widths=[2100, 950, 850, 850, 1500, 950, 900, 971], align=["left"] + ["center"] * 7)
    w.figure(charts / "encrypted-query-latency.png", "Hình 6.5. Latency tra cứu theo citizenId của bốn phương án (thang log)", 16)
    w.figure(charts / "encryption-storage.png", "Hình 6.6. Kích thước document trung bình theo phương án bảo vệ", 15)
    leak = eq["leakage"]
    w.caption("Bảng 6.11. Tấn công phân tích tần suất trên trường salary")
    w.table(["Phương án", "Ciphertext khác nhau", "Mức lương thật", "Khôi phục – phụ trợ chính xác", "Khôi phục – phụ trợ độc lập", "Đoán mù"], [
        [name, vn(leak[key]["exactAuxiliary"]["distinctStoredValues"], 0), str(leak[key]["exactAuxiliary"]["distinctPlaintextValues"]),
         pct(leak[key]["exactAuxiliary"]["recoveryRatePercent"], 2), pct(leak[key]["independentAuxiliary"]["recoveryRatePercent"], 2),
         pct(leak[key]["exactAuxiliary"]["blindGuessBaselinePercent"], 2)]
        for key, name in (("D", "D – Deterministic"), ("R", "R – Randomized"))
    ], widths=[1700, 1400, 1200, 1700, 1700, 1371], align=["left"] + ["center"] * 5)
    w.figure(charts / "frequency-attack.png", "Hình 6.7. Tỷ lệ bản ghi bị khôi phục mức lương bằng phân tích tần suất", 15)
    for text in R["eq_discussion"]:
        w.para(text)

    # ---------------- 6.7 ----------------
    k1, k2, k3 = km["K1"], km["K2"], km["K3"]
    w.h2("6.7. Quản lý khóa: xoay vòng CMK và crypto-shredding")
    w.para("Thí nghiệm E4 dùng các key vault riêng trên server C4, với CMK sinh ngẫu nhiên trong bộ nhớ và không ghi ra đĩa. K1 tạo 10 DEK bọc bởi CMK v1, mã hóa 1.000 document, "
           "rồi gọi rewrapManyDataKey sang CMK v2. K2 tạo mỗi chủ thể dữ liệu một DEK (100 nhân viên), xóa DEK của một nhân viên rồi dùng một client mới giải mã toàn bộ. "
           "K3 kiểm tra một instance ClientEncryption đã dùng DEK trước khi xóa.")
    w.caption("Bảng 6.12. Kết quả thí nghiệm quản lý khóa")
    w.table(["Kiểm tra", "Kết quả"], [
        ["K1 – Số DEK được bọc lại / thời gian", f"{k1['rewrappedKeys']}/{k1['deks']} DEK trong {vn(k1['rewrapDurationMs'], 1)} ms"],
        ["K1 – Ciphertext trong collection sau xoay vòng", "Giữ nguyên từng byte" if k1["collectionCiphertextByteIdentical"] else "Bị thay đổi"],
        ["K1 – Key material đã bọc trong key vault", "Đã thay đổi; provider = " + ", ".join(k1["masterKeyProviderAfter"]) if k1["wrappedKeyMaterialChanged"] else "Không đổi"],
        ["K1 – Giải mã chỉ với CMK v2", f"{k1['decryptWithNewCmkOnly']['decrypted']}/{k1['decryptWithNewCmkOnly']['total']} document"],
        ["K1 – Giải mã chỉ với CMK v1 (đã thu hồi)", f"{k1['decryptWithOldCmkOnly']['decrypted']}/{k1['decryptWithOldCmkOnly']['total']} document"],
        ["K2 – Xóa DEK của " + k2["victim"], f"deletedCount = {k2['deleteKeyDeletedCount']}; {vn(k2['deleteKeyDurationMs'], 1)} ms; ciphertext vẫn còn trong collection"],
        ["K2 – Client mới sau shredding", f"{k2['afterShreddingFreshClient']['readable']} chủ thể đọc được; {k2['afterShreddingFreshClient']['unreadable']} không giải mã được ({k2['victim']})"],
        ["K3 – Instance cũ ngay sau khi xóa DEK", "Vẫn giải mã được (DEK còn trong cache)" if k3["sameInstanceDecryptRightAfterDelete"] else "Không giải mã được"],
    ], widths=[3800, 5271])
    w.para("K1 xác nhận lợi ích của envelope encryption: đổi CMK chỉ ghi lại các DEK trong key vault, ciphertext trong collection không đổi, nên chi phí xoay vòng tỷ lệ với số DEK "
           "chứ không với khối lượng dữ liệu. Sau xoay vòng, CMK cũ không còn giải mã được, đáp ứng yêu cầu giới hạn thời gian sử dụng khóa của NIST SP 800-57 [29].")
    w.para("K2 cho thấy crypto-shredding là cơ chế “xóa” khả thi cho dữ liệu đã lan vào backup: ciphertext vẫn còn nhưng không ai giải mã được, kể cả DBA. Điều kiện là mọi bản sao "
           "của key vault (kể cả backup của key vault) cũng phải xóa DEK đó. "
           + ("K3 chỉ ra một chi tiết vận hành quan trọng: instance đã nạp DEK vẫn giải mã được ngay sau khi xóa vì libmongocrypt giữ DEK trong cache, nên quy trình xóa dữ liệu cá nhân "
              "phải tính đến thời gian sống của cache hoặc khởi động lại các tiến trình ứng dụng." if k3["sameInstanceDecryptRightAfterDelete"] else
              "K3 cho thấy cả instance cũ cũng không giải mã được ngay sau khi xóa DEK."))

    # ---------------- 6.8 replica set + QE ----------------
    rq = D["rq"]
    w.h2("6.8. Replica set bảo mật và Queryable Encryption")
    w.para("Các thí nghiệm trước dùng một mongod standalone, trong khi production thường chạy replica set và Queryable Encryption (QE) chỉ hoạt động trên "
           "replica set hoặc sharded cluster. Thí nghiệm E5 dựng replica set rs0 gồm ba node (mongo1 ưu tiên làm primary), mỗi node có giới hạn tài nguyên như C0–C5 "
           "và áp dụng toàn bộ hardening của C5 ở tầng server. Có thêm hai cơ chế bảo mật nội bộ cụm: các thành viên xác thực lẫn nhau bằng keyFile dùng chung, "
           "và mọi kết nối (client–server lẫn giữa các thành viên) đều bắt buộc TLS với một chứng chỉ thành viên có SAN cho mongo1–mongo3 và EKU serverAuth/clientAuth. "
           "Cụm được khởi tạo bằng localhost exception đúng một lần (rs.initiate và tạo user đầu tiên); sau đó mọi kết nối đều phải xác thực.")
    w.caption("Bảng 6.13. Kiểm thử bảo mật của replica set")
    w.table(["ID", "Kỳ vọng", "Kết quả thực tế", "Trạng thái"], [[r["testId"], r["expected"], r["actual"], r["status"]] for r in rq["security"]],
            widths=[700, 3300, 4171, 900])
    rs05 = next(r for r in rq["security"] if r["testId"] == "RS05")
    w.para(f"Cả {sum(1 for r in rq['security'] if r['status'] == 'PASS')}/{len(rq['security'])} test đạt. Ba kết quả đáng chú ý. Thứ nhất, RS04 cho thấy nội dung keyFile "
           "chính là mật khẩu của tài khoản nội bộ __system có toàn quyền trên cụm; vì vậy keyFile phải được bảo vệ như mật khẩu root, và production nên chuyển sang xác thực "
           "thành viên bằng X.509 [7]. Thứ hai, RS06 xác nhận dữ liệu QE vẫn là ciphertext trên secondary và trong oplog. Đáng chú ý, các insert QE xuất hiện trong oplog "
           "dưới dạng applyOps vì server ghi document và metadata trong một transaction nội bộ. Nếu không mã hóa ở client, mỗi bản ghi nhạy cảm sẽ được nhân bản dạng rõ "
           "ra mọi node, mọi oplog và mọi backup. Thứ ba, RS05 cho thấy w:majority chỉ bảo đảm oplog đã bền vững trên đa số node; trong lần đo này bản ghi được ack sau "
           f"{rs05['actual'].split('sau ')[1].split(';')[0].replace('.', ',')} nhưng chỉ đọc thấy trên secondary sau khoảng {vn(min(rs05['lagMs']), 0)}–{vn(max(rs05['lagMs']), 0)} ms, "
           "khi cụm vừa trải qua đợt ghi QE nặng.")
    w.para(f"Về QE, collection employees_qe được tạo bằng createEncryptedCollection với ba trường: citizenId (equality), salary (range, min = 0, max = 100.000.000, "
           f"sparsity = 2, trimFactor = 6) và bankAccount (mã hóa, không truy vấn); contention factor = {rq['contentionFactor']}. Vì Community không có automatic encryption, "
           "client dùng explicit encryption (algorithm Indexed/Range/Unindexed) với chế độ bypassQueryAnalysis; việc giải mã kết quả vẫn diễn ra tự động. "
           "QE được so sánh với P (plaintext có index) và D (CSFLE deterministic cho citizenId, randomized cho salary) trên cùng replica set; truy vấn khoảng lấy "
           f"các nhân viên có lương trong một dải 2 triệu đồng (trung bình {vn(rq['range']['averageMatchedDocuments'], 0)} document), và kết quả được đối chiếu đúng số lượng ở mọi lần.")
    mb = lambda b: b / 1e6
    qe_total = rq["storage"]["QE_total"]
    w.caption("Bảng 6.14. Queryable Encryption so với plaintext và deterministic CSFLE trên replica set")
    w.table(["Chỉ số (p50)", "P – plaintext", "D – deterministic", "QE"], [
        ["Nạp 10.000 document (doc/s)", vn(rq["seed"]["P"]["docsPerSecond"], 0), vn(rq["seed"]["D"]["docsPerSecond"], 0), vn(rq["seed"]["QE"]["docsPerSecond"], 0)],
        ["Insert một document, w:majority (ms)", vn(rq["insertLatency"]["P"]["p50Ms"], 2), vn(rq["insertLatency"]["D"]["p50Ms"], 2), vn(rq["insertLatency"]["QE"]["p50Ms"], 2)],
        ["Truy vấn bằng citizenId (ms)", vn(rq["equality"]["P"]["p50Ms"], 3), vn(rq["equality"]["D"]["p50Ms"], 3), vn(rq["equality"]["QE"]["p50Ms"], 3)],
        ["Truy vấn khoảng salary (ms)", vn(rq["range"]["P"]["p50Ms"], 2), "Không hỗ trợ", vn(rq["range"]["QE"]["p50Ms"], 2)],
        ["Dữ liệu (MB)", vn(mb(rq["storage"]["P"]["dataSizeBytes"]), 1), vn(mb(rq["storage"]["D"]["dataSizeBytes"]), 1),
         f"{vn(mb(qe_total['dataSizeBytes']), 1)} (gồm ESC {vn(mb(rq['storage']['QE_esc']['dataSizeBytes']), 1)}, ECOC {vn(mb(rq['storage']['QE_ecoc']['dataSizeBytes']), 1)})"],
        ["Index (MB)", vn(mb(rq["storage"]["P"]["totalIndexSizeBytes"]), 1), vn(mb(rq["storage"]["D"]["totalIndexSizeBytes"]), 1), vn(mb(qe_total["totalIndexSizeBytes"]), 1)],
        ["Tag __safeContent__ mỗi document", "—", "—", vn(rq["leakage"]["safeContentTagsPerDocument"], 0)],
        ["Khôi phục salary bằng phân tích tần suất", "Dạng rõ", "Không áp dụng (salary randomized)", pct(rq["leakage"]["salaryFrequencyAttackExactAux"]["recoveryRatePercent"], 2)],
    ], widths=[3100, 1700, 1900, 2371], align=["left", "center", "center", "center"])
    w.figure(charts / "replica-qe-latency.png", "Hình 6.8. Chi phí truy vấn và ghi của Queryable Encryption trên replica set (p50, thang log)", 16)
    w.figure(charts / "replica-qe-storage.png", "Hình 6.9. Dung lượng dữ liệu, metadata và index của QE so với plaintext và deterministic", 16)
    eqr = rq["equality"]["QE"]["p50Ms"] / rq["equality"]["P"]["p50Ms"]
    rgr = rq["range"]["QE"]["p50Ms"] / rq["range"]["P"]["p50Ms"]
    seedr = rq["seed"]["P"]["docsPerSecond"] / rq["seed"]["QE"]["docsPerSecond"]
    stor = (qe_total["dataSizeBytes"] + qe_total["totalIndexSizeBytes"]) / (rq["storage"]["P"]["dataSizeBytes"] + rq["storage"]["P"]["totalIndexSizeBytes"])
    w.para(f"QE là phương án duy nhất trong đề tài vừa hỗ trợ truy vấn bằng lẫn truy vấn khoảng trên server, vừa không làm lộ phân phối tần suất trước kẻ tấn công có bản sao "
           f"dữ liệu: {vn(rq['leakage']['distinctCitizenIdCiphertexts'], 0)} ciphertext citizenId khác nhau, {vn(rq['leakage']['distinctSafeContentTags'], 0)} tag khác nhau, "
           f"và tấn công tần suất với dữ liệu phụ trợ chính xác khôi phục {pct(rq['leakage']['salaryFrequencyAttackExactAux']['recoveryRatePercent'], 0)}, so với 100% của "
           f"deterministic ở mục 6.6. Truy vấn bằng vẫn dùng index (1 key, 1 document được đọc) và chỉ chậm ×{vn(eqr, 1)} so với plaintext; truy vấn khoảng chậm ×{vn(rgr, 1)} "
           "vì client phải sinh token cho các nút của cây khoảng và server phải so khớp nhiều tag.")
    w.para(f"Cái giá nằm ở phía ghi và lưu trữ. Nạp dữ liệu hàng loạt chậm hơn khoảng {vn(seedr, 0)} lần ({vn(rq['seed']['QE']['docsPerSecond'], 0)} so với "
           f"{vn(rq['seed']['P']['docsPerSecond'], 0)} doc/s), vì mỗi document cần mã hóa range với {vn(rq['leakage']['safeContentTagsPerDocument'], 0)} tag và một transaction "
           f"ghi thêm token vào ESC/ECOC (sau khi nạp, mỗi collection metadata có {vn(rq['storage']['QE_esc']['documents'], 0)} document). Tổng dung lượng dữ liệu và index "
           f"lớn gấp khoảng {vn(stor, 1)} lần plaintext. Với insert đơn lẻ, chi phí được che bớt bởi độ trễ w:majority ({vn(rq['insertLatency']['QE']['p50Ms'], 1)} so với "
           f"{vn(rq['insertLatency']['P']['p50Ms'], 1)} ms). ECOC tăng theo số lần ghi và cần compactStructuredEncryptionData định kỳ. QE không che được mẫu truy cập và số "
           "lượng kết quả trước kẻ quan sát liên tục [47], [48].")
    w.para("Từ đó, quy tắc chọn chế độ được hoàn thiện như sau. Trường không cần truy vấn dùng randomized CSFLE. Trường định danh duy nhất cần tra cứu với tần suất ghi cao "
           "dùng deterministic hoặc blind index. Trường cần truy vấn bằng hoặc khoảng mà có miền giá trị nhỏ (lương, tuổi, ngày sinh) dùng QE, chấp nhận chi phí ghi và lưu trữ, "
           "vì deterministic trên các trường này bị phân tích tần suất khôi phục.")
    wc = rq["writeConcern"]
    w.para(f"Cuối cùng, chi phí của độ bền: insert với w:1 có p50 {vn(wc['w1']['p50Ms'], 2)} ms, còn w:majority là {vn(wc['majority']['p50Ms'], 2)} ms "
           f"(×{vn(wc['majority']['p50Ms'] / wc['w1']['p50Ms'], 1)}). w:majority bảo đảm bản ghi không bị mất khi primary gặp sự cố và failover, tức phục vụ Integrity và "
           "Availability trong mô hình CIA. Đây là ví dụ cho thấy “chi phí bảo mật” không chỉ đến từ mã hóa mà còn từ các bảo đảm về độ bền, và trên cụm nhiều máy thật, "
           "mức chi phí này sẽ phụ thuộc vào độ trễ mạng giữa các node.")

    # ---------------- 6.9 ----------------
    w.h2("6.9. Ma trận Security–Performance cập nhật và khuyến nghị")
    w.caption("Bảng 6.15. Ma trận bảo mật – hiệu năng tổng hợp C0–C5")
    rows = []
    for c, b in zip(mcfg, blocked):
        changes = [100 * (desc[(c, wl)]["medianP50LatencyMs"] - desc[("C0", wl)]["medianP50LatencyMs"]) / desc[("C0", wl)]["medianP50LatencyMs"] for wl in design["workloads"]]
        changes.sort()
        median = (changes[len(changes) // 2 - 1] + changes[len(changes) // 2]) / 2
        rows.append([c, R["controls"][c], f"{b}/9", pct(median, 1, sign=True) if c != "C0" else "0 (tham chiếu)",
                     pct(desc[(c, "W10c1")]["medianP50LatencyMs"] / desc[("C0", "W10c1")]["medianP50LatencyMs"] * 100 - 100, 1, sign=True) if c != "C0" else "0", R["usage"][c]])
    w.table(["Cấu hình", "Control", "Tấn công bị chặn", "Δ p50 trung vị 8 workload so với C0 (RCBD)", "Δ p50 W10 so với C0", "Khuyến nghị sử dụng"], rows,
            widths=[800, 2300, 900, 1400, 1000, 2671], align=["center", "left", "center", "center", "center", "left"])
    w.para("Khuyến nghị triển khai cho hệ thống chứa dữ liệu nhân sự tương tự SecureHR:")
    w.bullets(R["recommendations"])

    # ---------------- 6.9 ----------------
    w.h2("6.10. Trả lời các câu hỏi nghiên cứu bổ sung")
    for text in R["rq_answers"]:
        w.para(text)

    # ---------------- 6.10 ----------------
    w.h2("6.11. Các mối đe dọa đến tính hợp lệ")
    w.para("Theo phân loại của Wohlin và cộng sự [33], các mối đe dọa chính và cách đề tài xử lý như sau:")
    w.bullets(R["validity"])

    w.h2("6.12. Tiểu kết chương")
    w.para(R["chapter_summary"])
