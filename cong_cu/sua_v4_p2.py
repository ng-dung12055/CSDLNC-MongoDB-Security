"""Nhóm P2 (văn phong) của yêu cầu biên tập ngày 19/12/2026, áp lên bản v4 sau P1 (đầu ra của can_cot_bang_v4.py,
trước khi Word cập nhật trường). Chỉ sửa câu chữ: không đổi số liệu, không đổi kết luận.
Mọi thay đổi nội dung được ghi bằng Track Changes, tác giả "Claude", mốc ngày riêng của P2 để tách với P0/P1.
Chỗ sửa nằm trong đoạn P0/P1 đã chèn: lồng w:del vào w:ins cũ và tách w:ins cũ quanh phần chèn mới (không sửa thẳng).
Chạy:  python -X utf8 cong_cu/sua_v4_p2.py <v4_p1.docx> <v4_p2.docx>
Đọc thêm: hinh_moi/hinh_3_1_kien_truc_lab.png (Hình 3.1 vẽ lại, chữ "ciphertext" trong hình thành "bản mã")."""
import bisect, collections, html, re, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = sys.argv[1], sys.argv[2]
AUTH, DATE = "Claude", "2026-12-19T12:00:00Z"
_id = [940000]
def nid():
    _id[0] += 1
    return str(_id[0])
def esc(s): return escape(s, {'"': "&quot;"})
T_RE = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")
def text_of(xml): return html.unescape("".join(T_RE.findall(xml)))
def t_el(s, deleted=False):
    tag = "w:delText" if deleted else "w:t"
    sp = ' xml:space="preserve"' if s[:1].isspace() or s[-1:].isspace() else ""
    return f"<{tag}{sp}>{esc(s)}</{tag}>"
def ins(inner): return f'<w:ins w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}">{inner}</w:ins>'
def dele(inner): return f'<w:del w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}">{inner}</w:del>'
def mark(tag): return f'<w:{tag} w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}"/>'

z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")
SRC_DOC = doc
LOG = []
def log(msg): LOG.append(msg); print(msg)

PARA = re.compile(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>|<w:p(?: [^>]*)?/>", re.S)
RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
INS_EL = re.compile(r"<w:ins (?:(?!/>)[^>])*>.*?</w:ins>", re.S)
DEL_EL = re.compile(r"<w:del (?:(?!/>)[^>])*>.*?</w:del>", re.S)
def rpr_of_run(r): return (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]

# ---------- chuẩn hóa (không đổi nội dung) ----------
doc, n1 = re.subn(r"<w:t(?: [^>]*)?>([^<]*)</w:t><w:lastRenderedPageBreak/><w:t(?: [^>]*)?>([^<]*)</w:t>", r'<w:t xml:space="preserve">\1\2</w:t>', doc)
CHILD = re.compile(r"<w:t(?: [^>]*)?>[^<]*</w:t>|<w:instrText(?: [^>]*)?>[^<]*</w:instrText>|<w:(?:tab|br|cr|lastRenderedPageBreak|noBreakHyphen|softHyphen|fldChar)(?: [^>]*)?/>")
n2 = [0]
def split_multi(m):
    r = m.group(0)
    if "<w:t>" not in r and "<w:t " not in r or re.search(r"<w:(drawing|pict|object|sym)\b", r): return r
    open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0); rpr = rpr_of_run(r)
    body = r[len(open_tag) + len(rpr):-len("</w:r>")]
    kids = CHILD.findall(body)
    if len(kids) <= 1 or "".join(kids) != body: return r
    n2[0] += 1
    return "".join(f"{open_tag}{rpr}{k}</w:r>" for k in kids)
doc = RUN.sub(split_multi, doc)
log(f"[chuẩn bị] gộp {n1} cặp w:t quanh lastRenderedPageBreak; tách {n2[0]} run có nhiều w:t")

# ---------- vùng loại trừ, vị trí trong cấu trúc ----------
def structure():
    ins_iv = [(m.start(), m.end(), m.group(0)[:m.group(0).index(">") + 1]) for m in INS_EL.finditer(doc)]
    del_iv = [(m.start(), m.end()) for m in DEL_EL.finditer(doc)]
    paras = [(m.start(), m.end(), (re.search(r'<w:pStyle w:val="([^"]+)"', m.group(0)) or [None, "N"])[1]) for m in PARA.finditer(doc)]
    tbls = [(m.start(), m.end()) for m in TBL.finditer(doc)]
    h_ref = [p for p in paras if p[2] == "Heading1" and "DANH MỤC TÀI LIỆU THAM KHẢO" in text_of(doc[p[0]:p[1]])][0]
    h_pla = [p for p in paras if p[2] == "Heading1" and text_of(doc[p[0]:p[1]]).startswith("PHỤ LỤC A")][0]
    body0 = [p for p in paras if p[2] == "Heading1" and "LỜI MỞ ĐẦU" in text_of(doc[p[0]:p[1]])][0][0]
    excl = [(p[0], p[1]) for p in paras if p[2].startswith("TOC") or p[2] == "TableofFigures"] + [(h_ref[1], h_pla[0])]
    return dict(ins=ins_iv, dele=del_iv, paras=paras, tbls=tbls, excl=sorted(excl), body0=body0)
