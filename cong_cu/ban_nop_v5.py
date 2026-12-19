"""Bản nộp của báo cáo v5 (tối 19/12/2026), áp lên Bao_cao_CSDLNC_MongoDB_Security_v5.docx do nhóm lưu bằng Word lúc 19:59.
Không sửa tệp đầu vào. Chạy:
    python -X utf8 cong_cu/ban_nop_v5.py <v5.docx> <base_acc.docx> <tracked.docx>

Bước 1 (base_acc): chấp nhận 11 sửa đổi còn treo của đợt v5 (tác giả "Claude", mốc 2026-12-19T15:00:00Z) mà nhóm chưa
xử lý: đổi số trích dẫn [28]→[32], ngày truy cập của [62], gộp hai chuỗi đoạn ở mục 4.3.3 và Tiểu kết Chương 4, tách một
đoạn ở mục 5.3.3. Kiểm: văn bản sau khi chấp nhận trùng văn bản "chấp nhận" của tệp đầu vào.
Bước 2 (tracked): các sửa mới, đều là Track Changes tác giả "Claude", mốc 2026-12-19T13:40:00Z:
  - Bảng phân công nhiệm vụ: thêm phần việc theo xác nhận của nhóm (Chương 1, 2, Kết luận, tổng hợp và định dạng cho
    Nguyễn Hoàng Dũng; đợt đo E2–E6 trên máy i7 ngày 26/11/2026 và Chương 6 cho Phạm Quang Huy).
  - Phiếu chấm điểm: điền cột "Nội dung thực hiện" (tóm tắt từ Bảng phân công nhiệm vụ).
  - Phụ lục B.1: sửa câu bị cụt sau khi xóa chỗ trống, ghi commit c4f31cd (v4) và dce8408 (script đã sửa cách chấm, E21, E22).
Sau đó Word chấp nhận toàn bộ, cập nhật mục lục và xuất PDF (cong_cu/xuat_ban_nop.ps1).
"""
import re
import sys
import zipfile
from xml.sax.saxutils import escape

SRC, OUT_BASE, OUT_TRACKED = sys.argv[1], sys.argv[2], sys.argv[3]
AUTHOR, DATE, OLD_DATE = "Claude", "2026-12-19T13:40:00Z", "2026-12-19T15:00:00Z"
REPO = "https://github.com/ng-dung12055/CSDLNC-MongoDB-Security/commit/"


def text_of(s):
    s = re.sub(r"<w:del [^>/]*>.*?</w:del>", "", s, flags=re.S)
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", s))


def write_docx(src, out, xml):
    zin = zipfile.ZipFile(src)
    with zipfile.ZipFile(out, "w") as zout:
        for info in zin.infolist():
            data = xml.encode("utf8") if info.filename == "word/document.xml" else zin.read(info.filename)
            zout.writestr(info, data)


x = zipfile.ZipFile(SRC).read("word/document.xml").decode("utf8")
accepted_before = text_of(x)

# ---------------------------------------------------------------- bước 1: chấp nhận 11 sửa đổi còn treo
revs = re.findall(r"<w:(ins|del) ([^>]*?)/?>", x)
assert len(revs) == 11, len(revs)
assert all(f'w:author="{AUTHOR}"' in a and f'w:date="{OLD_DATE}"' in a for _, a in revs), revs
assert len(re.findall(r"<w:del [^>/]*>", x)) == 2 and len(re.findall(r"<w:ins [^>/]*>", x)) == 2
x = re.sub(r"<w:del [^>/]*>.*?</w:del>", "", x, flags=re.S)
x = re.sub(r"<w:ins [^>/]*>(.*?)</w:ins>", r"\1", x, flags=re.S)
assert len(re.findall(r"<w:ins [^>]*/>", x)) == 1
x = re.sub(r"<w:ins [^>]*/>", "", x)
merged = 0
while True:
    m = re.search(r"<w:del [^>]*/>", x)
    if not m:
        break
    a0 = max(x.rfind("<w:p ", 0, m.start()), x.rfind("<w:p>", 0, m.start()))
    a_ppr_end = x.find("</w:pPr>", a0) + len("</w:pPr>")
    a_end = x.find("</w:p>", m.end())
    assert a_ppr_end < a_end and m.start() < a_ppr_end
    b0 = a_end + len("</w:p>")
    assert x.startswith("<w:p", b0), x[b0:b0 + 80]
    bm = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", x[b0:], flags=re.S)
    # Như Word: đoạn gộp giữ dấu đoạn (và pPr) của đoạn sau.
    x = x[:a0] + bm.group(0) + x[a_ppr_end:a_end] + x[b0 + bm.end():]
    merged += 1
