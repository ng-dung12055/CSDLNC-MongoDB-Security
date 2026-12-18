"""Edits to the front matter and chapters 1-5 of the original report."""
from docx_helpers import (Writer, append_rows, find_para, find_table, insert_toc, replace_in_para, set_cell, set_text)


def edit_front_matter(doc, w, R):
    p = find_para(doc, "Báo cáo sử dụng số liệu thực nghiệm thật")
    set_text(p, (
        "Báo cáo sử dụng số liệu thực nghiệm thật, không sử dụng số liệu benchmark giả. Nghiên cứu gốc đã chạy đủ các cấu hình "
        "C0–C4, hoàn thành 15/15 security test và 800 raw benchmark run. Phiên bản nâng cấp bổ sung năm hướng đánh giá chuyên sâu: "
        "(i) phân tích thống kê suy luận trên toàn bộ 800 raw run (Welch t-test, Mann–Whitney U, Hedges' g, hiệu chỉnh Holm–Bonferroni); "
        "(ii) tái lập benchmark bằng thiết kế khối ngẫu nhiên đầy đủ (RCBD) trên phần cứng khác để loại bỏ ảnh hưởng của thứ tự chạy; "
        "(iii) ma trận 9 tấn công thực nghiệm trên sáu cấu hình C0–C5; (iv) đánh giá truy vấn trên trường mã hóa, chi phí lưu trữ "
        "và rò rỉ tần suất; (v) quản lý khóa gồm xoay vòng CMK và crypto-shredding; (vi) replica set ba node có xác thực nội bộ và Queryable Encryption. Từ các phát hiện đó, báo cáo đề xuất cấu hình "
        f"tăng cường C5 và kiểm chứng bằng {R['sec5_pass']}/{R['sec5_total']} security test."
    ))

    abbreviations = find_table(doc, "Từ viết tắt")
    append_rows(abbreviations, [
        ["CI", "Confidence Interval (khoảng tin cậy)"],
        ["CMK", "Customer Master Key"],
        ["DEK", "Data Encryption Key"],
        ["HMAC", "Hash-based Message Authentication Code"],
        ["KMS", "Key Management Service"],
        ["MDE", "Minimum Detectable Effect (hiệu ứng nhỏ nhất phát hiện được)"],
        ["OWASP", "Open Worldwide Application Security Project"],
        ["QE", "Queryable Encryption"],
        ["RCBD", "Randomized Complete Block Design (thiết kế khối ngẫu nhiên đầy đủ)"],
    ])
    # keep alphabetical order, drop the duplicated KMS row we may have added
    rows = abbreviations.rows[1:]
    seen = {}
    for row in rows:
        key = row.cells[0].text.strip()
        if key in seen:
            abbreviations._tbl.remove(row._tr)
        else:
            seen[key] = row
    for key in sorted(seen, key=str.upper):
        abbreviations._tbl.append(seen[key]._tr)

    insert_toc(find_para(doc, "Mục lục sẽ được cập nhật tự động"))