def find_iv(ivs, pos):
    i = bisect.bisect_right([a for a, *_ in ivs], pos) - 1
    return ivs[i] if i >= 0 and ivs[i][0] <= pos < ivs[i][1] else None

def new_run(s, rpr):
    if s.startswith("[CẦN BỔ SUNG"):
        rpr = rpr.replace("</w:rPr>", '<w:highlight w:val="yellow"/></w:rPr>') if rpr else '<w:rPr><w:highlight w:val="yellow"/></w:rPr>'
    return f"<w:r>{rpr}{t_el(s)}</w:r>"
def rewrite_run(r, pos, ops, S):
    """ops: [(a, b, new)] trên chữ của run (một w:t), không chồng lấn, tăng dần. Trả về XML thay cho run."""
    open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0); rpr = rpr_of_run(r)
    tm = T_RE.search(r)
    assert r[len(open_tag) + len(rpr):tm.start()] == "" and r[tm.end():] == "</w:r>", r[:200]
    s = html.unescape(tm.group(1))
    outer = find_iv(S["ins"], pos)
    if outer and DATE in outer[2]:  # chèn của chính P2: sửa thẳng
        out, prev = [], 0
        for a, b, new in ops: out += [s[prev:a], new]; prev = b
        return f"{open_tag}{rpr}{t_el(''.join(out) + s[prev:])}</w:r>"
    def plain(x): return f"{open_tag}{rpr}{t_el(x)}</w:r>" if x else ""
    def gone(x): return dele(f"{open_tag}{rpr}{t_el(x, True)}</w:r>") if x else ""
    def added(x):
        if not x: return ""
        segs = [y for y in re.split(r"(\[CẦN BỔ SUNG[^\]]*\])", x) if y]
        block = ins("".join(new_run(y, rpr) for y in segs))
        if outer:  # đóng w:ins cũ, chèn w:ins mới, mở lại w:ins cũ (cùng tác giả, cùng ngày, id mới)
            return "</w:ins>" + block + re.sub(r'w:id="\d+"', f'w:id="{nid()}"', outer[2], count=1)
        return block
    out, prev = [], 0
    for a, b, new in ops:
        assert a >= prev
        out += [plain(s[prev:a]), gone(s[a:b]), added(new)]; prev = b
    out.append(plain(s[prev:]))
    return "".join(out)

def find_para(key, nth=None, style=None, exact=False):
    hits = [m for m in PARA.finditer(doc)
            if (text_of(m.group(0)).strip() == key if exact else key in text_of(m.group(0)))
            and (style is None or f'<w:pStyle w:val="{style}"/>' in m.group(0))]
    if nth is None and len(hits) != 1: raise SystemExit(f"Khóa đoạn không duy nhất ({len(hits)}): {key!r}")
    m = hits[nth or 0]
    return m.start(), m.end(), m.group(0)
def edit_ops(key, target, make_ops, tag, **kw):
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    for m in RUN.finditer(doc, a, b):
        if find_iv(S["dele"], m.start()): continue
        ts = T_RE.findall(m.group(0))
        if len(ts) != 1: continue
        s = html.unescape(ts[0])
        if s.count(target) != 1: continue
        new = rewrite_run(m.group(0), m.start(), make_ops(s.index(target)), S)
        doc = doc[:m.start()] + new + doc[m.end():]
        return
    raise SystemExit(f"[{tag}] Không tìm thấy {target!r} trong một run của đoạn: {text_of(p)[:90]!r}")
def edit(key, old, new, tag, **kw):
    edit_ops(key, old, lambda i: [(i, i + len(old), new)], tag, **kw)
    log(f"[{tag}] {old[:70]!r} -> {new[:90]!r}")
def insert_after(key, after, new, tag, **kw):
    edit_ops(key, after, lambda i: [(i + len(after), i + len(after), new)], tag, **kw)
    log(f"[{tag}] chèn sau {after[-40:]!r}: {new!r}")
def gloss(key, ctx, term, vi, tag, **kw):
    """Chú tiếng Việt ở lần dùng đầu: 'vi (term)', chỉ chèn, giữ nguyên chữ cũ."""
    edit_ops(key, ctx + term, lambda i: [(i + len(ctx), i + len(ctx), vi + " ("), (i + len(ctx) + len(term), i + len(ctx) + len(term), ")")], tag, **kw)
    log(f"[{tag}] chú nghĩa: {vi} ({term})")

def del_para(key, tag, **kw):
    """Xóa cả đoạn (tracked). Run nằm trong w:ins cũ thì lồng w:del vào trong."""
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    def conv(m):
        pos = a + m.start()
        if find_iv(S["dele"], pos): return m.group(0)
        r = m.group(0)
        r = re.sub(r"<w:t( [^>]*)?>", r"<w:delText\1>", r).replace("</w:t>", "</w:delText>")
        return dele(r)
    body = RUN.sub(conv, p)
    pm = re.search(r"<w:pPr>.*?</w:pPr>", body, re.S)
    assert pm and "<w:ins " not in pm.group(0)
    ppr = pm.group(0)
    ppr2 = ppr.replace("<w:rPr>", "<w:rPr>" + mark("del"), 1) if "<w:rPr>" in ppr else ppr.replace("</w:pPr>", f"<w:rPr>{mark('del')}</w:rPr></w:pPr>")
    doc = doc[:a] + body.replace(ppr, ppr2, 1) + doc[b:]
    log(f"[{tag}] xóa đoạn {text_of(p)[:70]!r}")

