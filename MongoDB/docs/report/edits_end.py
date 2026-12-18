"""Conclusion, references and appendices."""
from docx_helpers import find_para, set_text

NEW_REFERENCES = [
    "[19] L. Okman, N. Gal-Oz, Y. Gonen, E. Gudes, J. Abramov. Security Issues in NoSQL Databases. Proceedings of IEEE TrustCom, 2011, pp. 541–547.",
    "[20] A. Ron, A. Shulman-Peleg, A. Puzanov. Analysis and Mitigation of NoSQL Injections. IEEE Security & Privacy, 14(2), 2016, pp. 30–39.",
    "[21] R. A. Popa, C. M. S. Redfield, N. Zeldovich, H. Balakrishnan. CryptDB: Protecting Confidentiality with Encrypted Query Processing. Proceedings of ACM SOSP, 2011.",
    "[22] M. Naveed, S. Kamara, C. V. Wright. Inference Attacks on Property-Preserving Encrypted Databases. Proceedings of ACM CCS, 2015.",
    "[23] B. F. Cooper, A. Silberstein, E. Tam, R. Ramakrishnan, R. Sears. Benchmarking Cloud Serving Systems with YCSB. Proceedings of ACM SoCC, 2010.",
    "[24] A. Georges, D. Buytaert, L. Eeckhout. Statistically Rigorous Java Performance Evaluation. Proceedings of ACM OOPSLA, 2007.",
    "[25] R. S. Sandhu, E. J. Coyne, H. L. Feinstein, C. E. Youman. Role-Based Access Control Models. IEEE Computer, 29(2), 1996, pp. 38–47.",
    "[26] J. H. Saltzer, M. D. Schroeder. The Protection of Information in Computer Systems. Proceedings of the IEEE, 63(9), 1975, pp. 1278–1308.",
    "[27] B. L. Welch. The Generalization of “Student's” Problem when Several Different Population Variances are Involved. Biometrika, 34(1/2), 1947, pp. 28–35.",
    "[28] S. Holm. A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics, 6(2), 1979, pp. 65–70.",
    "[29] E. Barker. Recommendation for Key Management: Part 1 – General. NIST Special Publication 800-57 Part 1 Rev. 5, 2020.",
    "[30] OWASP Foundation. Testing for NoSQL Injection. OWASP Web Security Testing Guide v4.2.",
    "[31] Chính phủ nước CHXHCN Việt Nam. Nghị định số 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân, ban hành ngày 17/04/2023.",
    "[32] Quốc hội nước CHXHCN Việt Nam. Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, 2025.",
    "[33] C. Wohlin, P. Runeson, M. Höst, M. C. Ohlsson, B. Regnell, A. Wesslén. Experimentation in Software Engineering. Springer, 2012.",
    "[34] MongoDB Inc.. Schema Validation. MongoDB Database Manual, truy cập 27/11/2026.",
    "[35] MongoDB Inc.. Configuration File Options – security.javascriptEnabled. MongoDB Database Manual, truy cập 27/11/2026.",
    "[36] MongoDB Inc.. Rotate Encryption Keys (rewrapManyDataKey). MongoDB Database Manual, truy cập 27/11/2026.",
    "[37] MongoDB Inc.. CSFLE Encryption Schemas and Algorithms (Deterministic and Random). MongoDB Database Manual, truy cập 27/11/2026.",
    "[38] D. Ferrari, M. Carminati, M. Polino, S. Zanero. NoSQL Breakdown: A Large-scale Analysis of Misconfigured NoSQL Services. Proceedings of ACSAC, 2020, pp. 567–581. DOI: 10.1145/3427228.3427260.",
    "[39] Y. Song, G. Smaragdakis, H. Griffioen. Decoy Databases: Analyzing Attacks on Public Facing Databases. Proceedings of ACM IMC, 2025, pp. 709–726. DOI: 10.1145/3730567.3764481.",
    "[40] S. Sicari, A. Rizzardi, A. Coen-Porisini. Security & privacy issues and challenges in NoSQL databases. Computer Networks, vol. 206, 2022, 108828. DOI: 10.1016/j.comnet.2022.108828.",
    "[41] P. Colombo, E. Ferrari. Access control technologies for Big Data management systems: literature review and future trends. Cybersecurity, 2(1), 2019. DOI: 10.1186/s42400-018-0020-9.",
    "[42] M. R. U. Islam, M. S. Islam, Z. Ahmed, A. Iqbal, R. Shahriyar. Automatic Detection of NoSQL Injection Using Supervised Learning. Proceedings of IEEE COMPSAC, 2019, pp. 760–769. DOI: 10.1109/COMPSAC.2019.00113.",
    "[43] Rameshwar D. L., Ankush H. V., P. B. Honnavalli, Nagasundari S. The MongoDB injection dataset: A comprehensive collection of MongoDB – NoSQL injection attempts and vulnerabilities. Data in Brief, vol. 54, 2024, 110289. DOI: 10.1016/j.dib.2024.110289.",
    "[44] D. Van Landuyt, V. Wijshoff, W. Joosen. A study of NoSQL query injection in Neo4j. Computers & Security, vol. 137, 2024, 103590. DOI: 10.1016/j.cose.2023.103590.",
    "[45] S. Kamara, T. Moataz, O. Ohrimenko. Structured Encryption and Leakage Suppression. Advances in Cryptology – CRYPTO 2018, LNCS, Springer, pp. 339–370. DOI: 10.1007/978-3-319-96884-1_12.",
    "[46] S. Kamara, T. Moataz. Design and Analysis of a Stateless Document Database Encryption Scheme. MongoDB Technical Report, 10/08/2023 (MongoDB Cryptography Research Group).",
    "[47] P. Grubbs, M.-S. Lacharité, B. Minaud, K. G. Paterson. Learning to Reconstruct: Statistical Learning Theory and Encrypted Database Attacks. Proceedings of IEEE S&P, 2019, pp. 1067–1083. DOI: 10.1109/SP.2019.00030.",
    "[48] S. Kamara, A. Kati, T. Moataz, T. Schneider, A. Treiber, M. Yonli. SoK: Cryptanalysis of Encrypted Search with LEAKER – A framework for LEakage AttacK Evaluation on Real-world data. Proceedings of IEEE EuroS&P, 2022, pp. 90–108. DOI: 10.1109/EuroSP53844.2022.00014.",
    "[49] A. V. Papadopoulos, L. Versluis, A. Bauer, N. Herbst, J. von Kistowski, A. Ali-Eldin, C. L. Abad, J. N. Amaral, P. Tůma, A. Iosup. Methodological Principles for Reproducible Performance Evaluation in Cloud Computing. IEEE Transactions on Software Engineering, 47(8), 2021, pp. 1528–1543. DOI: 10.1109/TSE.2019.2927908.",
    "[50] E. van der Kouwe, G. Heiser, D. Andriesse, H. Bos, C. Giuffrida. SoK: Benchmarking Flaws in Systems Security. Proceedings of IEEE EuroS&P, 2019, pp. 310–325. DOI: 10.1109/EuroSP.2019.00031.",
]