def edit_chapter1(doc, w, R):
    rq = find_table(doc, "Mã", contains="RQ1")
    append_rows(rq, [
        ["RQ7", "Sau khi triển khai đủ C4, những lớp tấn công nào vẫn thành công và cần bổ sung control nào?"],
        ["RQ8", "Overhead đo được của từng lớp có vững về mặt thống kê khi đã tính đến nhiễu, đa so sánh và thứ tự chạy hay không?"],
    ])
    hyp = find_para(doc, "Các giả thuyết được đặt ra gồm")
    replace_in_para(hyp, "Các giả thuyết chỉ được kết luận sau khi có dữ liệu thực nghiệm.",
                    "Phiên bản nâng cấp bổ sung (H5) cấu hình C4 vẫn để ngỏ một số lớp tấn công ở tầng ứng dụng và tầng toàn vẹn dữ liệu, "
                    "chỉ đóng được bằng control bổ sung; và (H6) overhead của từng lớp vẫn tồn tại khi đã kiểm soát thứ tự chạy. "
                    "Các giả thuyết chỉ được kết luận sau khi có dữ liệu thực nghiệm.")

    scope = find_table(doc, "Nội dung", contains="Môi trường")
    for row in scope.rows:
        if row.cells[0].text.strip() == "Dữ liệu":
            set_text(row.cells[1].paragraphs[0], "Explicit CSFLE (randomized; deterministic và blind index trong thí nghiệm mở rộng) cho ba trường nhạy cảm; Queryable Encryption ở mức lý thuyết")
    append_rows(scope, [
        ["Đánh giá mở rộng", "Cấu hình C5 hardened; ma trận 9 tấn công × 6 cấu hình; thống kê suy luận; tái lập RCBD; truy vấn trên trường mã hóa; quản lý khóa"],
    ])

    # renumber 1.6-1.8 -> 1.7-1.9 and insert the related-work section as 1.6
    for old, new in (("1.8. Cấu trúc báo cáo", "1.9. Cấu trúc báo cáo"), ("1.7. Đóng góp dự kiến", "1.8. Đóng góp của đề tài"), ("1.6. Phương pháp nghiên cứu", "1.7. Phương pháp nghiên cứu")):
        set_text(find_para(doc, old, "Heading 2"), new)
    method = find_para(doc, "1.7. Phương pháp nghiên cứu", "Heading 2")
    w.before(method)
    w.h2("1.6. Tổng quan tình hình nghiên cứu")
    w.para("Các công trình liên quan được tổng hợp theo bốn hướng tương ứng với bốn câu hỏi của đề tài: mức độ phơi nhiễm thực tế của NoSQL, "
           "injection, mã hóa có thể truy vấn và phương pháp đo chi phí bảo mật.")
    w.h3("1.6.1. Cấu hình sai và phơi nhiễm của hệ NoSQL")
    w.para("Okman và cộng sự [19] là một trong những phân tích sớm về bảo mật Cassandra và MongoDB, chỉ ra việc thiếu xác thực, mã hóa và ghi log mặc định. "
           "Một thập kỷ sau, vấn đề vẫn chủ yếu nằm ở cấu hình triển khai: Ferrari và cộng sự [38] quét khoảng 67,7 triệu địa chỉ IP trên cloud (10/2019–03/2020) "
           "và tìm thấy 12.276 dịch vụ NoSQL bị cấu hình sai, phần lớn do cấu hình mặc định cho phép truy cập không xác thực. Song và cộng sự [39] vận hành "
           "278 honeypot cơ sở dữ liệu năm 2024, trong đó các honeypot MongoDB tương tác cao ghi nhận kiểu tấn công đánh cắp dữ liệu, xóa rồi để lại thư "
           "đòi tiền chuộc. Sicari và cộng sự [40] khảo sát cơ chế xác thực, phân quyền và quyền riêng tư của Redis, Cassandra, MongoDB và Neo4j; Colombo "
           "và Ferrari [41] tổng quan các mô hình và cơ chế kiểm soát truy cập cho hệ Big Data/NoSQL, nhấn mạnh nhu cầu kiểm soát chi tiết "
           "(fine-grained) và theo mục đích sử dụng.")
    w.h3("1.6.2. NoSQL injection")
    w.para("Ron, Shulman-Peleg và Puzanov [20] cho thấy hệ NoSQL không dùng SQL nhưng vẫn bị operator injection và JavaScript injection khi ứng dụng đưa "
           "trực tiếp dữ liệu người dùng vào truy vấn; OWASP [30] hệ thống hóa kỹ thuật kiểm thử cho lớp lỗi này. Các nghiên cứu gần đây chuyển sang phát "
           "hiện tự động: Islam và cộng sự [42] xây dựng tập dữ liệu có gán nhãn và bộ phân loại học máy cho injection trên MongoDB; Rameshwar và cộng sự [43] "
           "công bố tập 400 lệnh MongoDB đã gán nhãn độc hại/hợp lệ. Van Landuyt và cộng sự [44] kiểm thử injection trên Neo4j và cho thấy nguyên tắc "
           "“tham số hóa thay vì ghép chuỗi” vẫn là biện pháp gốc rễ ở hệ NoSQL. Các công trình này tập trung vào phát hiện ở tầng ứng dụng, chưa đặt "
           "injection cạnh các control tầng CSDL như tắt server-side JavaScript hay schema validation.")
    w.h3("1.6.3. Mã hóa có thể truy vấn và tấn công rò rỉ")
    w.para("CryptDB [21] xử lý truy vấn trên dữ liệu mã hóa nhờ các lớp mã hóa bảo toàn tính chất (deterministic, order-preserving); Naveed, Kamara và "
           "Wright [22] chứng minh các lớp này bị khôi phục phần lớn bằng phân tích tần suất khi kẻ tấn công có dữ liệu phụ trợ. Hướng tiếp theo là "
           "structured encryption với rò rỉ được định nghĩa hình thức và được chặn bớt (leakage suppression) [45]. Queryable Encryption của MongoDB dựa "
           "trên lược đồ OST của Kamara và Moataz [46], được chứng minh an toàn trước kẻ tấn công chỉ có một bản sao dữ liệu (snapshot adversary). Ở chiều "
           "ngược lại, Grubbs và cộng sự [47] dùng lý thuyết học thống kê để tái dựng giá trị từ rò rỉ của truy vấn khoảng, còn Kamara và cộng sự [48] "
           "đánh giá lại các tấn công rò rỉ trên dữ liệu thực và cho thấy nhiều tấn công kém hiệu quả hơn công bố nhưng một số vẫn thực tế. Các công trình "
           "này chủ yếu là phân tích mật mã; đề tài bổ sung góc nhìn thực nghiệm về chi phí và rò rỉ trên chính bản triển khai MongoDB 8.0.")
    w.h3("1.6.4. Phương pháp đo chi phí bảo mật")
    w.para("YCSB [23] chuẩn hóa workload cho các hệ cloud serving nhưng không xét cấu hình bảo mật. Georges và cộng sự [24] chỉ ra kết luận hiệu năng "
           "thiếu kiểm định thống kê dễ sai lệch; Papadopoulos và cộng sự [49] đề xuất tám nguyên tắc cho đánh giá hiệu năng tái lập được (lặp nhiều lần, "
           "báo cáo thống kê, mô tả đầy đủ môi trường); van der Kouwe và cộng sự [50] tìm thấy trung bình khoảng năm lỗi benchmark trong mỗi bài báo "
           "bảo mật hệ thống hàng đầu được khảo sát, khi đo chi phí hiệu năng của các cơ chế phòng thủ.")
    w.para("Khoảng trống nghiên cứu: trong phạm vi tìm kiếm của đề tài, chưa tìm thấy công trình bình duyệt giai đoạn 2018–2025 nào đo overhead của TLS, "
           "CSFLE hoặc Queryable Encryption trên MongoDB phiên bản hiện hành với kiểm định thống kê. Các nghiên cứu về phơi nhiễm và injection cho biết "
           "điều gì xảy ra ngoài thực tế, các nghiên cứu mật mã cho biết lược đồ an toàn đến đâu trên lý thuyết, nhưng ít công trình kết hợp đồng thời "
           "(a) bằng chứng tấn công thực nghiệm cho từng lớp control, (b) đo overhead có kiểm định và kiểm soát thứ tự chạy, và (c) phân tích chi phí "
           "và rò rỉ khi chọn chế độ mã hóa cấp trường. Đề tài hướng tới khoảng trống này trong phạm vi một lab tái lập được.")
    w.caption("Bảng 1.3. Định vị đề tài so với các nghiên cứu liên quan")
    w.table(["Công trình", "Trọng tâm", "Bằng chứng thực nghiệm", "Đo chi phí", "MongoDB hiện hành"], [
        ["Okman et al. 2011 [19]", "Khảo sát bảo mật NoSQL", "Không", "Không", "Không"],
        ["Ferrari et al. 2020 [38]", "Cấu hình sai NoSQL trên Internet", "Có (quét diện rộng)", "Không", "Một phần"],
        ["Song et al. 2025 [39]", "Honeypot cơ sở dữ liệu", "Có (tấn công thật)", "Không", "Có"],
        ["Islam et al. 2019 [42]", "Phát hiện NoSQL injection", "Có (tập dữ liệu)", "Không", "Một phần"],
        ["Naveed et al. 2015 [22]", "Tấn công suy luận", "Có (dữ liệu y tế)", "Không", "Không"],
        ["Kamara & Moataz 2023 [46]", "Lược đồ OST (nền tảng QE)", "Không (chứng minh)", "Không", "Có (thiết kế)"],
        ["Papadopoulos et al. 2021 [49]", "Phương pháp đo tái lập", "Không", "Phương pháp", "Không"],
        ["Đề tài này", "Defense in depth MongoDB 8.0", "Có: 9 tấn công × 6 cấu hình; replica set", "Có: Welch/Holm, RCBD, QE", "Có: 8.0.13, driver 7.5"],
    ], widths=[2000, 2071, 1900, 1500, 1600])

    contrib = find_para(doc, "Đóng góp của đề tài không nằm ở việc")
    set_text(contrib, "Đóng góp của đề tài không nằm ở việc đề xuất thuật toán mật mã mới mà ở bốn điểm sau:")
    w.after(contrib)
    w.bullets([
        "Hệ thống hóa cơ chế bảo mật của MongoDB Community 8.0 và ranh giới theo edition; xây dựng mô hình defense in depth C0–C5 tái lập được bằng mã nguồn.",
        "Bằng chứng thực nghiệm dạng ma trận tấn công 9 × 6 cho biết lớp nào đóng mối đe dọa nào, trong đó phát hiện lỗ hổng phân quyền cấp trường của thiết kế RBAC ban đầu.",
        "Phương pháp đo overhead có kiểm định thống kê (Welch, Mann–Whitney, Holm, bootstrap) và thiết kế khối ngẫu nhiên để loại bỏ ảnh hưởng của thứ tự chạy.",
        "Định lượng sự đánh đổi giữa khả năng truy vấn, chi phí lưu trữ và rò rỉ thông tin của bốn chế độ bảo vệ trường (randomized, deterministic, blind index, Queryable Encryption), kèm quy trình xoay vòng CMK và crypto-shredding.",
    ])

    structure = find_para(doc, "Báo cáo gồm năm chương.")
    set_text(structure, "Báo cáo gồm sáu chương. Chương 1 trình bày bài toán, mục tiêu, tổng quan nghiên cứu và phương pháp. Chương 2 trình bày các đặc điểm kiến trúc của MongoDB có hệ quả trực tiếp đến bảo mật. "
                        "Chương 3 nghiên cứu các cơ chế bảo mật, gồm injection, schema validation và quản lý khóa, rồi đề xuất mô hình nhiều lớp. Chương 4 thiết kế, triển khai môi trường "
                        "SecureHR với các cấu hình C0–C5. Chương 5 trình bày thực nghiệm benchmark gốc C0–C4. Chương 6 đánh giá chuyên sâu: thống kê suy luận, tái lập RCBD, ma trận tấn công, "
                        "cấu hình C5, truy vấn trên trường mã hóa, quản lý khóa và các mối đe dọa đến tính hợp lệ. Cuối báo cáo là kết luận, tài liệu tham khảo và phụ lục.")