BODY_RPR = '<w:rPr><w:color w:val="auto"/></w:rPr>'
def restyle(p, join_next):
    """Đổi đoạn danh sách thành đoạn thường (w:pPrChange); join_next: xóa dấu đoạn (nối với đoạn sau) và thêm dấu cách."""
    pm = re.search(r"<w:pPr>(.*?)</w:pPr>", p, re.S)
    inner = pm.group(1) if pm else ""
    rm = re.search(r"<w:rPr>.*?</w:rPr>", inner, re.S)
    rpr = rm.group(0) if rm else ""
    base = inner.replace(rpr, "", 1) if rm else inner
    assert "<w:sectPr" not in base and "<w:pPrChange" not in base and "<w:ins " not in rpr
    is_list = "ListParagraph" in base or "<w:numPr>" in base
    if join_next: rpr = rpr.replace("<w:rPr>", "<w:rPr>" + mark("del"), 1) if rpr else f"<w:rPr>{mark('del')}</w:rPr>"
    if is_list:
        new_ppr = f"<w:pPr>{rpr}<w:pPrChange w:id=\"{nid()}\" w:author=\"{AUTH}\" w:date=\"{DATE}\"><w:pPr>{base}</w:pPr></w:pPrChange></w:pPr>"
    else:
        new_ppr = f"<w:pPr>{base}{rpr}</w:pPr>"
    p2 = p.replace(pm.group(0), new_ppr, 1) if pm else p.replace(">", ">" + new_ppr, 1)
    if join_next:
        runs = RUN.findall(p2)
        last_rpr = rpr_of_run(runs[-1]) if runs else BODY_RPR
        last_rpr = re.sub(r"<w:b/>|<w:bCs/>", "", last_rpr)
        p2 = p2[:-len("</w:p>")] + ins(f"<w:r>{last_rpr}{t_el(' ')}</w:r>") + "</w:p>"
    return p2
def merge_chain(specs, tag, join=True):
    """specs: [(key, kw)]; các đoạn liền nhau, nối thành một đoạn thường (join) hoặc chỉ bỏ định dạng danh sách."""
    global doc
    for i, (key, kw) in enumerate(specs):
        a, b, p = find_para(key, **kw)
        doc = doc[:a] + restyle(p, join and i < len(specs) - 1) + doc[b:]
    log(f"[{tag}] {'nối' if join else 'bỏ gạch đầu dòng'} {len(specs)} đoạn, bắt đầu {specs[0][0][:50]!r}")

def global_pass(name, rule, gloss_vi=None, table_filter=None):
    """rule(s) -> [(a, b, new_text, english)]; gloss_vi: ở lần gặp đầu trong thân bài (ngoài tiêu đề, chú thích),
    new_text được viết thành 'new_text (english)'."""
    global doc
    S = structure()
    state = {"n": 0, "glossed": gloss_vi is None}
    def cb(m):
        pos, r = m.start(), m.group(0)
        if find_iv(S["excl"], pos) or find_iv(S["dele"], pos) or "Consolas" in rpr_of_run(r): return r
        if table_filter is not None:
            t = find_iv(S["tbls"], pos)
            if not t or not table_filter(doc[t[0]:t[1]]): return r
        ts = T_RE.findall(r)
        if len(ts) != 1: return r
        s = html.unescape(ts[0])
        found = rule(s)
        if not found: return r
        ops = []
        for a, b, new, eng in found:
            if not state["glossed"] and pos >= S["body0"] and eng:
                para = find_iv(S["paras"], pos)
                if para and not para[2].startswith(("Heading", "Caption")):
                    new = f"{new} ({eng})"; state["glossed"] = True
                    log(f"[{name}] chú nghĩa ở lần đầu: {new!r} | {s[max(0, a - 40):b + 30]!r}")
            ops.append((a, b, new))
        state["n"] += len(ops)
        return rewrite_run(r, pos, ops, S)
    doc = RUN.sub(cb, doc)
    log(f"[{name}] {state['n']} chỗ")
    return state["n"]
def cap(word, like): return word[:1].upper() + word[1:] if like[:1].isupper() else word
def simple_rule(pattern, vi, eng=None, special=()):
    rx = re.compile(pattern)
    def rule(s):
        out = []
        for m in rx.finditer(s):
            t = m.group(0)
            for k, v in special:
                if t == k: out.append((m.start(), m.end(), v, None)); break
            else:
                out.append((m.start(), m.end(), cap(vi, t), eng))
        return out
    return rule