assert merged == 6, merged
assert not re.search(r"<w:(ins|del|moveFrom|moveTo)\b", x)
assert text_of(x) == accepted_before
write_docx(SRC, OUT_BASE, x)
base_text = text_of(x)

# ---------------------------------------------------------------- bước 2: sửa mới, có Track Changes
ids = [int(i) for i in re.findall(r'w:id="(\d+)"', x)]
next_id = [max(ids + [0]) + 1000]


def rid():
    next_id[0] += 1
    return next_id[0]


def ins_run(rpr, t):
    return (f'<w:ins w:id="{rid()}" w:author="{AUTHOR}" w:date="{DATE}"><w:r>{rpr}'
            f'<w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:ins>')


def para_bounds(key):
    assert x.count(key) == 1, (key, x.count(key))
    j = x.find(key)
    p0 = max(x.rfind("<w:p ", 0, j), x.rfind("<w:p>", 0, j))
    return p0, x.find("</w:p>", j) + len("</w:p>")


RUN = r"<w:r\b[^>]*>(<w:rPr>.*?</w:rPr>)?<w:t(?: [^>]*)?>([^<]*)</w:t></w:r>"


def tracked(key, old, new, label, after=None):
    """Trong đoạn chứa key: xóa old và chèn new vào chỗ đó; với after: chỉ chèn new ngay sau chuỗi after."""
    global x
    p0, p1 = para_bounds(key)
    par = x[p0:p1]
    hm = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", par, flags=re.S)
    head, body = par[:hm.end()], par[hm.end():-len("</w:p>")]
    # Đoạn chỉ gồm run văn bản thường, cộng các phần chèn/xóa đã đánh dấu ở bước này (giữ nguyên, không tính vào văn bản).
    tokens = [(m.group(0), None) if m.group(0).startswith("<w:ins") else (None, m)
              for m in re.finditer(rf"<w:ins [^>/]*>.*?</w:ins>|{RUN}", body, flags=re.S)]
    assert "".join(t or m.group(0) for t, m in tokens) == body, (label, body[:300])
    full = "".join(m.group(2) for t, m in tokens if m)
    anchor = escape(after if after is not None else old)
    assert full.count(anchor) == 1, (label, anchor)
    a = full.find(anchor) + (len(anchor) if after is not None else 0)
    b = a if after is not None else a + len(anchor)
    pieces, pos = [], 0  # (rpr, text, start, end, raw), cắt tại a và b
    for raw, m in tokens:
        if raw:
            pieces.append(("", "", pos, pos, raw))
            continue
        rpr, t = m.group(1) or "", m.group(2)
        cuts = sorted({pos, pos + len(t)} | {c for c in (a, b) if pos < c < pos + len(t)})
        for s, e in zip(cuts, cuts[1:]):
            pieces.append((rpr, t[s - pos:e - pos], s, e, None))
        pos += len(t)
    keep = lambda p: p[4] or f'<w:r>{p[0]}<w:t xml:space="preserve">{p[1]}</w:t></w:r>'
    before = [p for p in pieces if p[3] <= a and (p[4] is None or p[2] <= a)]
    dels = [p for p in pieces if p[4] is None and a <= p[2] and p[3] <= b and a < b]
    rest = [p for p in pieces if p not in before and p not in dels]
    assert all(p[2] >= b for p in rest), label
    ins_rpr = dels[0][0] if dels else [p for p in before if p[4] is None][-1][0]
    out = [keep(p) for p in before]
    out += [f'<w:del w:id="{rid()}" w:author="{AUTHOR}" w:date="{DATE}"><w:r>{p[0]}'
            f'<w:delText xml:space="preserve">{p[1]}</w:delText></w:r></w:del>' for p in dels]
    out.append(ins_run(ins_rpr, new))
    out += [keep(p) for p in rest]
    x = x[:p0] + head + "".join(out) + "</w:p>" + x[p1:]
    print(f"[{label}] - {old!r}\n   + {new!r}")