def edit_chapter3(doc, w, R):
    threats = find_table(doc, "Mã", contains="T1")
    append_rows(threats, [
        ["T7", "Input chứa toán tử hoặc JavaScript (NoSQL injection)", "Vượt kiểm tra, đọc/sửa dữ liệu ngoài ý muốn", "Input validation; tắt server-side JavaScript"],
        ["T8", "Client ghi trường nhạy cảm dạng rõ (bỏ qua mã hóa)", "Phá vỡ giả định mã hóa; lộ dữ liệu at rest", "Schema validation ($jsonSchema)"],
        ["T9", "Lộ hoặc mất khóa mã hóa", "Mã hóa mất tác dụng hoặc mất dữ liệu vĩnh viễn", "KMS, xoay vòng CMK, phân quyền key vault"],
    ])
    model = find_para(doc, "3.9. Mô hình phòng vệ nhiều lớp đề xuất", "Heading 2")
    set_text(model, "3.12. Mô hình phòng vệ nhiều lớp đề xuất")
    w.before(model)
    w.h2("3.9. NoSQL Injection và server-side JavaScript")
    w.para("Dù không dùng SQL, MongoDB vẫn có bề mặt injection [20], [30]. Dạng thứ nhất là operator injection: khi ứng dụng chép trực tiếp JSON từ request vào filter, "
           "payload {\"$ne\": null} biến điều kiện so sánh bằng thành một vị từ luôn đúng. Dạng thứ hai là JavaScript injection: các toán tử $where, $function, $accumulator "
           "và mapReduce thực thi JavaScript trên server, nên chuỗi do người dùng kiểm soát có thể trở thành mã chạy trong mongod.")
    w.para("Access control không chặn được hai dạng này vì truy vấn độc hại được gửi bằng chính tài khoản ứng dụng hợp lệ. Biện pháp tương ứng gồm: ở tầng ứng dụng, "
           "chỉ chấp nhận giá trị scalar đúng kiểu và từ chối mọi key bắt đầu bằng \"$\" hoặc chứa \".\"; ở tầng server, đặt security.javascriptEnabled: false để vô hiệu hóa "
           "toàn bộ server-side JavaScript khi ứng dụng không cần [35]. Các bộ phát hiện dựa trên học máy [42], [43] là lớp bổ sung hữu ích, "
           "nhưng không thay thế được việc kiểm tra kiểu dữ liệu và tham số hóa truy vấn [44].")
    w.h2("3.10. Schema Validation như rào chắn cho mã hóa cấp trường")
    w.para("Explicit CSFLE đặt trách nhiệm mã hóa vào code ứng dụng. Nếu một client, do lỗi lập trình hoặc cố ý, ghi salary ở dạng số, server vẫn chấp nhận và dữ liệu nhạy cảm "
           "nằm ở dạng rõ trên đĩa và trong backup. MongoDB hỗ trợ $jsonSchema với validationLevel và validationAction [34]; khai báo bsonType: \"binData\" cho các trường nhạy cảm "
           "biến yêu cầu “phải mã hóa” thành ràng buộc do chính server thực thi. Đây là ứng dụng trực tiếp của Schema Validation cho mục tiêu Integrity đã nêu ở mục 2.4.")
    w.h2("3.11. Quản lý khóa và rò rỉ của các chế độ mã hóa")
    w.para("CSFLE sử dụng envelope encryption: mỗi Data Encryption Key (DEK) được lưu trong key vault ở dạng đã được bọc bởi Customer Master Key (CMK) nằm tại KMS. "
           "Có hai hệ quả quan trọng. Thứ nhất, xoay vòng CMK chỉ cần bọc lại DEK bằng rewrapManyDataKey mà không phải mã hóa lại dữ liệu [36]. Thứ hai, xóa DEK làm mọi "
           "ciphertext tương ứng không thể giải mã; kỹ thuật crypto-shredding này hỗ trợ quyền xóa dữ liệu cá nhân theo Nghị định 13/2023/NĐ-CP [31] và Luật Bảo vệ dữ liệu "
           "cá nhân năm 2025 [32]. NIST SP 800-57 [29] khuyến nghị giới hạn thời gian sử dụng của khóa (cryptoperiod) và tách biệt vai trò quản lý khóa.")
    w.para("Về chế độ mã hóa, deterministic encryption cho cùng plaintext ra cùng ciphertext nên hỗ trợ truy vấn bằng và index, nhưng làm rò rỉ quan hệ bằng nhau và phân phối "
           "tần suất. Randomized encryption an toàn ngữ nghĩa nhưng server không thể so sánh giá trị [37]. Naveed và cộng sự [22] cho thấy lược đồ bảo toàn tính chất có thể "
           "bị khôi phục phần lớn bằng phân tích tần suất khi miền giá trị nhỏ. Vì vậy deterministic chỉ nên dùng cho trường có cardinality cao; Queryable Encryption hỗ trợ "
           "equality/range với mức rò rỉ được kiểm soát [10]. Một phương án thực dụng khác là blind index: lưu HMAC của giá trị bằng một khóa bí mật riêng để tra cứu, "
           "còn bản thân trường vẫn được mã hóa randomized.")
    w.para("Queryable Encryption dựa trên lược đồ OST [46], xây dựng từ structured encryption [45]. Mỗi giá trị được mã hóa ngẫu nhiên, còn khả năng truy vấn "
           "đến từ các tag trong trường __safeContent__ và hai collection metadata ESC/ECOC; vì vậy kẻ tấn công chỉ có bản sao dữ liệu không thấy được phân phối "
           "tần suất như với deterministic. Đổi lại, kẻ quan sát liên tục các truy vấn vẫn thu được mẫu truy cập và số lượng kết quả; với truy vấn khoảng, "
           "loại rò rỉ này có thể bị khai thác để tái dựng gần đúng giá trị [47], dù mức độ khả thi trên dữ liệu thực còn tùy trường hợp [48]. QE yêu cầu "
           "replica set hoặc sharded cluster vì dùng transaction để ghi đồng thời document và metadata.")
    network = find_para(doc, "Network hardening giảm attack surface")
    set_text(network, network.text + " Mức độ cấp thiết của lớp này được xác nhận bởi các đo đạc thực tế: hơn mười hai nghìn dịch vụ NoSQL cấu hình sai được tìm thấy "
                                     "trên Internet [38], và honeypot MongoDB năm 2024 vẫn bị tấn công đánh cắp, xóa dữ liệu rồi đòi tiền chuộc [39].")
    model_text = find_para(doc, "Mô hình đề xuất không coi cơ chế nào")
    set_text(model_text, model_text.text + " Phiên bản nâng cấp bổ sung ba lớp ở rìa mô hình: kiểm soát đầu vào ở ứng dụng, schema validation tại server và quản lý vòng đời khóa.")