# ====================== 1. Gạch đầu dòng ở Diễn giải và Tiểu kết thành đoạn văn ======================
merge_chain([("Thứ ba, chi phí RBAC có cùng hướng ở 16/16 tổ hợp", {}),
             ("Công suất kiểm định hạn chế là một cách giải thích.", {}),
             ("Muốn phát hiện g ≈ 0,37 với công suất 80%", {}),
             ("TLS cũng tương tự. Kết quả còn phụ thuộc phép kiểm", {})], "P2 4.3.3 Diễn giải")
merge_chain([("Về RQ1, phần C0–C4:", {"exact": True}), ("C4 đạt 15/15 ca SEC.", {"exact": True}),
             ("Trong ma trận, C4 chặn 6/9 tấn công", {}), ("Ba tấn công còn lại (A7–A9) đi qua tài khoản ứng dụng hợp lệ.", {"exact": True}),
             ("Ma trận cũng làm lộ giới hạn của phân quyền theo collection", {}), ("Đối chiếu với H1: kết quả ủng hộ vế thứ nhất", {})], "P2 Tiểu kết Ch4, RQ1")
merge_chain([("Về RQ2, phần dữ liệu gốc:", {"exact": True}), ("Authentication không tạo chi phí vượt nhiễu đo.", {"exact": True}),
             ("RBAC, TLS và CSFLE có trung vị độ trễ tăng 4,04%, 3,08% và 5,71% (Bảng 4.7).", {"exact": True}),
             ("Sau hiệu chỉnh Holm, chỉ 3/64 khác biệt còn có ý nghĩa, đều là C4/C3", {}),
             ("Thứ tự chạy cố định của benchmark gốc chưa cho phép tách chi phí nhỏ", {}),
             ("dữ liệu gốc ủng hộ vế \"độ trễ có xu hướng tăng theo số lớp\". Phần tài nguyên", {})], "P2 Tiểu kết Ch4, RQ2")
merge_chain([("Đối chiếu với H2:", {"exact": True}), ("được ủng hộ cho CSFLE.", {"style": "ListParagraph"}),
             ("Với TLS, mới có xu hướng cùng chiều (CI95 theo khối", {}), ("Vế này không được ủng hộ cho Authentication và C5.", {"exact": True}),
             ("Phần tài nguyên của H2 không được RCBD đo", {})], "P2 Tiểu kết Ch5, H2")
merge_chain([("Truy vấn trên trường mã hóa. Randomized CSFLE", {}), ("Lưu trữ. CSFLE làm document gần gấp đôi.", {}),
             ("Quản lý khóa. Xoay vòng CMK không chạm", {}), ("Replica set. Cụm ba node với keyFile", {}),
             ("Queryable Encryption. Chạy được truy vấn bằng và khoảng", {})], "P2 Tiểu kết Ch6", join=False)
# chữ nối trong các đoạn vừa ghép
edit("Công suất kiểm định hạn chế là một cách giải thích.", "Công suất kiểm định hạn chế là một cách giải thích. Với", "Một lý do là công suất kiểm định còn thấp: với", "P2 4.3.3")
edit("Về RQ1, phần C0–C4:", "phần C0–C4:", "ở phần C0–C4,", "P2 Tiểu kết Ch4", exact=True)
edit("Về RQ2, phần dữ liệu gốc:", "phần dữ liệu gốc:", "với dữ liệu gốc,", "P2 Tiểu kết Ch4", exact=True)
edit("Authentication không tạo chi phí vượt nhiễu đo.", "Authentication", "xác thực", "P2 Tiểu kết Ch4", exact=True)
edit("được ủng hộ cho CSFLE.", "Vế \"chi phí", "vế \"chi phí", "P2 Tiểu kết Ch5", style="ListParagraph")
edit("Vế này không được ủng hộ cho Authentication và C5.", "Authentication", "xác thực", "P2 Tiểu kết Ch5", exact=True)
edit("Về RQ3.", "Về RQ3.", "Về RQ3, kết quả của chương gồm năm điểm sau.", "P2 Tiểu kết Ch6", exact=True)

# ====================== 2. Bỏ đoạn "ba cách tách quyền" lặp ở 1.1.3, chỉ dẫn sang 2.1 ======================
edit("Đổi lại, RBAC của MongoDB không cấp quyền theo trường.", "Có ba cách tách quyền:", "Mục 2.1 trình bày ba cách tách quyền cho tình huống này.", "P2 1.1.3")
del_para("Chuyển trường nhạy cảm sang collection riêng.", "P2 1.1.3", exact=True, nth=0)
del_para("Cấp quyền trên một view chỉ chiếu các trường không nhạy cảm.", "P2 1.1.3", exact=True)
del_para("Mã hóa trường ở client.", "P2 1.1.3", exact=True, nth=0)
edit("Báo cáo triển khai và kiểm hai cách sau.", "Báo cáo triển khai và kiểm hai cách sau. Cách thứ nhất được so sánh",
     "Báo cáo triển khai và kiểm hai cách: cấp quyền trên khung nhìn (view) chỉ chiếu các trường không nhạy cảm, và mã hóa trường ở client. Cách tách trường sang collection riêng được so sánh", "P2 1.1.3")