def edit_conclusion(doc, w, R):
    c1 = find_para(doc, "Đề tài đã nghiên cứu và triển khai mô hình bảo mật nhiều lớp")
    set_text(c1, c1.text.replace("Bộ kiểm thử bảo mật đạt 15/15 PASS", "Bộ kiểm thử bảo mật gốc đạt 15/15 PASS trên C4"))
    c2 = find_para(doc, "Benchmark thực tế hoàn thành 800 raw run")
    w.after(c2)
    body_template = w.tpl_body
    w.tpl_body = c2._p  # match the indented style of the original conclusion
    for text in R["conclusion_paragraphs"]:
        w.para(text)
    w.tpl_body = body_template

    future_anchor = find_para(doc, "Kết hợp blockchain như một lớp xác minh")
    w.after(future_anchor)
    w.bullets([
        "Đánh giá Queryable Encryption ở quy mô lớn hơn: tần suất compaction metadata ECOC, ảnh hưởng của contention factor và mô phỏng kẻ tấn công quan sát liên tục mẫu truy cập [47], [48].",
        "Triển khai replica set trên nhiều máy thật với xác thực thành viên bằng X.509 thay cho keyFile, đo chi phí bắt tay TLS và độ trễ sao chép qua mạng.",
        f"Tăng số lần lặp theo phân tích công suất (khoảng {R['n_needed_range']} lần lặp mỗi nhóm cho hiệu ứng cỡ trung vị quan sát được) hoặc dùng thiết kế khối với nhiều khối hơn.",
        "Đưa ma trận tấn công và bộ SEC01–SEC22 vào pipeline CI/CD như security regression test, kèm kiểm tra cấu hình tự động (policy as code).",
        "Bổ sung mutual TLS/X.509 cho tài khoản dịch vụ và đánh giá chi phí bắt tay khi connection pool thay đổi.",
    ])


def edit_references(doc, w, R):
    last = find_para(doc, "[18] MongoDB Inc.. WiredTiger Storage Engine.")
    w.after(last)
    for ref in NEW_REFERENCES:
        w.para(ref)


def edit_appendices(doc, w, R):
    anchor = find_para(doc, "logs/security-events.jsonl: application security log")
    w.after(anchor)
    w.h2("B.3. Các lệnh chạy thí nghiệm mở rộng")
    w.code([
        "npm run analysis:statistics          # thống kê suy luận trên 800 raw run gốc",
        "npm run security:attack-matrix       # 9 tấn công x C0..C5",
        "npm run lab:up -- C5 --fresh && npm run seed -- C5",
        "npm run security:test:c5             # SEC01-SEC22 trên C5",
        "npm run extension:encrypted-query    # P/D/R/H, lưu trữ, tấn công tần suất",
        "npm run security:key-management      # xoay vòng CMK, crypto-shredding",
        "npm run extension:replica-qe         # replica set 3 node + Queryable Encryption",
        "npm run extension:rcbd               # 20 khối x 6 cấu hình (~45 phút)",
        "npm run extension:rcbd:analyze && npm run extension:charts",
        "npm run extension:all                # chạy toàn bộ các bước trên",
    ])
    w.para("Nếu cổng 27017 của máy đang bị dịch vụ khác sử dụng, đặt biến môi trường MONGO_HOST_PORT (ví dụ 27027) trước khi chạy; Compose vẫn chỉ publish trên 127.0.0.1.")
    w.h2("B.4. Cấu trúc bằng chứng mở rộng")
    w.bullets([
        "benchmark/summary/statistical-tests.{json,csv}, statistical-layer-summary.csv: kết quả kiểm định trên dữ liệu gốc.",
        "benchmark/extension/attack-matrix/: ma trận tấn công (JSON, CSV, Markdown) và metadata dataset của từng lần dựng.",
        "benchmark/extension/security/: kết quả SEC01–SEC22 trên C5 và system log tương ứng.",
        "benchmark/extension/rcbd/: raw latency từng khối, thiết kế thứ tự ngẫu nhiên, kết quả kiểm định cặp và evidence môi trường.",
        "benchmark/extension/encrypted-query/, key-management/: kết quả thí nghiệm mã hóa và quản lý khóa.",
        "benchmark/extension/replica-qe/: kết quả RS01–RS07, Queryable Encryption và write concern trên replica set.",
        "benchmark/extension/charts/: biểu đồ SVG/PNG của Chương 6.",
    ])