def edit_chapter4(doc, w, R):
    collections = find_table(doc, "Collection", contains="employees")
    for row in collections.rows:
        if row.cells[0].text.strip() == "salaries":
            set_text(row.cells[1].paragraphs[0], "Collection hạn chế (sentinel) để kiểm thử phân quyền")
            set_text(row.cells[2].paragraphs[0], "Trong lab, salary và bankAccount nằm trực tiếp trong employees")
    append_rows(collections, [["employees_directory (C5)", "View chiếu (projection) cho vai trò nhân sự", "employeeCode, fullName, departmentId, email, phone, active"]])
    note = find_para(doc, "Các field citizenId, salary và bankAccount được lựa chọn")
    set_text(note, note.text + " Lưu ý thiết kế: vì ba trường nhạy cảm được nhúng trực tiếp trong employees, quyền find trên employees đồng nghĩa với quyền đọc lương. "
                               "Ma trận tấn công ở Chương 6 xác nhận hệ quả này: ở C2 và C3, hr_staff đọc được salary dạng rõ dù SEC05 (đọc collection salaries) bị từ chối. "
                               "C5 khắc phục bằng view employees_directory.")

    sec = find_table(doc, "ID", contains="SEC15")
    append_rows(sec, [
        ["SEC16", "hr_staff find trực tiếp collection employees (C5)", "Bị từ chối"],
        ["SEC17", "hr_staff đọc view employees_directory (C5)", "Không có citizenId/salary/bankAccount"],
        ["SEC18", "auditor đọc employees và view (C5)", "Base bị từ chối; view thành công"],
        ["SEC19", "Truy vấn $where (server-side JavaScript) (C5)", "Bị từ chối"],
        ["SEC20", "Insert salary/citizenId dạng rõ (C5)", "Bị $jsonSchema từ chối"],
        ["SEC21", "hr_manager có key giải mã salary (C5)", "Thành công"],
        ["SEC22", "Payload {\"$ne\": null} qua input guard (C5)", "Bị từ chối; tra cứu hợp lệ thành công"],
    ])
    set_text(find_para(doc, "Bảng 4.3. Bộ security test case đề xuất"), "Bảng 4.3. Bộ security test case (SEC01–SEC15 cho C4; SEC16–SEC22 bổ sung cho C5)")

    last = find_para(doc, "C0 chỉ tồn tại trong mạng lab cô lập")
    w.after(last)
    w.h2("4.10. Cấu hình C5 – hardened (đề xuất sau đánh giá)")
    w.para("C5 không thuộc chuỗi benchmark gốc C0–C4. Đây là cấu hình được đề xuất sau khi ma trận tấn công (mục 6.4) chỉ ra ba lớp tấn công vẫn thành công ở C4 cùng "
           "lỗ hổng phân quyền cấp trường. C5 = C4 cộng các thay đổi trong Bảng 4.5. Mã nguồn C0–C4 được giữ nguyên để dữ liệu benchmark gốc vẫn tái lập được; "
           "các thay đổi RBAC chỉ kích hoạt khi LAB_CONFIG=C5.")
    w.caption("Bảng 4.5. Các thay đổi của C5 so với C4")
    w.table(["Thành phần", "C4", "C5", "Mối đe dọa"], [
        ["Server-side JavaScript", "Bật (mặc định)", "security.javascriptEnabled: false", "T7 (A7)"],
        ["Quyền hr_staff, auditor", "find trên employees", "find trên view employees_directory", "T2/T5 (A3)"],
        ["hr_manager", "CRUD employees; không đọc key vault", "Thêm find encryption.__keyVault để giải mã", "Khả dụng nghiệp vụ"],
        ["Schema validation", "Không", "$jsonSchema: 3 trường nhạy cảm phải là binData", "T8 (A9)"],
        ["Xử lý input ở ứng dụng", "Chép JSON vào filter", "Input guard: chỉ scalar, cấm key \"$\" và \".\"", "T7 (A8)"],
        ["TLS", "requireTLS", "requireTLS + disabledProtocols TLS1_0, TLS1_1", "T4"],
    ], widths=[2000, 2200, 3200, 1671])
    w.example("Ví dụ 4.4. Phần bổ sung trong mongod.conf của C5")
    w.code([
        "net:",
        "  tls:",
        "    mode: requireTLS",
        "    disabledProtocols: TLS1_0,TLS1_1",
        "security:",
        "  authorization: enabled",
        "  javascriptEnabled: false   # chặn $where, $function, $accumulator, mapReduce JS",
    ])
    w.example("Ví dụ 4.5. View chiếu và $jsonSchema của C5 (rút gọn)")
    w.code([
        "db.createCollection(\"employees\", {",
        "  validator: { $jsonSchema: { bsonType: \"object\",",
        "    required: [\"employeeCode\", \"citizenId\", \"salary\", \"bankAccount\", ...],",
        "    properties: { citizenId: { bsonType: \"binData\" },",
        "                  salary: { bsonType: \"binData\" },",
        "                  bankAccount: { bsonType: \"binData\" }, ... } } },",
        "  validationLevel: \"strict\", validationAction: \"error\" })",
        "",
        "db.createCollection(\"employees_directory\", { viewOn: \"employees\",",
        "  pipeline: [ { $project: { employeeCode: 1, fullName: 1, departmentId: 1,",
        "                            email: 1, phone: 1, active: 1, createdAt: 1 } } ] })",
        "",
        "// hr_staff (C5): find chỉ trên view; insert/update trên employees",
        "{ resource: { db: \"secure_hr_db\", collection: \"employees_directory\" }, actions: [\"find\"] }",
    ])
    w.h2("4.11. Bộ công cụ đánh giá mở rộng")
    w.para("Ngoài runner benchmark và bộ SEC01–SEC15, phiên bản nâng cấp bổ sung các công cụ sau (mã nguồn trong thư mục scripts/ và benchmark/scripts/):")
    w.bullets([
        "run-attack-matrix.mjs: dựng mới từng cấu hình C0–C5, seed cùng dataset (checksum 78dec25c…), chạy 9 tấn công và ghi kết quả SUCCEEDED/BLOCKED kèm control đã chặn.",
        "sniffing-proxy.mjs: proxy TCP thụ động đặt giữa client và MongoDB, sao chép mọi byte hai chiều mà không giải mã TLS, mô phỏng thiết bị nghe lén trên đường truyền.",
        "Kịch bản đánh cắp đĩa: fsyncLock, gắn volume dữ liệu chỉ đọc vào một container khác, sao chép rồi khởi động mongod --noauth trên bản sao, mô phỏng kẻ có bản sao đĩa hoặc backup.",
        "input-guard.mjs: hàm tra cứu an toàn (chỉ nhận scalar, cấm key toán tử) và phiên bản dễ tổn thương dùng để minh họa tấn công.",
        "statistical-analysis.mjs, run-randomized-blocks.mjs, analyze-randomized-blocks.mjs: phân tích suy luận trên dữ liệu gốc và thí nghiệm tái lập RCBD.",
        "run-encrypted-query.mjs, run-key-management.mjs: thí nghiệm về chế độ mã hóa, rò rỉ tần suất và vòng đời khóa.",
        "rs-lab.mjs, run-replica-qe.mjs: dựng replica set 3 node (keyFile, requireTLS) và đo Queryable Encryption, write concern, an ninh nội bộ cụm.",
    ])