# ====================== 3. Câu văn nói, câu thừa, một nguồn số cho RBAC ======================
edit("Mỗi lớp cũng thêm việc cho hệ thống", "Mỗi lớp cũng thêm việc cho hệ thống:", "Mỗi lớp bảo vệ đều phát sinh chi phí xử lý:", "P2 Mở đầu")
edit("Câu đúng với dữ liệu là", "Câu đúng với dữ liệu là: RCBD", "Dữ liệu chỉ cho phép kết luận rằng RCBD", "P2 5.3.3")
edit("Thứ tự trình bày ở đây là thứ tự lập luận", " Thứ tự trình bày ở đây là thứ tự lập luận, không khẳng định trình tự thời gian giữa phát hiện A3 và thiết kế C5.", "", "P2 4.4.3")
edit("RBAC là 4,03435% ở Bảng 4.6",
     "Bảng 4.6 và Bảng 4.7 ước lượng cùng loại thay đổi độ trễ. Hai bảng lấy từ hai tệp tổng hợp khác nhau, với cách gộp và làm tròn nguồn khác nhau một chút, nên lệch ở chữ số thứ ba: RBAC là 4,03435% ở Bảng 4.6 và 4,035% ở Bảng 4.7, làm tròn thành 4,03% và 4,04%.",
     "Bảng 4.6 tính từ tệp summary/benchmark-summary.json, còn Bảng 4.7 lấy từ tệp kiểm định summary/statistical-layer-summary.csv (E1-TK), nên trung vị của RBAC là 4,03% ở Bảng 4.6 và 4,04% ở Bảng 4.7. Phần phân tích sau đây dùng số của Bảng 4.7.", "P2 4.3.2")
edit("Vì vậy các con số", "\"RBAC +4,03%, TLS +3,08%\" của Bảng 4.6", "\"RBAC +4,04%, TLS +3,08%\" của Bảng 4.7", "P2 4.3.3")
# "Một cách giải thích là" lặp: đổi 5/7 chỗ, giữ cách nói dè dặt
edit("W7 không mã hóa gì.", "Một cách giải thích hợp lý là", "Nguyên nhân có thể là", "P2 4.3.3")
edit("R chậm ×153,97", "Một cách giải thích là số document", "Có thể vì số document", "P2 6.1")
edit("Các insert QE xuất hiện trong oplog", "Một cách giải thích là server ghi", "Khả năng là server ghi", "P2 6.3")
edit("p50 của truy vấn bằng gấp khoảng 2,0 lần P", "khoảng gấp khoảng 5,3 lần P. Một cách giải thích là client", "khoảng gấp xấp xỉ 5,3 lần P. Nguyên nhân có thể là client", "P2 6.4")
edit("So với tài liệu. MongoDB nêu mức 2–3 lần", "Số của lab cao hơn nhiều. Một cách giải thích là document của lab nhỏ", "Số đo của thực nghiệm cao hơn nhiều. Có thể vì document trong thực nghiệm nhỏ", "P2 6.4")
# "X, không phải Y" lặp: đổi 11/20 chỗ; giữ những chỗ cần để tránh hiểu sai (CI, ước tính, phạm vi)
edit("Kết quả ở C4 là điểm xuất phát", "trong đó A8 bị chặn nhờ kiểm đầu vào ở ứng dụng, không phải nhờ cấu hình server.", "trong đó A8 được chặn nhờ kiểm đầu vào ở ứng dụng chứ không nhờ cấu hình máy chủ (server).", "P2 Mở đầu")
edit("Cách này chỉ phục vụ thí nghiệm", "Cách này chỉ phục vụ thí nghiệm, không phải mô hình cho môi trường thật.", "Cách này chỉ phục vụ thí nghiệm, không dùng làm mô hình cho môi trường thật.", "P2 2.4")
edit("Theo Bảng 4.6, Authentication thay đổi", "Theo Bảng 4.6, Authentication thay đổi", "Theo Bảng 4.6, xác thực thay đổi", "P2 4.3.1")
edit("Đóng góp chính của C1 là chặn truy cập", "Đóng góp chính của C1 là chặn truy cập không xác thực, không phải thay đổi hiệu năng.", "Đóng góp chính của C1 là chặn truy cập không xác thực; thay đổi hiệu năng của nó nằm trong mức nhiễu.", "P2 4.3.1")
edit("Con số +2,34% là phân tích bổ sung", "là phân tích bổ sung trên dữ liệu cũ, không phải lần chạy lại benchmark.", "là phân tích bổ sung trên dữ liệu cũ; benchmark không được chạy lại.", "P2 5.4.1")
edit("Riêng A8 được đóng nhờ đổi hàm tra cứu", "Riêng A8 được đóng nhờ đổi hàm tra cứu của ứng dụng sang phiên bản có guard, không phải nhờ cấu hình MongoDB.", "Riêng A8 được đóng ở tầng ứng dụng, nhờ đổi hàm tra cứu sang phiên bản có guard.", "P2 5.4.2")
edit("Tổng hai số là chỉ số để so sánh", "Tổng hai số là chỉ số để so sánh các phương án, không phải dung lượng collection trên đĩa.", "Tổng hai số chỉ dùng để so sánh các phương án và không phản ánh dung lượng collection trên đĩa.", "P2 6.4")
edit("Đây là ước tính, không phải số đo.", "Đây là ước tính, không phải số đo.", "Đây là số ước tính, chưa được đo.", "P2 6.4")
edit("riêng A8 được đóng bởi mã ứng dụng", "; riêng A8 được đóng bởi mã ứng dụng, không phải bởi server.", "; riêng A8 được đóng bởi mã ứng dụng.", "P2 Kết luận")
edit("E19 chạy trên máy Ryzen của benchmark gốc, không phải", "không phải máy i7 của E4 và E6, nên", "còn E4 và E6 chạy trên máy i7, nên", "P2 Kết luận")
edit("Ma trận đo 9 kịch bản viết sẵn", "Ma trận đo 9 kịch bản viết sẵn, không phải toàn bộ không gian tấn công.", "Ma trận chỉ đo 9 kịch bản viết sẵn, chưa bao phủ toàn bộ không gian tấn công.", "P2 Kết luận")
edit("Tách phân tích lại khỏi đo lại.", "tính trên dữ liệu cũ, không phải lượt đo mới.", "tính lại trên dữ liệu cũ, không có lượt đo mới.", "P2 Phụ lục B")
edit("Giả thuyết của nhóm là nhiễu từ máy host", "Giả thuyết của nhóm là nhiễu từ máy host, không phải đặc trưng của cấu hình;", "Nhóm tác giả cho rằng các điểm này là nhiễu từ máy host chứ không phản ánh đặc trưng của cấu hình;", "P2 5.3")
# "nhóm" chỉ tác giả -> "nhóm tác giả"
for key, old, new in [
    ("Cột \"Cần giá trị rõ?\" là giả định của nhóm", "giả định của nhóm về", "giả định của nhóm tác giả về"),
    ("Trong phạm vi tìm kiếm của nhóm,", "Trong phạm vi tìm kiếm của nhóm,", "Trong phạm vi tìm kiếm của nhóm tác giả,"),
    ("Để loại trường hợp này, nhóm đối chiếu", "nhóm đối chiếu thông báo lỗi", "nhóm tác giả đối chiếu thông báo lỗi"),
    ("Nhóm đã đối chiếu tên control", "Nhóm đã đối chiếu tên control", "Nhóm tác giả đã đối chiếu tên control"),
    ("trên máy Intel Core i7-14700K theo nhóm thực hiện (E3)", "theo nhóm thực hiện (E3)", "theo thông tin của nhóm tác giả (E3)"),
    ("Nhóm đã chạy kiểm tra riêng", "Nhóm đã chạy kiểm tra riêng", "Nhóm tác giả đã chạy kiểm tra riêng"),
    ("nhóm đã đối chiếu tên này", "nhóm đã đối chiếu tên này", "nhóm tác giả đã đối chiếu tên này"),
    ("ma trận gốc (E3) chạy trên i7-14700K theo nhóm thực hiện", "theo nhóm thực hiện;", "theo thông tin của nhóm tác giả;"),
    ("Cả ba chạy trên máy Intel Core i7-14700K theo nhóm thực hiện", "theo nhóm thực hiện;", "theo thông tin của nhóm tác giả;"),
    ("báo cáo dùng thông tin của nhóm và log server", "thông tin của nhóm và log server", "thông tin của nhóm tác giả và log server"),
    ("Tệp kết quả không ghi tên máy; thông tin theo nhóm thực hiện.", "thông tin theo nhóm thực hiện.", "thông tin theo nhóm tác giả."),
]:
    edit(key, old, new, "P2 nhóm tác giả")