def tracked_insert(key, after, new, label):
    tracked(key, "", new, label, after=after)


# Bảng phân công nhiệm vụ
tracked("Phân tích thống kê kết quả. Viết Chương 3 và Chương 4.", "Chương 3 và Chương 4.",
        "Chương 1 đến Chương 4 và phần Kết luận. Tổng hợp và định dạng báo cáo.", "Phân công – Nguyễn Hoàng Dũng")
tracked("Đo bổ sung tài nguyên (E19). Viết Chương 5.", "Viết Chương 5.",
        "Chạy đợt đo ngày 26/11/2026 trên máy i7-14700K (E2–E6). Viết Chương 5 và Chương 6.", "Phân công – Phạm Quang Huy")

# Phiếu chấm điểm: cột "Nội dung thực hiện" (ô thứ ba của hàng mỗi học viên, đang trống)
PHIEU = {
    "MSV : 23810310338": "Môi trường C0–C4; kiểm thử SEC, ma trận tấn công C0–C4, benchmark E1 và phân tích thống kê; "
                         "viết Chương 1–4 và Kết luận; tổng hợp, định dạng báo cáo",
    "MSV : 23810310347": "Cấu hình C5; kiểm thử trên C5 (E7–E16, E20), đo bổ sung E19; đợt đo trên máy i7 (E2–E6); "
                         "viết Chương 5 và Chương 6",
}
for key, content in PHIEU.items():
    assert x.count(key) == 1
    j = x.find(key)
    r0, r1 = x.rfind("<w:tr", 0, j), x.find("</w:tr>", j)
    row = x[r0:r1]
    cells = list(re.finditer(r"<w:tc>.*?</w:tc>", row, flags=re.S))
    assert len(cells) == 5
    c = cells[2].group(0)
    assert text_of(c) == "" and c.count("<w:p ") == 1 and "<w:r>" not in c and "<w:r " not in c, c
    rpr = '<w:rPr><w:color w:val="auto"/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>'
    c2 = c.replace("</w:pPr></w:p>", "</w:pPr>" + ins_run(rpr, content) + "</w:p>")
    assert c2 != c
    row2 = row[:cells[2].start()] + c2 + row[cells[2].end():]
    x = x[:r0] + row2 + x[r1:]
    print(f"[Phiếu chấm – {key}] + {content!r}")

# Phụ lục B.1
B1 = "Commit d264ce2 chứa mã và kết quả của E1–E19."
tracked_insert(B1, "và bản v4 của báo cáo", f" có trong commit c4f31cd: {REPO}c4f31cd", "B.1 – bản v4")
tracked(B1, " Script đã sửa cách chấm, kết quả E21, E22 và bản v5 chưa có trên kho .",
        f" Script đã sửa cách chấm và kết quả E21, E22 có trong commit dce8408: {REPO}dce8408; "
        "bản v5 của báo cáo được đưa lên kho ở commit ngay sau đó.", "B.1 – E21, E22, bản v5")

assert "[CẦN" not in text_of(x)
write_docx(SRC, OUT_TRACKED, x)
print("ghi", OUT_BASE, "và", OUT_TRACKED, "| id cuối:", next_id[0])
