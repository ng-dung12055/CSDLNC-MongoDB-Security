"""Interpretation text for the upgraded report. Numbers are injected from results."""
from docx_helpers import p_value, pct, vn


def _layer(rows, comparison):
    return next((row for row in rows if row["comparison"] == comparison), None)


def derive(D):
    stats, rcbd, attack, eq, km, sec5, validation = D["stats"], D["rcbd"], D["attack"], D["eq"], D["km"], D["sec5"], D["validation"]
    from inferential_py import t_half_width  # local helper (see below)

    R = {}
    R["sec5_total"] = len(sec5["results"])
    R["sec5_pass"] = sum(1 for r in sec5["results"] if r["status"] == "PASS")
    layers = {row["comparison"]: row for row in stats["layerSummary"]}
    R["stats_layers"] = layers
    sig = [t for t in stats["tests"] if t["significantAt05"]]
    R["stats_sig_total"] = len(sig)
    R["stats_sig_list"] = ", ".join(t["workloadId"] for t in sig)
    R["p_auth"] = p_value(layers["C1/C0"]["wilcoxonSignedRankP"])
    R["p_rbac"] = p_value(layers["C2/C1"]["wilcoxonSignedRankP"])
    R["p_tls"] = p_value(layers["C3/C2"]["wilcoxonSignedRankP"])
    R["p_csfle"] = p_value(layers["C4/C3"]["wilcoxonSignedRankP"])
    needed = [layers[c]["repetitionsNeededForMedianEffect"] for c in ("C2/C1", "C3/C2", "C4/C3") if layers[c]["repetitionsNeededForMedianEffect"]]
    R["n_needed_range"] = f"{min(needed)}–{max(needed)}"

    R["validation_ci"] = []
    for workload in ("W3", "W6", "W8"):
        c3 = next(g for g in validation["groups"] if g["config"] == "C3" and g["workloadId"] == workload)
        c4 = next(g for g in validation["groups"] if g["config"] == "C4" and g["workloadId"] == workload)
        R["validation_ci"].append([f"±{vn(t_half_width(c3['runMeanLatenciesMs']), 3)}", f"±{vn(t_half_width(c4['runMeanLatenciesMs']), 3)}"])

    R["checksum_short"] = next(iter(attack["datasetChecksums"].values()))[:16]
    rows = {row["variant"]: row for row in eq["rows"]}
    R["storage_r_pct"] = rows["R"]["dataSizeVsPlaintextPercent"]

    # ---------- RCBD ----------
    rl = {row["comparison"]: row for row in rcbd["layerSummary"]}
    rt = rcbd["tests"]
    R.update(rcbd_text(stats, rl, rt, rcbd))

    # ---------- encrypted query ----------
    leak = eq["leakage"]
    R["eq_discussion"] = [
        f"Về hiệu năng, deterministic (D) và blind index (H) giữ được truy vấn dùng index (IXSCAN, 1 document được đọc) với latency lần lượt ×{vn(rows['D']['slowdownVsPlaintext'], 2)} "
        f"và ×{vn(rows['H']['slowdownVsPlaintext'], 2)} so với plaintext; phần tăng thêm chủ yếu là một lần mã hóa giá trị tìm kiếm (hoặc tính HMAC) và một lần giải mã kết quả ở client. "
        f"Ngược lại, randomized (R) buộc ứng dụng quét và giải mã ở client, chậm ×{vn(rows['R']['slowdownVsPlaintext'], 0)} ({vn(rows['R']['meanLatencyMs'], 1)} ms mỗi lần tra cứu) "
        "và tăng tuyến tính theo kích thước collection, nên không dùng được cho tra cứu trực tuyến.",
        f"Về lưu trữ, mã hóa ba trường làm document tăng từ {vn(rows['P']['avgObjSizeBytes'], 0)} lên {vn(rows['R']['avgObjSizeBytes'], 0)} byte "
        f"({pct(rows['R']['dataSizeVsPlaintextPercent'], 1, sign=True)} dung lượng dữ liệu), vì mỗi ciphertext mang thêm key ID, IV và HMAC và được bọc thành BSON Binary. "
        "Mức tăng này giải thích hợp lý vì sao aggregation W7, vốn không đụng tới trường mã hóa, vẫn chậm hơn ở C4: pipeline phải đọc nhiều byte hơn.",
        f"Về rò rỉ, deterministic biến 10.000 mức lương thành đúng {vn(leak['D']['exactAuxiliary']['distinctStoredValues'], 0)} ciphertext khác nhau, bằng số mức lương thật, nên phân phối "
        f"tần suất lộ nguyên vẹn. Với dữ liệu phụ trợ chính xác, kẻ tấn công khôi phục {pct(leak['D']['exactAuxiliary']['recoveryRatePercent'], 2)} bản ghi; với dữ liệu phụ trợ "
        f"từ một mẫu độc lập cùng phân phối, tỷ lệ là {pct(leak['D']['independentAuxiliary']['recoveryRatePercent'], 2)}, so với mức đoán mù {pct(leak['D']['exactAuxiliary']['blindGuessBaselinePercent'], 2)}. "
        f"Randomized tạo {vn(leak['R']['exactAuxiliary']['distinctStoredValues'], 0)} ciphertext khác nhau và tỷ lệ khôi phục chỉ {pct(leak['R']['exactAuxiliary']['recoveryRatePercent'], 2)}. "
        "Kết quả phù hợp với Naveed và cộng sự [22]: mức độ rò rỉ của deterministic phụ thuộc vào cardinality của trường và chất lượng dữ liệu phụ trợ; khi phân phối gần đều "
        "và dữ liệu phụ trợ không khớp chính xác, thứ hạng tần suất bị đảo và tấn công kém hiệu quả hơn nhiều.",
        f"Từ đó rút ra quy tắc chọn chế độ: citizenId là duy nhất ({vn(leak['citizenIdDeterministicDistinct'], 0)} ciphertext cho 10.000 giá trị) nên deterministic hoặc blind index "
        "chỉ lộ quan hệ bằng nhau, chấp nhận được khi nghiệp vụ cần tra cứu theo số định danh. salary và bankAccount có cardinality thấp hoặc không cần tìm kiếm, nên phải giữ "
        "randomized. Blind index có ưu điểm là trường gốc vẫn randomized và khóa HMAC có thể quản lý tách biệt, đổi lại phải tự vận hành thêm một khóa và một trường phụ.",
    ]

    R["controls"] = {
        "C0": "Không",
        "C1": "SCRAM-SHA-256; readWrite",
        "C2": "+ Least-privilege RBAC",
        "C3": "+ requireTLS",
        "C4": "+ Explicit CSFLE (randomized)",
        "C5": "+ View, $jsonSchema, JS off, input guard",
    }
    R["usage"] = {
        "C0": "Chỉ làm baseline trong lab cô lập",
        "C1": "Không khuyến nghị: tài khoản ứng dụng có quyền phá hủy",
        "C2": "Mạng tin cậy tuyệt đối; không có dữ liệu nhạy cảm",
        "C3": "Mức tối thiểu cho môi trường thật khi không có trường nhạy cảm",
        "C4": "Dữ liệu cá nhân nhạy cảm; cần thêm control tầng ứng dụng",
        "C5": "Khuyến nghị cho SecureHR và hệ thống tương tự",
    }
    R["recommendations"] = [
        "Không bao giờ triển khai C0/C1: A1 và A2 cho thấy chỉ một credential ứng dụng bị lộ cũng đủ phá hủy collection khi dùng role built-in readWrite.",
        "Thiết kế RBAC theo dữ liệu chứ không chỉ theo collection: trường nhạy cảm nhúng trong document phải được tách bằng view, collection riêng hoặc CSFLE; kiểm thử phải đọc chính trường đó.",
        "Bật TLS cho mọi kết nối kể cả mạng nội bộ; chi phí đo được nhỏ so với nhiễu, trong khi A4 cho thấy dữ liệu đi dạng rõ hoàn toàn nếu thiếu TLS.",
        "Với MongoDB Community, CSFLE là lớp duy nhất bảo vệ trường nhạy cảm trước DBA, server bị chiếm và bản sao đĩa/backup (A5, A6). Dùng randomized cho salary/bankAccount; deterministic hoặc blind index chỉ cho trường định danh duy nhất cần tra cứu.",
        "Kết hợp CSFLE với $jsonSchema bsonType binData để server từ chối ghi plaintext; tắt server-side JavaScript; kiểm tra kiểu dữ liệu đầu vào ở mọi handler.",
        "Quản lý khóa bằng KMS thật, xoay vòng CMK định kỳ bằng rewrapManyDataKey; với yêu cầu xóa dữ liệu cá nhân, dùng DEK theo chủ thể và crypto-shredding, xóa cả bản sao key vault và khởi động lại tiến trình để xóa cache DEK.",
        "Với trường cần truy vấn bằng hoặc khoảng mà miền giá trị nhỏ (lương, ngày sinh), dùng Queryable Encryption thay cho deterministic; dự trù dung lượng metadata và lịch compaction ECOC.",
        "Triển khai replica set với TLS giữa các thành viên, bảo vệ keyFile như mật khẩu root hoặc chuyển sang X.509 cho xác thực thành viên; dùng w:majority cho dữ liệu nghiệp vụ quan trọng và nhớ rằng oplog và backup nhân bản mọi trường không được mã hóa ở client.",
    ]

    blocked = {c: sum(1 for a in attack["attacks"] if attack["matrix"][c][a["id"]]["outcome"] == "BLOCKED") for c in attack["matrix"]}
    R["rq_answers"] = [
        f"RQ7 – Mối đe dọa còn lại sau C4: ma trận tấn công cho thấy C4 chặn {blocked['C4']}/9 tấn công. Ba tấn công còn thành công đều đi qua tài khoản ứng dụng hợp lệ: "
        "server-side JavaScript injection (A7), operator injection qua API (A8) và ghi trường nhạy cảm dạng rõ (A9). Control bổ sung tương ứng là javascriptEnabled=false, "
        f"input guard ở ứng dụng và $jsonSchema; C5 áp dụng cả ba và chặn {blocked['C5']}/9. Ngoài ra, ở C2/C3 phân quyền theo collection không bảo vệ được trường nhạy cảm nhúng "
        "trong document (A3); view chiếu ở C5 khắc phục điều này ngay ở tầng RBAC.",
        R["rq8_answer"],
        "Điều chỉnh RQ4: randomized CSFLE bảo vệ trước DBA, server bị chiếm và bản sao đĩa nhưng không cho truy vấn trên server. Deterministic và blind index khôi phục truy vấn bằng "
        "với chi phí nhỏ nhưng làm lộ quan hệ bằng nhau; mức nguy hiểm phụ thuộc cardinality của trường (mục 6.6). Queryable Encryption hỗ trợ cả truy vấn bằng và truy vấn khoảng mà "
        "không lộ phân phối tần suất trước kẻ có bản sao dữ liệu, đổi lại chi phí ghi và lưu trữ cao hơn nhiều và chỉ chạy trên replica set (mục 6.8).",
        "Bổ sung RQ3: TLS chặn nghe lén giữa client và server (A4); trên replica set, TLS còn phải bao phủ kết nối giữa các thành viên, nơi oplog chứa bản sao của mọi lần ghi. "
        "Ngay cả khi có TLS, oplog và backup vẫn mang dữ liệu dạng rõ của các trường không được mã hóa ở client (RS06).",
    ]
    R["validity"] = [
        "Tính hợp lệ nội tại (internal): thứ tự cố định C0→C4 của nghiên cứu gốc có thể lẫn trôi thời gian với hiệu ứng cấu hình. Đề tài xử lý bằng validation đảo thứ tự và thí nghiệm RCBD "
        "với thứ tự ngẫu nhiên trong từng khối; mỗi lần đo dựng container mới, seed cùng checksum và warm-up trước khi đo.",
        "Tính hợp lệ của kết luận thống kê (conclusion): latency từng operation không độc lập, nên đơn vị phân tích là lần lặp hoặc khối; 64 phép so sánh được hiệu chỉnh Holm; "
        "kiểm định phi tham số được dùng song song. Hạn chế còn lại: n = 10 không đủ công suất cho hiệu ứng dưới khoảng 10–15%; các tổ hợp workload trong cùng một lần chạy "
        "không hoàn toàn độc lập nên kiểm định dấu/Wilcoxon cấp lớp chỉ mang tính chỉ báo.",
        "Tính hợp lệ cấu trúc (construct): latency đo ở client bao gồm cả driver Node.js, mạng loopback của Docker Desktop và việc mã hóa ở client, phù hợp với câu hỏi “ứng dụng chịu "
        "chi phí bao nhiêu” nhưng không tách riêng chi phí trong mongod. Ma trận tấn công đo “tấn công có đạt mục tiêu hay không” cho 9 kịch bản cụ thể, không phải toàn bộ không gian tấn công.",
        "Tính hợp lệ bên ngoài (external): phần lớn thí nghiệm dùng một mongod standalone, dataset 10.000 document và hai máy Windows; replica set ở mục 6.8 có ba node nhưng cùng chạy "
        "trên một máy nên độ trễ giữa các node thấp hơn thực tế. Kết quả không suy rộng trực tiếp cho sharded cluster, mạng nhiều máy hoặc KMS trên cloud (độ trễ KMS không được đo vì dùng local KMS). Việc tái lập trên phần cứng khác cho cùng hướng kết luận làm tăng độ tin cậy nhưng không thay thế được thử nghiệm ở quy mô production.",
    ]
    R["chapter_summary"] = R["summary_text"]
    R["conclusion_paragraphs"] = R["conclusion_text"]
    return R


def rcbd_text(stats, rl, rt, rcbd):
    """Placeholders replaced after the RCBD results are inspected (see narrative_rcbd.py)."""
    from narrative_rcbd import build
    return build(stats, rl, rt, rcbd)