# Authentication (tên lớp) trong văn xuôi -> xác thực
edit("H1. Authentication, RBAC, TLS và CSFLE", "Authentication, RBAC, TLS và CSFLE lần lượt", "Xác thực (authentication), RBAC, TLS và CSFLE lần lượt", "P2 thuật ngữ")
edit("Authentication đóng A1.", "Authentication đóng A1.", "Xác thực đóng A1.", "P2 thuật ngữ", exact=True)
edit("Authentication và các thay đổi của C5 không phân biệt được với 0. C1/C0", "Authentication và các thay đổi của C5", "Xác thực và các thay đổi của C5", "P2 thuật ngữ")
edit("(mục 5.4.1). Authentication và các thay đổi của C5", "Authentication và các thay đổi của C5", "Xác thực và các thay đổi của C5", "P2 thuật ngữ")
# "throughput change" / "throughput loss": tên hai đại lượng
edit("Giá trị âm nghĩa là chậm hơn, tức quy ước dấu ngược", "\"loss\" dùng tỷ số", "\"mức giảm\" dùng tỷ số", "P2 thuật ngữ")
edit("Giá trị âm nghĩa là chậm hơn, tức quy ước dấu ngược", "\"change\" dùng trung bình cộng", "\"thay đổi\" dùng trung bình cộng", "P2 thuật ngữ")
edit("Về chi phí, benchmark gốc gồm", "Về chi phí, benchmark gốc gồm", "Về chi phí, phép đo hiệu năng gốc (benchmark gốc) gồm", "P2 thuật ngữ")
edit("Validator chỉ kiểm hình thức của giá trị.", "Validator chỉ kiểm ", "Bộ kiểm tra lược đồ (validator) chỉ kiểm ", "P2 thuật ngữ")
edit("view chỉ đọc được định nghĩa bằng một aggregation pipeline", "một aggregation pipeline trên", "một chuỗi xử lý tổng hợp (aggregation pipeline) trên", "P2 thuật ngữ")

