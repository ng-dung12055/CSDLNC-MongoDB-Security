"""Interpretation of the RCBD replication, written after inspecting the results.
Numbers are still read from the JSON so a re-run updates them."""
from docx_helpers import p_value, pct, vn


def _ci(row):
    return row["bootstrapCi95"].replace(".", ",")


def build(stats, rl, rt, rcbd):
    orig = {row["comparison"]: row for row in stats["layerSummary"]}
    test = {(t["comparison"], t["workload"]): t for t in rt}
    sig_c4 = [t for t in rt if t["comparison"] == "C4/C3" and t["verdict"] == "Overhead có ý nghĩa"]
    desc = {(d["config"], d["workload"]): d for d in rcbd["descriptive"]}
    total = rl["C4/C0"]
    w2_rcbd = desc[("C0", "W2c1")]["medianP50LatencyMs"]
    w2_orig = next(r for r in stats["tests"] if r["comparison"] == "C1/C0" and r["workloadId"] == "W2")["baselineMeanMs"]
    inter = rcbd["integrity"]["interference"]

    out = {}
    out["rcbd_discussion"] = [
        "So với nghiên cứu gốc, bản tái lập cho ba kết luận. Thứ nhất, CSFLE là lớp duy nhất có overhead có ý nghĩa ở từng workload: C4/C3 làm p50 tăng có ý nghĩa sau Holm ở "
        + ", ".join(f"{t['workload'].split('c')[0]} ({pct(t['latencyChangePercent'], 1, sign=True)})" for t in sig_c4)
        + ". Kết quả tái lập đúng ba workload có ý nghĩa trong dữ liệu gốc (W1, W5, W10) trên một máy khác; lần này W7 cũng đạt ý nghĩa, phù hợp với giải thích về kích thước "
        "document ở mục 6.2 và 6.6.",
        f"Thứ hai, TLS cho trung vị {pct(rl['C3/C2']['medianLatencyChangePercent'], 2, sign=True)} (CI95 {_ci(rl['C3/C2'])}%), rất gần với {pct(orig['C3/C2']['medianLatencyChangePercent'], 2, sign=True)} "
        f"của nghiên cứu gốc, và tăng ở {rl['C3/C2']['workloadsWithIncrease']} workload. Tuy vậy không workload nào vượt ngưỡng sau hiệu chỉnh. Có thể kết luận TLS có chi phí nhỏ, "
        "nhất quán, cỡ vài phần trăm trên đường loopback; thí nghiệm chưa đủ công suất để khẳng định cho từng workload.",
        f"Thứ ba, và quan trọng nhất về phương pháp, overhead RBAC chỉ còn {pct(rl['C2/C1']['medianLatencyChangePercent'], 2, sign=True)} (CI95 {_ci(rl['C2/C1'])}%), so với "
        f"{pct(orig['C2/C1']['medianLatencyChangePercent'], 2, sign=True)} trong nghiên cứu gốc. Khi thứ tự chạy được ngẫu nhiên hóa, phần lớn “overhead RBAC” biến mất. "
        "Điều này hợp lý về cơ chế: sau khi xác thực, MongoDB giữ thông tin user và role trong cache, nên kiểm tra một custom role với vài privilege không đắt hơn đáng kể so với role "
        "built-in readWrite. Khoảng ba điểm phần trăm chênh lệch trong dữ liệu gốc vì vậy nhiều khả năng đến từ trôi theo thời gian của chuỗi chạy cố định C0→C4. Đây chính là "
        "mối đe dọa đến tính hợp lệ nội tại mà Chương 5 đã nêu nhưng chưa định lượng được.",
        f"Authentication ({pct(rl['C1/C0']['medianLatencyChangePercent'], 2, sign=True)}, CI95 {_ci(rl['C1/C0'])}%) và hardening C5 "
        f"({pct(rl['C5/C4']['medianLatencyChangePercent'], 2, sign=True)}, CI95 {_ci(rl['C5/C4'])}%) đều có khoảng tin cậy chứa 0. Phân tích độ nhạy theo trung bình cho các "
        f"giá trị dao động mạnh (RBAC {pct(rl['C2/C1']['sensitivityMedianMeanChangePercent'], 2, sign=True)}, TLS {pct(rl['C3/C2']['sensitivityMedianMeanChangePercent'], 2, sign=True)}) "
        f"chỉ vì {len(inter)} lần đo bị nhiễu host; điều này minh họa vì sao một benchmark trên máy dùng chung cần chỉ số vững và cần công bố cả dữ liệu bị nhiễu thay vì lặng lẽ loại bỏ.",
        f"Về mức tuyệt đối, máy thứ hai nhanh hơn đáng kể (p50 của W2 ở C0 là {vn(w2_rcbd, 3)} ms, so với latency trung bình {vn(w2_orig, 3)} ms ở máy gốc). Vì chi phí mã hóa ở client "
        f"gần như cố định cho mỗi thao tác, tỷ lệ overhead của CSFLE trên máy nhanh lớn hơn: tổng C4/C0 có trung vị {pct(total['medianLatencyChangePercent'], 1, sign=True)} "
        f"(CI95 {_ci(total)}%), với {total['significantOverhead']}/{total['workloads']} workload tăng có ý nghĩa. Điểm này nhắc rằng overhead tương đối phụ thuộc phần cứng, "
        "và nên báo cáo kèm latency tuyệt đối.",
    ]
    c5 = rl["C5/C4"]
    out["c5_cost_sentence"] = (
        f"Không workload nào thay đổi có ý nghĩa ({c5['workloadsWithIncrease']} workload tăng, phần còn lại giảm). $jsonSchema chỉ kiểm tra kiểu dữ liệu khi ghi, view và quyền key vault "
        "không nằm trên đường truy cập của tài khoản ứng dụng, còn việc tắt JavaScript không ảnh hưởng tới các truy vấn không dùng $where. Vì vậy C5 đóng thêm ba lớp tấn công "
        "mà gần như không tốn chi phí hiệu năng đo được."
    )
    out["rbac_rcbd"] = pct(rl["C2/C1"]["medianLatencyChangePercent"], 2, sign=True)
    out["rq8_answer"] = (
        "RQ8 – Độ vững của overhead: kết quả chia thành ba mức. (1) Overhead của CSFLE là vững: có ý nghĩa sau Holm ở các workload mã hóa trong cả dữ liệu gốc (W1, W5, W10) và bản "
        f"tái lập RCBD trên phần cứng khác ({', '.join(t['workload'].split('c')[0] for t in sig_c4)}), cỡ 11–18% p50 trên máy thứ hai. (2) Overhead của TLS nhỏ "
        f"({pct(orig['C3/C2']['medianLatencyChangePercent'], 1)} và {pct(rl['C3/C2']['medianLatencyChangePercent'], 1)}) và nhất quán về hướng trong cả hai thí nghiệm, nhưng chưa "
        "đạt ý nghĩa ở từng workload. (3) Overhead của Authentication và của hardening C5 không phân biệt được với 0; overhead RBAC "
        f"{pct(orig['C2/C1']['medianLatencyChangePercent'], 1)} của nghiên cứu gốc không tái lập được khi ngẫu nhiên hóa thứ tự ({pct(rl['C2/C1']['medianLatencyChangePercent'], 2)}), "
        "nên được xem chủ yếu là ảnh hưởng của thứ tự chạy. Giả thuyết H6 vì vậy chỉ được ủng hộ cho TLS và CSFLE."
    )
    out["summary_text"] = (
        "Chương 6 bổ sung các bằng chứng mà phân tích mô tả ở Chương 5 chưa cung cấp. Về bảo mật, ma trận tấn công cho thấy mỗi lớp control đóng đúng một nhóm mối đe dọa, "
        "phát hiện lỗ hổng phân quyền cấp trường của thiết kế RBAC ban đầu, và chỉ ra ba lớp tấn công còn mở ở C4. Cấu hình C5 đóng cả ba, đạt 22/22 security test và 9/9 tấn công "
        "bị chặn mà không có overhead đo được. Về hiệu năng, kiểm định thống kê và bản tái lập RCBD thống nhất rằng chi phí đáng kể duy nhất nằm ở các thao tác mã hóa/giải mã của "
        "CSFLE; TLS có chi phí nhỏ và nhất quán; còn overhead RBAC của nghiên cứu gốc chủ yếu là ảnh hưởng của thứ tự chạy. Về mã hóa cấp trường, deterministic và blind index "
        "khôi phục truy vấn bằng với chi phí khoảng 16–33% nhưng làm lộ phân phối tần suất, nên chỉ phù hợp với trường định danh duy nhất; envelope encryption cho phép xoay vòng "
        "CMK mà không chạm vào dữ liệu và hỗ trợ crypto-shredding, với lưu ý về cache DEK. Trên replica set ba node có xác thực keyFile và TLS nội bộ, Queryable Encryption hỗ trợ "
        "truy vấn bằng (×2) và truy vấn khoảng (×5) mà không lộ phân phối tần suất, đổi lại tốc độ nạp dữ liệu thấp hơn khoảng 200 lần và dung lượng tăng khoảng 18 lần; "
        "oplog và secondary chỉ chứa ciphertext."
    )
    out["conclusion_text"] = [
        "Phần đánh giá mở rộng làm rõ và điều chỉnh các kết luận trên. Kiểm định thống kê với hiệu chỉnh Holm cho thấy, trong dữ liệu gốc, chỉ overhead của CSFLE ở các workload "
        "thực sự mã hóa (W1, W5, W10) là có ý nghĩa ở từng workload. Thí nghiệm tái lập theo thiết kế khối ngẫu nhiên trên phần cứng khác (20 khối × 6 cấu hình, 120 lần dựng, "
        f"không lỗi) xác nhận overhead CSFLE và TLS ({pct(rl['C3/C2']['medianLatencyChangePercent'], 2, sign=True)}), nhưng overhead RBAC giảm từ "
        f"{pct(orig['C2/C1']['medianLatencyChangePercent'], 2, sign=True)} xuống {pct(rl['C2/C1']['medianLatencyChangePercent'], 2, sign=True)}, "
        "cho thấy phần lớn chênh lệch ban đầu đến từ thứ tự chạy cố định.",
        "Ma trận 9 tấn công trên sáu cấu hình cho thấy số tấn công bị chặn tăng 0 → 1 → 2 → 3 → 6 → 9 từ C0 đến C5. Hai phát hiện quan trọng là: (1) ở C2/C3, phân quyền theo "
        "collection không bảo vệ được trường lương nhúng trong document dù SEC05 báo PASS; (2) authentication không bảo vệ bản sao đĩa — mongod --noauth trên bản sao volume C3 "
        "đọc được toàn bộ dữ liệu, chỉ CSFLE giữ được bí mật của ba trường nhạy cảm. Cấu hình đề xuất C5 bổ sung view chiếu, $jsonSchema, tắt server-side JavaScript và input "
        "guard, đạt 22/22 security test, chặn 9/9 tấn công và không có overhead đo được so với C4.",
        "Thí nghiệm về mã hóa cấp trường cho thấy randomized CSFLE buộc tra cứu theo citizenId phải quét và giải mã ở client (chậm hơn khoảng 150 lần), trong khi deterministic và "
        "blind index giữ được truy vấn dùng index với chi phí 16–33%. Đổi lại, deterministic trên trường lương để lộ đúng 20 lớp ciphertext và bị khôi phục 100% khi kẻ tấn công có "
        "dữ liệu phụ trợ chính xác. Dung lượng dữ liệu tăng 83% khi mã hóa ba trường. Thí nghiệm quản lý khóa xác nhận xoay vòng CMK không làm thay đổi ciphertext và crypto-shredding "
        "làm dữ liệu của một chủ thể không thể giải mã, với lưu ý rằng DEK còn nằm trong cache của tiến trình đang chạy.",
        "Trên replica set ba node có xác thực nội bộ bằng keyFile và TLS giữa các thành viên (7/7 kiểm thử đạt), Queryable Encryption là phương án duy nhất vừa hỗ trợ truy vấn bằng "
        "và truy vấn khoảng trên server vừa không để lộ phân phối tần suất (0% khôi phục so với 100% của deterministic). Chi phí là truy vấn bằng chậm ×2, truy vấn khoảng chậm ×5, "
        "nạp dữ liệu chậm khoảng 200 lần và dung lượng tăng khoảng 18 lần do metadata. Oplog và secondary chỉ chứa ciphertext, khẳng định rằng mã hóa ở client là cách duy nhất để "
        "dữ liệu nhạy cảm không bị nhân bản dạng rõ theo cơ chế sao chép.",
    ]
    return out
