"""Chapter 2 rewritten: shorter, and every MongoDB concept is tied to its security consequence.
The original figure, example and tables are moved (not re-created) so their formatting is kept."""
from docx.oxml.ns import qn
from docx.table import Table
from docx_helpers import append_rows, find_para, vn


def _text(el):
    return "".join(el.itertext()) if el.tag == qn("w:p") else ""


def _renumber(caption, old, new):
    for t in caption.iter(qn("w:t")):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new)
            return
    raise KeyError(old)


def rewrite_chapter2(doc, w, D):
    start = find_para(doc, "CHƯƠNG 2.", "Heading 1")._p
    end = find_para(doc, "CHƯƠNG 3.", "Heading 1")._p
    elements = []
    el = start.getnext()
    while el is not end:
        elements.append(el)
        el = el.getnext()

    def caption_and_next(prefix):
        cap = next(e for e in elements if _text(e).startswith(prefix))
        return cap, cap.getnext()

    figure = next(e for e in elements if e.tag == qn("w:p") and e.xpath(".//pic:pic"))
    figure_caption = next(e for e in elements if _text(e).startswith("Hình 2.1"))
    t21 = caption_and_next("Bảng 2.1")
    ex21 = caption_and_next("Ví dụ 2.1")
    t22 = caption_and_next("Bảng 2.2")
    t23 = caption_and_next("Bảng 2.3")
    for e in elements:
        e.getparent().remove(e)
    del ex21  # the basic document example is dropped in the condensed chapter

    rq, eq = D["rq"], D["eq"]
    rows = {r["variant"]: r for r in eq["rows"]}
    wc = rq["writeConcern"]

    def put(*els):
        for e in els:
            w._insert(e)

    w.after(start)
    w.para("Chương này chỉ trình bày những đặc điểm kiến trúc của MongoDB có hệ quả trực tiếp đến bảo mật; Bảng 2.3 cuối chương tổng hợp hệ quả và nơi kiểm chứng.")

    w.h2("2.1. NoSQL và mô hình document")
    w.para("NoSQL chỉ nhóm hệ quản trị không lấy bảng quan hệ làm mô hình duy nhất. Bigtable [1] và Dynamo [2] định hình các kiến trúc lưu trữ phân tán, mở rộng ngang; từ đó hình "
           "thành bốn mô hình phổ biến là key–value, document, wide-column và graph (Hình 2.1). NoSQL không thay thế cơ sở dữ liệu quan hệ mà bổ sung lựa chọn theo "
           "access pattern.")
    put(figure, figure_caption)  # Bảng 2.1 dropped: it repeats Hình 2.1
    w.para("MongoDB thuộc nhóm document với ba cấp logic Database → Collection → Document. Về bảo mật, cấp collection (hoặc view) là đơn vị nhỏ nhất mà RBAC cấp quyền, trong khi "
           "document và field là đơn vị mà mã hóa cấp trường tác động. Khoảng cách giữa hai cấp này là nguồn gốc của lỗ hổng A3 ở Chương 6.")

    w.h2("2.2. CAP, write concern và mục tiêu Availability")
    w.para("Gilbert và Lynch [3] chỉ ra rằng khi xảy ra phân hoạch mạng, hệ phân tán không thể đồng thời bảo đảm đầy đủ tính nhất quán và tính sẵn sàng cho mọi yêu cầu. MongoDB "
           "không gắn cố định nhãn CP hay AP mà cho ứng dụng chọn mức bảo đảm qua read concern và write concern. Ghi với w:\"majority\" chỉ được xác nhận khi đa số thành viên "
           "replica set đã ghi bền vững, nên không bị mất khi primary gặp sự cố. Trong mô hình CIA, đây là cơ chế phục vụ Integrity và Availability, và nó có chi phí: trên "
           f"replica set ba node của đề tài, p50 của một insert là {vn(wc['w1']['p50Ms'], 2)} ms với w:1 và {vn(wc['majority']['p50Ms'], 2)} ms với w:majority (mục 6.8).")

    w.h2("2.3. BSON và cách biểu diễn dữ liệu mã hóa")
    w.para("Document được tuần tự hóa bằng BSON, định dạng nhị phân bổ sung các kiểu như ObjectId, Date, Decimal128 và Binary (Bảng 2.1).")
    put(*t22)
    _renumber(t22[0], "Bảng 2.2.", "Bảng 2.1.")
    append_rows(Table(t22[1], doc._body), [["Binary subtype 6", "BinData(6, ...)", "Ciphertext CSFLE/Queryable Encryption"]])
    w.para("Trường được mã hóa bằng CSFLE hoặc Queryable Encryption được lưu dưới dạng BinData subtype 6; byte đầu của payload cho biết loại mã hóa (deterministic, randomized, "
           "QE indexed…). Các kiểm thử SEC12 và RS06 dùng đặc điểm này để xác nhận server, secondary và oplog chỉ chứa ciphertext. Vì mỗi ciphertext mang thêm key ID, IV và "
           f"HMAC, document tăng từ {rows['P']['avgObjSizeBytes']} lên {rows['R']['avgObjSizeBytes']} byte khi mã hóa ba trường (mục 6.6).")

    w.h2("2.4. Thiết kế lược đồ và ranh giới phân quyền")
    w.para("Embedding đặt dữ liệu liên quan trong cùng document; referencing tách thành collection riêng. Lựa chọn thường dựa trên access pattern (Bảng 2.2), nhưng nó cũng "
           "quyết định ranh giới phân quyền.")
    put(*t23)
    _renumber(t23[0], "Bảng 2.3.", "Bảng 2.2.")
    append_rows(Table(t23[1], doc._body), [["Phân quyền", "Quyền theo collection áp lên cả trường nhạy cảm được nhúng", "Có thể cấp quyền riêng cho collection nhạy cảm"]])
    w.para("Do RBAC built-in không có quyền theo field, khi salary được nhúng trong employees thì quyền find trên employees đồng nghĩa với quyền đọc lương. Ba cách tách quyền là "
           "chuyển trường nhạy cảm sang collection riêng, cấp quyền trên view chiếu (C5), hoặc mã hóa trường ở client (C4/C5). Flexible schema cho phép document khác cấu trúc, "
           "nhưng $jsonSchema validation [34] có thể ràng buộc kiểu dữ liệu; C5 dùng nó để buộc các trường nhạy cảm phải là ciphertext (SEC20, A9).")

    w.h2("2.5. CRUD, privilege action và transaction")
    w.para("Mỗi thao tác CRUD tương ứng một privilege action (find, insert, update, remove); role là tập các cặp tài nguyên–action [5]. Role built-in readWrite có cả "
           "dropCollection, nên tài khoản ứng dụng ở C1 xóa được collection (A2). Ngoài tính nguyên tử trên một document, MongoDB hỗ trợ transaction nhiều document; "
           "Queryable Encryption dùng transaction nội bộ để ghi document cùng metadata (RS06).")

    w.h2("2.6. Index, query planner và truy vấn trên dữ liệu mã hóa")
    w.para("Query planner chọn giữa quét index (IXSCAN) và quét toàn collection (COLLSCAN); explain(\"executionStats\") cho biết số key và document đã đọc. Với dữ liệu mã hóa, "
           "index chỉ còn tác dụng khi cùng một plaintext tạo ra giá trị so khớp được: deterministic CSFLE cho cùng ciphertext, Queryable Encryption sinh tag có index trong "
           "__safeContent__, còn randomized CSFLE buộc ứng dụng quét và giải mã ở client "
           f"(chậm ×{vn(rows['R']['slowdownVsPlaintext'], 0)}, mục 6.6). Truy vấn khoảng trên dữ liệu mã hóa chỉ có ở QE. Vì vậy index và chế độ mã hóa phải được thiết kế cùng nhau.")

    w.h2("2.7. WiredTiger và dữ liệu at rest")
    w.para("WiredTiger là storage engine mặc định, quản lý cache, checkpoint và journal (write-ahead log) để phục hồi sau sự cố [18]. Dữ liệu được nén (mặc định snappy), nhưng "
           "nén không phải là mã hóa: thí nghiệm A6 sao chép volume dữ liệu và mở bằng mongod --noauth, đọc được toàn bộ trường nhạy cảm ở C0–C3. Encrypted storage engine "
           "chỉ có ở Enterprise [11]; với Community, lựa chọn là mã hóa ở tầng filesystem/đĩa hoặc mã hóa trường ở client.")

    w.h2("2.8. Replication, sharding và bảo mật nội bộ cụm")
    w.para("Replica set gồm một primary nhận ghi và các secondary sao chép oplog, có bầu chọn primary mới khi sự cố; sharding phân phối dữ liệu qua shard, mongos và config server. "
           "Topology nhiều node đòi hỏi thêm: các thành viên xác thực lẫn nhau bằng keyFile hoặc X.509 [7], TLS giữa các thành viên, và lưu ý rằng oplog nhân bản mọi lần ghi ra "
           "mọi node và vào backup. Queryable Encryption yêu cầu replica set hoặc sharded cluster (kiểm chứng RS01–RS07, mục 6.8).")

    w.h2("2.9. Tổng hợp: từ kiến trúc MongoDB đến yêu cầu bảo mật")
    w.caption("Bảng 2.3. Đặc điểm kiến trúc, hệ quả bảo mật và vị trí kiểm chứng")
    w.table(["Đặc điểm MongoDB", "Hệ quả bảo mật", "Kiểm chứng"], [
        ["Collection/view là đơn vị phân quyền", "Trường nhúng không tách quyền được nếu không dùng view hoặc mã hóa", "A3, SEC16–SEC18"],
        ["BSON BinData subtype 6", "Nhận diện ciphertext; document lớn hơn", "SEC12, RS06, mục 6.6"],
        ["Index và query planner", "Chế độ mã hóa quyết định index còn dùng được hay không", "Mục 6.6, 6.8"],
        ["Schema validation", "Rào chắn chống ghi plaintext vào trường nhạy cảm", "A9, SEC20"],
        ["Server-side JavaScript", "Bề mặt injection ($where, $function)", "A7, SEC19"],
        ["WiredTiger nén nhưng không mã hóa", "File dữ liệu và backup đọc được offline", "A6"],
        ["Oplog và replication", "Dữ liệu được nhân bản ra mọi node", "RS05, RS06"],
        ["Write concern", "Đánh đổi độ bền với độ trễ", "Mục 6.8"],
    ], widths=[2600, 4200, 2271])