# ====================== 4. Nhãn lớp tiếng Anh trong các bảng số liệu ======================
LABELS = [("Authentication / access control", "Xác thực / kiểm soát truy cập"), ("C1/C0 Authentication", "C1/C0 Xác thực"),
          ("Least-privilege RBAC", "RBAC tối thiểu quyền"), ("Explicit CSFLE randomized trên ba trường", "CSFLE tường minh (randomized) trên ba trường"),
          ("Explicit CSFLE (randomized)", "CSFLE tường minh (randomized)"), ("Explicit CSFLE", "CSFLE tường minh"),
          ("Encrypt khi update salary", "Mã hóa khi cập nhật salary"), ("Encrypt + insert + fetch + decrypt", "Mã hóa, chèn, đọc lại và giải mã"),
          ("Sign test p", "Kiểm định dấu p")]
LBL_RX = re.compile("|".join(re.escape(k) for k, _ in LABELS))
LBL = dict(LABELS)
global_pass("P2 nhãn bảng", lambda s: [(m.start(), m.end(), LBL[m.group(0)], None) for m in LBL_RX.finditer(s)],
            table_filter=lambda t: "Least-privilege custom role" not in text_of(t) and "requires authentication" not in text_of(t))
# cùng nhãn này trong lời văn (5.4.3, đoạn dẫn Bảng 5.13)
edit("Cột thứ tư chỉ ghi biện pháp làm được", "Explicit CSFLE và tự động giải mã", "CSFLE tường minh (explicit) và tự động giải mã", "P2 thuật ngữ")

# ====================== 5. "lab" -> "môi trường thực nghiệm" ======================
# "lab:" trong lời văn ("của lab:", "trong lab: root") vẫn đổi; "lab:env", "lab:certs" (tên lệnh npm) thì không
LAB_RX = re.compile(r"(?<![\w\-./:])(LAB|Lab|lab)(?![\w\-]|:\w)")
ACT = re.compile(r" (chưa thử|chưa có phép thử|không ghi lại|không đo|chưa đo|không kiểm|không chạy|không tách|chưa chạy)")
def lab_rule(s):
    out = []
    for m in LAB_RX.finditer(s):
        t = m.group(0)
        if t == "LAB": out.append((m.start(), m.end(), "MÔI TRƯỜNG THỰC NGHIỆM", None)); continue
        short = ACT.match(s, m.end()) or s[:m.start()].endswith(("chưa thử trong ", "mạng ", "cấu hình "))
        out.append((m.start(), m.end(), cap("thực nghiệm" if short else "môi trường thực nghiệm", t), None))
    return out
global_pass("P2 lab", lab_rule)

# ====================== 6. Thuật ngữ đổi hẳn sang tiếng Việt (chú tiếng Anh ở lần đầu) ======================
B = r"(?<![\w$./\-_])"
global_pass("P2 throughput", simple_rule(B + r"(?:[Tt]hroughput change|[Tt]hroughput loss|[Tt]hroughput)(?![\w_])", "thông lượng", None,
            special=(("Throughput change", "Thay đổi thông lượng"), ("throughput change", "thay đổi thông lượng"),
                     ("Throughput loss", "Mức giảm thông lượng"), ("throughput loss", "mức giảm thông lượng"))))
global_pass("P2 ciphertext", simple_rule(B + r"[Cc]iphertext(?![\w_])", "bản mã", "ciphertext"), gloss_vi=True)
global_pass("P2 plaintext", simple_rule(B + r"[Pp]laintext(?![\w_])", "bản rõ", "plaintext"), gloss_vi=True)
global_pass("P2 dataset", simple_rule(B + r"[Dd]ataset(?![\w_])", "tập dữ liệu", "dataset"), gloss_vi=True)
global_pass("P2 backup", simple_rule(r"bản sao backup|quản trị backup|dữ liệu/backup|" + B + r"[Bb]ackup(?![\w_/])", "bản sao lưu", "backup",
            special=(("bản sao backup", "bản sao lưu"), ("quản trị backup", "quản trị sao lưu"), ("dữ liệu/backup", "dữ liệu hoặc bản sao lưu"))), gloss_vi=True)
global_pass("P2 metadata", simple_rule(B + r"[Mm]etadata(?![\w_])", "siêu dữ liệu", "metadata"), gloss_vi=True)
global_pass("P2 failover", simple_rule(B + r"[Ff]ailover(?![\w_])", "chuyển đổi dự phòng", "failover"), gloss_vi=True)
global_pass("P2 rollback", simple_rule(B + r"[Rr]ollback(?![\w_])", "hoàn tác", "rollback"), gloss_vi=True)