def edit_chapter5(doc, w, R):
    method = find_para(doc, "Throughput được tính bằng tổng operation")
    replace_in_para(method, "95% confidence interval được tính trên mean latency của các repetition.",
                    "95% confidence interval được tính trên mean latency của các repetition theo phân phối Student t với n − 1 bậc tự do. "
                    "Bản gốc dùng hệ số 1,96 của phân phối chuẩn, làm CI hẹp hơn khoảng 13% khi n = 10; phiên bản này đã hiệu chỉnh (t0,975;9 = 2,262).")

    overhead_table = find_table(doc, "So sánh", contains="C4/C3 – W10")
    w.after(overhead_table)
    s = R["stats_layers"]
    w.para(f"Lưu ý về ý nghĩa thống kê: các giá trị trong Bảng 5.9 là trung vị mô tả. Mục 6.2 kiểm định lại từng phép so sánh với lần lặp làm đơn vị phân tích. "
           f"Sau hiệu chỉnh Holm cho 64 phép kiểm định, chỉ {R['stats_sig_total']}/64 khác biệt có ý nghĩa, và tất cả đều thuộc C4/C3 ở các workload thực sự mã hóa trong "
           f"cửa sổ đo ({R['stats_sig_list']}). Ở cấp độ lớp, thay đổi của RBAC, TLS và CSFLE có hướng dương nhất quán "
           f"(Wilcoxon p = {R['p_rbac']}, {R['p_tls']}, {R['p_csfle']}), còn Authentication thì không (p = {R['p_auth']}). "
           f"Tuy nhiên, bản tái lập với thứ tự chạy ngẫu nhiên (mục 6.3) cho overhead RBAC chỉ {R['rbac_rcbd']}, nên con số 4,03% chủ yếu phản ánh ảnh hưởng của thứ tự chạy.")

    validation = find_table(doc, "Workload", contains="CI chồng lấn")
    for row_index, values in enumerate(R["validation_ci"], start=1):
        set_cell(validation, row_index, 4, values[0])
        set_cell(validation, row_index, 5, values[1])
    set_text(find_para(doc, "Bảng 5.10."), "Bảng 5.10. Validation các trường hợp C4 nhanh hơn C3 (CI 95% theo phân phối t)")

    standalone = find_para(doc, "Benchmark chỉ chạy trên một máy Windows")
    set_text(standalone, standalone.text + " Mục 6.8 bổ sung một replica set 3 node, nhưng vẫn chạy trên cùng một máy.")
    csfle = find_para(doc, "Explicit CSFLE randomized không benchmark equality query")
    set_text(csfle, csfle.text + " Mục 6.6 và 6.8 bổ sung các thí nghiệm này.")
    limitation = find_para(doc, "Cấu hình chính chạy theo thứ tự C0→C4")
    set_text(limitation, "Cấu hình chính chạy theo thứ tự C0→C4; validation đảo C4→C3 làm giảm nhưng không loại bỏ hoàn toàn ảnh hưởng cache/JIT/thứ tự. "
                         "Chương 6 bổ sung thí nghiệm RCBD với thứ tự ngẫu nhiên trong từng khối để kiểm soát yếu tố này.")
    rq5 = find_para(doc, "RQ5 – Ảnh hưởng tới hiệu năng")
    set_text(rq5, rq5.text + " Mục 6.2–6.3 bổ sung kiểm định thống kê và tái lập RCBD cho câu hỏi này.")