# ====================== 7. Thuật ngữ giữ tiếng Anh: chú tiếng Việt ở lần dùng đầu ======================
insert_after("chi phí nhất định về độ trễ, thông lượng và độ phức tạp", "độ trễ, thông lượng", " (throughput)", "P2 thuật ngữ")
for key, ctx, term, vi in [
    ("Khi mô hình document đặt các trường đó", "Khi mô hình ", "document", "tài liệu"),
    ("phân quyền mặc định chỉ kiểm soát ở mức collection", "chỉ kiểm soát ở mức ", "collection", "bộ sưu tập"),
    ("Năm cấu hình C0–C4 lần lượt thêm kiểm soát truy cập", "mã hóa trường ở phía ", "client", "máy khách"),
    ("Năm cấu hình C0–C4 lần lượt thêm kiểm soát truy cập", "bộ tấn công và cùng ", "workload", "tải công việc"),
    ("tính năng bảo vệ như auditing", "tính năng bảo vệ như ", "auditing", "ghi nhật ký kiểm toán"),
    ("và chỉ control bổ sung mới đóng được", "và chỉ ", "control", "biện pháp kiểm soát"),
    ("Về injection, Ron và cộng sự", "Về ", "injection", "tấn công chèn mã"),
    ("cùng index và cùng giới hạn tài nguyên", "dữ liệu, cùng ", "index", "chỉ mục"),
    ("Tiêu chí đạt được viết sẵn trong script", "viết sẵn trong ", "script", "tập lệnh"),
    ("tài nguyên nhỏ nhất mà một privilege", "mà một ", "privilege", "đặc quyền"),
    ("Thao tác đọc làm việc trên một snapshot", "trên một ", "snapshot", "bản chụp"),
    ("Mỗi người dùng được gán một hoặc nhiều role", "một hoặc nhiều ", "role", "vai trò hệ thống"),
    ("Lớp này nằm ở phía client: driver mã hóa", "phía client: ", "driver", "trình điều khiển"),
    ("không có bản sao) trong container Docker", "không có bản sao) trong ", "container", "vùng chứa"),
    ("vẫn làm giả, tráo và xóa được dữ liệu trên canary", "dữ liệu trên ", "canary", "bản ghi thử"),
]:
    gloss(key, ctx, term, vi, "P2 thuật ngữ")

# ====================== 8. Hình 3.1 vẽ lại (chữ trong ảnh) ======================
media = "word/media/image_v4_hinh_3_1.png"
assert media in files
files[media] = (ROOT / "hinh_moi/hinh_3_1_kien_truc_lab.png").read_bytes()
log("[P2 Hình 3.1] thay ảnh của chỗ chèn P1 bằng bản vẽ lại (\"3 trường là bản mã\"); cùng kích thước 2348×1502")

# dọn w:ins rỗng sinh ra khi tách w:ins cũ
doc, n_empty = re.subn(r"<w:ins (?:(?!/>)[^>])*></w:ins>", "", doc)
log(f"[dọn] bỏ {n_empty} w:ins rỗng")

# ====================== kiểm tra: số liệu, trích dẫn, mã E không đổi ngoài các chỗ dự kiến ======================
def accepted_text(x):
    x = DEL_EL.sub("", x)
    out = []
    for m in PARA.finditer(x):
        st = (re.search(r'<w:pStyle w:val="([^"]+)"', m.group(0)) or [None, "N"])[1]
        if st.startswith("TOC") or st == "TableofFigures": continue
        out.append(text_of(m.group(0)))
    return "\n".join(out)
A0, A1 = accepted_text(SRC_DOC), accepted_text(doc)
NUM = re.compile(r"\d+(?:[.,]\d+)*")
c0, c1 = collections.Counter(NUM.findall(A0)), collections.Counter(NUM.findall(A1))
diff = {"bớt": dict(c0 - c1), "thêm": dict(c1 - c0)}
log(f"[kiểm] số: {diff}")
# "3", "5": chữ số của "A3", "C5" trong câu bị bỏ ở 4.4.3
assert diff == {"bớt": {"4,03435": 1, "4,035": 1, "4,03": 1, "4.6": 1, "3": 1, "5": 1}, "thêm": {"1": 1, "4.7": 2, "4,04": 1, "2.1": 1}}, diff
CIT = re.compile(r"\[\d+\]")
assert collections.Counter(CIT.findall(A0)) == collections.Counter(CIT.findall(A1)), "trích dẫn đổi"
for w in ("ciphertext", "plaintext", "throughput", "dataset", "metadata", "failover", "rollback"):
    rest = [A1[max(0, m.start() - 40):m.end() + 20] for m in re.finditer(r"(?<![\w$./\-_(])" + w + r"(?![\w_)])", A1, re.I)]
    log(f"[kiểm] còn '{w}' (ngoài chú nghĩa): {len(rest)} {rest[:4]}")
log(f"[kiểm] còn 'lab': {[A1[max(0, m.start() - 30):m.end() + 20] for m in LAB_RX.finditer(A1)][:12]}")

files["word/document.xml"] = doc.encode("utf8")
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for n, data in files.items():
        out.writestr(n, data)
Path(DST).with_suffix(".log.txt").write_text("\n".join(LOG), encoding="utf8")
print("ghi", DST, "| số id tracked đã dùng:", _id[0] - 940000)
