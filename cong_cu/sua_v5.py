"""Bản v5 của báo cáo (rà soát ngày 19/12/2026), áp lên bản v4 mới nhất của nhóm sau khi Word chấp nhận các sửa đổi cũ
(v5_base.docx) và merge_runs.py gộp run (v5_base_m.docx). Không sửa tệp v4.
Mọi thay đổi nội dung là Track Changes, tác giả "Claude", mốc ngày riêng của v5.
Trích dẫn mới viết tạm "[@khóa]"; bước cuối đánh số lại toàn bộ theo thứ tự trích dẫn lần đầu (IEEE), cũng bằng Track Changes.
Chạy:  python -X utf8 cong_cu/sua_v5.py <v5_base_m.docx> <Bao_cao_..._v5.docx>
Sau khi nhóm duyệt bản v5 trong Word, bước bản nộp nằm ở cong_cu/ban_nop_v5.py và cong_cu/xuat_ban_nop.ps1."""
import bisect, collections, html, json, re, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

SRC, DST = sys.argv[1], sys.argv[2]
AUTH, DATE = "Claude", "2026-12-19T15:00:00Z"
_id = [960000]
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
LOG = []
def log(msg): LOG.append(msg); print(msg)

PARA = re.compile(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>|<w:p(?: [^>]*)?/>", re.S)
RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
TR = re.compile(r"<w:tr(?: [^>]*)?>.*?</w:tr>", re.S)
TC = re.compile(r"<w:tc>.*?</w:tc>", re.S)
INS_EL = re.compile(r"<w:ins (?:(?!/>)[^>])*>.*?</w:ins>", re.S)
DEL_EL = re.compile(r"<w:del (?:(?!/>)[^>])*>.*?</w:del>", re.S)
def rpr_of_run(r): return (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
YELLOW = '<w:highlight w:val="yellow"/>'
AFTER_HL = ("<w:u ", "<w:u/", "<w:effect", "<w:bdr", "<w:shd", "<w:fitText", "<w:vertAlign", "<w:rtl", "<w:cs", "<w:em ", "<w:lang", "<w:eastAsianLayout", "<w:specVanish", "<w:oMath")
def rpr_add(rpr, el):
    if not rpr: return f"<w:rPr>{el}</w:rPr>"
    body = rpr[len("<w:rPr>"):-len("</w:rPr>")]
    pos = min([body.find(b) for b in AFTER_HL if body.find(b) >= 0] or [len(body)])
    return f"<w:rPr>{body[:pos]}{el}{body[pos:]}</w:rPr>"
def plain_rpr(rpr):
    rpr = re.sub(r"<w:b/>|<w:bCs/>|<w:i/>|<w:iCs/>|<w:highlight [^>]*/>", "", rpr)
    return "" if rpr == "<w:rPr></w:rPr>" else rpr
def new_runs(s, rpr):
    out = []
    for seg in re.split(r"(\[CẦN BỔ SUNG[^\]]*\])", s):
        if not seg: continue
        r = rpr_add(plain_rpr(rpr), YELLOW) if seg.startswith("[CẦN BỔ SUNG") else rpr
        out.append(f"<w:r>{r}{t_el(seg)}</w:r>")
    return "".join(out)

# ---------- chuẩn hóa (không đổi nội dung) ----------
doc, n1 = re.subn(r"<w:t(?: [^>]*)?>([^<]*)</w:t><w:lastRenderedPageBreak/><w:t(?: [^>]*)?>([^<]*)</w:t>", r'<w:t xml:space="preserve">\1\2</w:t>', doc)
doc, n1b = re.subn(r"<w:lastRenderedPageBreak/>", "", doc)
CHILD = re.compile(r"<w:t(?: [^>]*)?>[^<]*</w:t>|<w:instrText(?: [^>]*)?>[^<]*</w:instrText>|<w:(?:tab|br|cr|noBreakHyphen|softHyphen|fldChar)(?: [^>]*)?/>")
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
SRC_DOC = doc
log(f"[chuẩn bị] gộp {n1} cặp w:t quanh lastRenderedPageBreak, bỏ {n1b} dấu lastRenderedPageBreak; tách {n2[0]} run có nhiều w:t")

def structure():
    ins_iv = [(m.start(), m.end()) for m in INS_EL.finditer(doc)]
    del_iv = [(m.start(), m.end()) for m in DEL_EL.finditer(doc)]
    return dict(ins=ins_iv, dele=del_iv)
def find_iv(ivs, pos):
    i = bisect.bisect_right([a for a, *_ in ivs], pos) - 1
    return ivs[i] if i >= 0 and ivs[i][0] <= pos < ivs[i][1] else None

def rewrite_run(r, pos, ops, S):
    """ops: [(a, b, new)] trên chữ của run (một w:t), tăng dần. Run nằm trong w:ins của v5 thì sửa thẳng."""
    open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0); rpr = rpr_of_run(r)
    tm = T_RE.search(r)
    assert r[len(open_tag) + len(rpr):tm.start()] == "" and r[tm.end():] == "</w:r>", r[:300]
    s = html.unescape(tm.group(1))
    if find_iv(S["ins"], pos):
        out, prev = [], 0
        for a, b, new in ops: out += [s[prev:a], new]; prev = b
        x = "".join(out) + s[prev:]
        return f"{open_tag}{rpr}{t_el(x)}</w:r>" if x else ""
    def plain(x): return f"{open_tag}{rpr}{t_el(x)}</w:r>" if x else ""
    def gone(x): return dele(f"{open_tag}{rpr}{t_el(x, True)}</w:r>") if x else ""
    def added(x): return ins(new_runs(x, rpr)) if x else ""
    out, prev = [], 0
    for a, b, new in ops:
        assert a >= prev
        out += [plain(s[prev:a]), gone(s[a:b]), added(new)]; prev = b
    out.append(plain(s[prev:]))
    return "".join(out)

def all_paras():
    return list(PARA.finditer(doc))
def find_para(key, nth=None, style=None, exact=False, after=None):
    """after: chỉ xét đoạn đứng sau đoạn đầu tiên chứa chuỗi này."""
    start = 0
    if after:
        start = [m for m in PARA.finditer(doc) if after in text_of(m.group(0))][0].end()
    hits = [m for m in PARA.finditer(doc, start)
            if (text_of(m.group(0)).strip() == key if exact else key in text_of(m.group(0)))
            and (style is None or f'<w:pStyle w:val="{style}"/>' in m.group(0))]
    if nth is None and len(hits) != 1: raise SystemExit(f"Khóa đoạn không duy nhất ({len(hits)}): {key!r}")
    m = hits[nth or 0]
    return m.start(), m.end(), m.group(0)

def para_runs(a, b, S):
    out, off = [], 0
    for m in RUN.finditer(doc, a, b):
        if find_iv(S["dele"], m.start()): continue
        ts = T_RE.findall(m.group(0))
        if not ts: continue
        assert len(ts) == 1, m.group(0)[:200]
        s = html.unescape(ts[0])
        out.append((m.start(), m.end(), m.group(0), off, off + len(s)))
        off += len(s)
    return out

def xedit(key, old, new, tag, **kw):
    """Thay old bằng new trong một đoạn, old có thể trải qua nhiều run. Chữ mới lấy định dạng của run chứa đầu old."""
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    runs = para_runs(a, b, S)
    full = "".join(html.unescape(T_RE.search(r).group(1)) for _, _, r, _, _ in runs)
    if full.count(old) != 1: raise SystemExit(f"[{tag}] {old!r} xuất hiện {full.count(old)} lần trong đoạn {full[:80]!r}")
    i = full.index(old); j = i + len(old)
    plan = {}
    if old:
        hit = [k for k, (_, _, _, s0, s1) in enumerate(runs) if s0 < j and s1 > i]
        for n, k in enumerate(hit):
            s0, s1 = runs[k][3], runs[k][4]
            plan[k] = [(max(i, s0) - s0, min(j, s1) - s0, new if n == 0 else "")]
    else:
        k = next((k for k, (_, _, _, s0, s1) in enumerate(runs) if s0 <= i < s1), len(runs) - 1)
        plan[k] = [(i - runs[k][3], i - runs[k][3], new)]
    for k in sorted(plan, reverse=True):
        st, en, r, _, _ = runs[k]
        doc = doc[:st] + rewrite_run(r, st, plan[k], S) + doc[en:]
    log(f"[{tag}] {old[:60]!r} -> {new[:80]!r}")
def _insert(key, after_text, new, tag, **kw):
    """Chèn new ngay sau after_text (chỉ chèn, không xóa)."""
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    runs = para_runs(a, b, S)
    full = "".join(html.unescape(T_RE.search(r).group(1)) for _, _, r, _, _ in runs)
    if full.count(after_text) != 1: raise SystemExit(f"[{tag}] {after_text!r} xuất hiện {full.count(after_text)} lần")
    i = full.index(after_text) + len(after_text)
    k = next((k for k, (_, _, _, s0, s1) in enumerate(runs) if s0 < i <= s1))  # gắn vào run chứa ký tự cuối của after_text
    st, en, r, s0, _ = runs[k]
    doc = doc[:st] + rewrite_run(r, st, [(i - s0, i - s0, new)], S) + doc[en:]
    log(f"[{tag}] chèn sau {after_text[-40:]!r}: {new[:90]!r}")

def append(key, new, tag, **kw):
    """Thêm chữ vào cuối đoạn (định dạng thường của run cuối)."""
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    runs = para_runs(a, b, S)
    rpr = plain_rpr(rpr_of_run(runs[-1][2]))
    pos = b - len("</w:p>")
    assert doc[pos:b] == "</w:p>"
    doc = doc[:pos] + ins(new_runs(new, rpr)) + doc[pos:]
    log(f"[{tag}] thêm cuối đoạn {text_of(p)[:40]!r}: {new[:90]!r}")

def ppr_of(p):
    m = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    return m.group(0) if m else "<w:pPr></w:pPr>"
def ppr_ins(ppr):
    ppr = re.sub(r"<w:sectPr.*?</w:sectPr>", "", ppr, flags=re.S)
    ppr = re.sub(r"<w:pPrChange.*?</w:pPrChange>", "", ppr, flags=re.S)
    ppr = re.sub(r"<w:ins [^>]*/>", "", ppr)  # đoạn đã là đoạn chèn mới (tách hai lần): chỉ giữ một dấu ins
    if "<w:rPr>" in ppr: return ppr.replace("<w:rPr>", "<w:rPr>" + mark("ins"), 1)
    return ppr.replace("</w:pPr>", f"<w:rPr>{mark('ins')}</w:rPr></w:pPr>")
PLAIN = '<w:rPr><w:color w:val="auto"/></w:rPr>'
BOLD = '<w:rPr><w:b/><w:bCs/><w:color w:val="auto"/></w:rPr>'
ITAL = '<w:rPr><w:i/><w:iCs/><w:color w:val="auto"/></w:rPr>'
def new_para(ppr, parts):
    """parts: list of (text, rpr) hoặc str (thường)."""
    parts = [(x, PLAIN) if isinstance(x, str) else x for x in parts]
    return f"<w:p>{ppr_ins(ppr)}" + "".join(ins(new_runs(t, r)) for t, r in parts) + "</w:p>"
def lead(b, rest): return [(b, BOLD), (rest, PLAIN)]
def insert_after_para(key, xml, tag, **kw):
    global doc
    a, b, p = find_para(key, **kw)
    doc = doc[:b] + xml + doc[b:]
    log(f"[{tag}] chèn đoạn sau {text_of(p)[:50]!r}: {text_of(xml)[:70]!r}")
def insert_before_para(key, xml, tag, **kw):
    global doc
    a, b, p = find_para(key, **kw)
    doc = doc[:a] + xml + doc[a:]
    log(f"[{tag}] chèn đoạn trước {text_of(p)[:50]!r}: {text_of(xml)[:70]!r}")
def ppr_from(key, **kw): return ppr_of(find_para(key, **kw)[2])

def replace_para(key, parts, tag, **kw):
    """Xóa toàn bộ chữ của đoạn (tracked) và thay bằng parts; giữ dấu đoạn."""
    global doc
    a, b, p = find_para(key, **kw)
    def conv(m):
        r = re.sub(r"<w:t( [^>]*)?>", r"<w:delText\1>", m.group(0)).replace("</w:t>", "</w:delText>")
        return dele(r)
    body = RUN.sub(conv, p)
    parts = [(x, PLAIN) if isinstance(x, str) else x for x in parts]
    body = body[:-len("</w:p>")] + "".join(ins(new_runs(t, r)) for t, r in parts) + "</w:p>"
    doc = doc[:a] + body + doc[b:]
    log(f"[{tag}] thay nội dung đoạn {text_of(p)[:50]!r}")

def join_next(key, tag, **kw):
    """Xóa dấu đoạn (nối với đoạn sau)."""
    global doc
    a, b, p = find_para(key, **kw)
    pm = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    if pm:
        ppr = pm.group(0)
        ppr2 = ppr.replace("<w:rPr>", "<w:rPr>" + mark("del"), 1) if "<w:rPr>" in ppr else ppr.replace("</w:pPr>", f"<w:rPr>{mark('del')}</w:rPr></w:pPr>")
        p2 = p.replace(ppr, ppr2, 1)
    else:
        p2 = re.sub(r"^(<w:p(?: [^>]*)?>)", lambda m: m.group(1) + f"<w:pPr><w:rPr>{mark('del')}</w:rPr></w:pPr>", p)
    doc = doc[:a] + p2 + doc[b:]
    log(f"[{tag}] nối đoạn {text_of(p)[:50]!r} với đoạn sau")

def split_before(key, at_text, tag, **kw):
    """Tách đoạn trước at_text: chèn một dấu đoạn (tracked)."""
    global doc
    S = structure()
    a, b, p = find_para(key, **kw)
    runs = para_runs(a, b, S)
    full = "".join(html.unescape(T_RE.search(r).group(1)) for _, _, r, _, _ in runs)
    assert full.count(at_text) == 1, at_text
    i = full.index(at_text)
    k = next(k for k, (_, _, _, s0, s1) in enumerate(runs) if s0 <= i < s1)
    st, en, r, s0, _ = runs[k]
    assert not find_iv(S["ins"], st)
    open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0); rpr = rpr_of_run(r)
    s = html.unescape(T_RE.search(r).group(1))
    left, right = s[:i - s0], s[i - s0:]
    lx = f"{open_tag}{rpr}{t_el(left)}</w:r>" if left else ""
    rx = f"{open_tag}{rpr}{t_el(right)}</w:r>"
    m0 = re.match(r"<w:p(?: [^>]*)?>", p).group(0)
    ppr = ppr_of(p)
    inner_before = doc[a + len(m0):st]
    inner_after = doc[en:b - len("</w:p>")]
    if "<w:pPr>" in inner_before:
        inner_before = inner_before.replace(ppr, "", 1)
    first = m0 + ppr_ins(ppr) + inner_before + lx + "</w:p>"
    second = "<w:p>" + ppr + rx + inner_after + "</w:p>"
    doc = doc[:a] + first + second + doc[b:]
    log(f"[{tag}] tách đoạn trước {at_text[:50]!r}")

def find_table(key):
    hits = [m for m in TBL.finditer(doc) if key in text_of(m.group(0))]
    if len(hits) != 1: raise SystemExit(f"Khóa bảng không duy nhất ({len(hits)}): {key!r}")
    return hits[0]
def build_row(template_row, cells):
    open_tag = re.match(r"<w:tr(?: [^>]*)?>", template_row).group(0)
    m = re.search(r"<w:trPr>.*?</w:trPr>", template_row, re.S)
    trpr = m.group(0) if m else "<w:trPr></w:trPr>"
    trpr = trpr.replace("</w:trPr>", mark("ins") + "</w:trPr>")
    tcs = TC.findall(template_row)
    if len(tcs) != len(cells): raise SystemExit(f"Số ô không khớp: {len(tcs)} vs {len(cells)}")
    out = [open_tag, trpr]
    for tc, cell in zip(tcs, cells):
        tcpr = re.search(r"<w:tcPr>.*?</w:tcPr>", tc, re.S).group(0)
        p0 = PARA.search(tc).group(0)
        r0 = RUN.search(tc)
        rpr = rpr_of_run(r0.group(0)) if r0 else ""
        rpr = re.sub(r"<w:b/>|<w:bCs/>", "", rpr)
        out.append(f"<w:tc>{tcpr}{new_para(ppr_of(p0), [(cell, rpr)])}</w:tc>")
    out.append("</w:tr>")
    return "".join(out)
def insert_row(table_key, after_first_cell, cells, tag, template_index=1):
    global doc
    m = find_table(table_key)
    t = m.group(0)
    rows = TR.findall(t)
    target = [r for r in rows if text_of(TC.findall(r)[0]).strip() == after_first_cell]
    if len(target) != 1: raise SystemExit(f"Không thấy hàng {after_first_cell!r}")
    new = build_row(rows[template_index], cells)
    doc = doc[:m.start()] + t.replace(target[0], target[0] + new, 1) + doc[m.end():]
    log(f"[{tag}] chèn hàng {cells[0][:40]!r} sau {after_first_cell[:40]!r}")

# =====================================================================================================
# A. PHẦN ĐẦU: lời cam đoan, khai báo AI, tóm tắt
# =====================================================================================================
TITLE_PPR = ppr_from("LỜI CAM ĐOAN", exact=True)  # lấy trước khi xóa đoạn này; dùng cho tiêu đề TÓM TẮT
BODY_PPR = ppr_from("Trong các hệ thống ứng dụng hiện đại")
def delete_para(key, tag, **kw):
    """Xóa cả đoạn (tracked): mọi run thành w:del, dấu đoạn bị xóa. Đoạn phải chưa có sửa đổi nào."""
    global doc
    a, b, p = find_para(key, **kw)
    assert "<w:ins " not in p and "<w:del " not in p, p[:200]
    def conv(m):
        if not T_RE.search(m.group(0)): return m.group(0)
        return dele(re.sub(r"<w:t( [^>]*)?>", r"<w:delText\1>", m.group(0)).replace("</w:t>", "</w:delText>"))
    p2 = RUN.sub(conv, p)
    ppr = ppr_of(p)
    if ppr == "<w:pPr></w:pPr>":
        p2 = re.sub(r"^(<w:p(?: [^>]*)?>)", lambda m: m.group(1) + f"<w:pPr><w:rPr>{mark('del')}</w:rPr></w:pPr>", p2)
    else:
        ppr2 = ppr.replace("<w:rPr>", "<w:rPr>" + mark("del"), 1) if "<w:rPr>" in ppr else ppr.replace("</w:pPr>", f"<w:rPr>{mark('del')}</w:rPr></w:pPr>")
        p2 = p2.replace(ppr, ppr2, 1)
    doc = doc[:a] + p2 + doc[b:]
    log(f"[{tag}] xóa đoạn {text_of(p)[:60]!r}")
# Bản giao lúc 16:34 có bản nháp hai mục này; khi duyệt trong Word (bản lưu 19:59), nhóm bỏ mục Lời cam đoan và mục
# Khai báo AI (đề cương CNTT004 không yêu cầu hai mục này). Script ghi lại trạng thái sau khi nhóm duyệt.
delete_para("LỜI CAM ĐOAN", "A bỏ lời cam đoan", exact=True)
delete_para("[CẦN BỔ SUNG: nội dung lời cam đoan", "A bỏ lời cam đoan")
delete_para("Khai báo sử dụng công cụ trí tuệ nhân tạo", "A bỏ khai báo AI", exact=True)
delete_para("[CẦN BỔ SUNG: xác nhận quy định của Khoa", "A bỏ khai báo AI")
ABSTRACT = (
    "Báo cáo đánh giá bằng thực nghiệm việc bảo vệ dữ liệu cá nhân nhúng trong document của MongoDB Community 8.0.13, trên SecureHR, "
    "một cơ sở dữ liệu nhân sự giả lập gồm 10.000 hồ sơ. Sáu cấu hình C0–C5 lần lượt thêm xác thực, phân quyền tối thiểu, TLS, "
    "mã hóa cấp trường phía client (CSFLE) và một nhóm biện pháp bổ sung gồm view, $jsonSchema, tắt JavaScript phía server và kiểm đầu vào ở ứng dụng. "
    "Trong ma trận 9 kịch bản tấn công, số tấn công bị chặn tăng 0, 1, 2, 3, 6, 9 từ C0 đến C5; C4 đạt 15/15 và C5 đạt 22/22 ca kiểm thử chính sách. "
    "Cách chấm của bộ kiểm thử được sửa để chỉ tính đạt khi lỗi trả về đúng là lỗi mà biện pháp kiểm soát nhắm tới, và kết quả không đổi khi kiểm lại. "
    "Thực nghiệm cũng cho thấy một kiểm thử phân quyền theo collection có thể đạt trong khi lương nhúng trong document vẫn đọc được, "
    "và hai tài khoản còn quyền ghi ở C5 vẫn làm giả, tráo được bản mã trên dữ liệu thử. Về chi phí, benchmark 800 lượt với thứ tự cấu hình cố định "
    "được kiểm định thống kê, rồi đo lại bằng thiết kế khối ngẫu nhiên đầy đủ 20 khối. CSFLE là lớp duy nhất có chi phí độ trễ có ý nghĩa ở từng workload "
    "sau hiệu chỉnh Holm. TLS làm trung vị độ trễ tăng khoảng 3–4% ở cả hai thí nghiệm nhưng không workload nào có ý nghĩa sau hiệu chỉnh. "
    "Ước lượng của RBAC giảm từ +4,04% xuống +0,76%, với khoảng tin cậy chứa 0, khi đổi cùng lúc thứ tự chạy, máy đo, chỉ số và tập workload. "
    "Với xác thực và các thay đổi của C5, khoảng tin cậy của chênh lệch chứa 0; điều này không có nghĩa chi phí bằng 0. Phần mở rộng so sánh bốn chế độ mã hóa trường, "
    "quản lý khóa, replica set và Queryable Encryption. Báo cáo đề xuất, chưa triển khai, một thiết kế nhiều lớp để bảo đảm toàn vẹn bản mã. "
    "Các kết quả giới hạn ở dữ liệu giả lập, một mongod standalone và các kịch bản đã chọn.")
insert_before_para("BẢNG PHÂN CÔNG NHIỆM VỤ",
    new_para(TITLE_PPR, [("TÓM TẮT", BOLD)]) + new_para(BODY_PPR, [ABSTRACT]) +
    new_para(BODY_PPR, lead("Từ khóa:", " MongoDB; bảo mật cơ sở dữ liệu; RBAC; TLS; mã hóa cấp trường phía client (CSFLE); Queryable Encryption; thiết kế khối ngẫu nhiên; đánh giá hiệu năng.")),
    "A tóm tắt", exact=True)

# =====================================================================================================
# B. LỜI MỞ ĐẦU
# =====================================================================================================
xedit("Kết quả ở C4 là điểm xuất phát", "C5 vẫn còn những rủi ro được nêu rõ.",
      "C5 vẫn còn những rủi ro được nêu rõ ở mục 5.4.3; mục 5.5 đề xuất, chưa triển khai, một thiết kế bảo đảm toàn vẹn bản mã cho nhóm rủi ro này.", "B mở đầu")
xedit("Về chi phí, phép đo hiệu năng gốc", "để xem ước lượng nào còn đứng vững", "để kiểm tra ước lượng nào vẫn giữ được khi thứ tự chạy được ngẫu nhiên hóa", "B mở đầu")
_insert("Chương 5 trình bày cấu hình C5 và phép đo lại", "với thứ tự chạy ngẫu nhiên", ", rồi đề xuất cách bảo đảm toàn vẹn bản mã", "B mở đầu")
xedit("Các số thực nghiệm trong báo cáo truy về tệp kết quả", "cho biết số nào đến từ lượt chạy nào", "ghi nguồn gốc của từng số liệu: lượt chạy, ngày, máy đo và tệp kết quả", "B mở đầu")

# =====================================================================================================
# C. CHƯƠNG 1
# =====================================================================================================
xedit("Mỗi lớp làm độ trễ và thông lượng thay đổi bao nhiêu", "độ trễ và thông lượng thay đổi", "độ trễ, thông lượng và mức dùng CPU, RAM thay đổi", "C1 RQ2")
xedit("ngẫu nhiên hóa thứ tự chạy?", "còn đứng được khi đã kiểm định và", "vẫn giữ được khi đã kiểm định thống kê và", "C1 RQ2")
append("Benchmark 800 lượt; kiểm định thống kê; thiết kế khối ngẫu nhiên (RCBD)", "; đo CPU, RAM bằng bộ đếm cgroup (E19)", "C1 RQ2")
xedit("H1. Xác thực (authentication), RBAC, TLS và CSFLE", "mới đóng được", "mới ngăn được", "C1 H1")
_insert("CryptDB [16] xử lý truy vấn", "nhờ các lớp mã hóa bảo toàn tính chất.",
        " Almarwani và cộng sự [@almarwani] mở rộng cách điều chỉnh các lớp mã hóa này cho truy vấn trên MongoDB, thêm bước dựng lại lớp ngoài sau khi truy vấn, và đánh giá trên triển khai MongoDB cục bộ và trên cloud.", "C1 1.3.2")
_insert("CryptDB [16] xử lý truy vấn", "Queryable Encryption của MongoDB thuộc hướng này [19].",
        " Gui, Paterson và Tang [@gui] phân tích độc lập bản QE ra mắt năm 2022 và chỉ ra rằng một số log mà QE cần để hoạt động, đọc được bởi kẻ chụp được trạng thái server, "
        "chứa thông tin thống kê về truy vấn và dữ liệu; tấn công suy luận của nhóm tác giả khôi phục được cả truy vấn lẫn dữ liệu khi có một tập dữ liệu phụ trợ có phân bố tương tự.", "C1 1.3.2")
_insert("YCSB [22] chuẩn hóa workload", "YCSB [22] chuẩn hóa workload nhưng không xét cấu hình bảo mật.",
        " Shastri và cộng sự [@shastri] chuyển các yêu cầu của GDPR thành tính năng hệ thống, sửa Redis, PostgreSQL và một hệ thương mại cho tuân thủ, rồi đo bằng bộ GDPRbench: "
        "các hệ sau khi sửa có hiệu năng kém trên workload GDPR và giảm thêm khi dữ liệu cá nhân tăng. Công trình này không xét MongoDB và không tách chi phí theo từng cơ chế bảo mật. "
        "Mailewa và cộng sự [@mailewa] triển khai xác thực, phân quyền và mã hóa cho một khung phân tích dữ liệu dùng MongoDB Community và Linux Containers; "
        "phần tóm tắt nêu kết quả về mức hiệu quả của các cơ chế này, không nêu phép đo chi phí hiệu năng theo từng lớp hay kiểm định thống kê.", "C1 1.3.3")
insert_row("Kamara và Moataz, 2023", "Kamara và Moataz, 2023 [19]",
           ["Gui và cộng sự, 2023 [@gui]", "Tấn công suy luận trên QE của MongoDB", "Phân tích bản triển khai; tấn công qua log", "Không", "Bản QE năm 2022"], "C1 Bảng 1.3")
insert_row("Kamara và Moataz, 2023", "Gui và cộng sự, 2023 [@gui]",
           ["Shastri và cộng sự, 2020 [@shastri]", "Chi phí tuân thủ GDPR của hệ CSDL", "GDPRbench trên Redis, PostgreSQL và một hệ thương mại", "Có", "Không"], "C1 Bảng 1.3")
replace_para("Các công trình ở mục 1.3 được tìm trên", [
    "Các công trình ở mục 1.3 đến từ hai nguồn. Nguồn thứ nhất là danh mục tài liệu tập hợp khi soạn các bản trước của báo cáo; "
    "quá trình tập hợp danh mục này không được ghi lại thành một quy trình tìm kiếm có hệ thống (cơ sở dữ liệu, từ khóa, tiêu chí chọn), "
    "nên không thể coi đây là một tổng quan có hệ thống. Khi rà soát bản v4 và v5, thông tin xuất bản của từng mục được đối chiếu với DOI hoặc trang gốc. "
    "Nguồn thứ hai là một đợt tìm kiếm bổ sung khi rà soát bản v5, ngày 19/12/2026, trên OpenAlex, giới hạn công trình công bố từ năm 2015, "
    "lấy 25 kết quả đầu theo độ liên quan cho mỗi truy vấn. Bảy truy vấn là \"MongoDB client-side field level encryption performance\", "
    "\"MongoDB queryable encryption\", \"MongoDB security role-based access control TLS encryption performance evaluation\", "
    "\"NoSQL database security configuration performance overhead\", \"MongoDB encryption at rest overhead benchmark\", "
    "\"document database field-level encryption evaluation\" và \"MongoDB access control vulnerability misconfiguration\". "
    "Công trình được giữ lại khi đã qua bình duyệt và có đánh giá thực nghiệm hoặc phân tích bảo mật liên quan tới MongoDB, cơ sở dữ liệu document "
    "hoặc chi phí của cơ chế bảo mật trong hệ quản trị cơ sở dữ liệu; công trình chỉ hướng dẫn cấu hình, không có đánh giá, bị loại. "
    "Việc sàng lọc dựa trên tiêu đề và tóm tắt. Đợt này bổ sung bốn công trình [@almarwani], [@gui], [@shastri], [@mailewa]. "
    "Tài liệu kỹ thuật về cơ chế của MongoDB lấy từ MongoDB Database Manual bản 8.0."], "C1 1.3.4")
xedit("chưa có công trình bình duyệt giai đoạn 2018–2025 đo chi phí", "Trong phạm vi tìm kiếm của nhóm tác giả, chưa có công trình bình duyệt giai đoạn 2018–2025 đo",
      "Trong phạm vi hai nguồn trên, nhóm tác giả chưa thấy công trình bình duyệt nào đo", "C1 1.3.4")
_insert("đo chi phí của TLS, CSFLE hoặc Queryable Encryption", "lược đồ an toàn đến đâu trên lý thuyết", " và trước tấn công suy luận", "C1 1.3.4")
xedit("ghiên cứu đi theo bốn bước:", "bốn bước", "năm bước", "C1 1.4.2")
xedit("Sửa và kiểm lại. Các điểm C4 chưa chặn được", "trên máy thứ hai (Chương 5).",
      "trên máy thứ hai. Rủi ro còn lại sau C5 dẫn tới đề xuất bảo đảm toàn vẹn bản mã, chưa triển khai (Chương 5).", "C1 1.4.2")
insert_after_para("Sửa và kiểm lại. Các điểm C4 chưa chặn được",
    new_para(ppr_from("Phân tích nguy cơ. Từ đặc điểm"), lead("Mở rộng.", " Đo đánh đổi giữa truy vấn, lưu trữ và rò rỉ của bốn chế độ mã hóa trường, thử quản lý khóa, replica set và Queryable Encryption (Chương 6).")),
    "C1 1.4.2")
xedit("Đóng góp nằm ở bốn điểm:", "bốn điểm", "sáu điểm", "C1 1.4.3")
xedit("Chi phí có kiểm định. Hai thí nghiệm", "con số chi phí nào đứng vững và con số chi phí nào thay đổi",
      "ước lượng chi phí nào vẫn giữ được khi ngẫu nhiên hóa thứ tự chạy và ước lượng nào thay đổi", "C1 1.4.3")
CONTRIB_PPR = ppr_from("Số đo về chế độ mã hóa. Báo cáo định lượng")
insert_after_para("Số đo về chế độ mã hóa. Báo cáo định lượng",
    new_para(CONTRIB_PPR, lead("Phát hiện giới hạn của chính các kiểm thử ban đầu.",
        " Phép thử quyền ghi cho thấy C5 ban đầu vẫn cho hr_staff làm giả và tráo bản mã dù đạt 22/22 ca kiểm thử. Cách chấm cũ của script kiểm thử tính mọi lỗi là đạt; "
        "cách chấm được sửa và kiểm lại trên kết quả đã lưu và một lượt chạy mới (E21).")) +
    new_para(CONTRIB_PPR, lead("Đề xuất cải tiến và phạm vi đã kiểm chứng.",
        " Từ khóa encrypt của $jsonSchema được đo bằng thực nghiệm (E20). Thiết kế bảo đảm toàn vẹn bản mã nhiều lớp ở mục 5.5 là đề xuất, chưa triển khai.")),
    "C1 1.4.3")

# =====================================================================================================
# D. CHƯƠNG 2
# =====================================================================================================
append("Nguyên tử và transaction. Thao tác ghi trên một document luôn nguyên tử",
       " Ngay cả trên replica set, transaction tự nó không thay cho khóa ngoại: nó chỉ bảo đảm các thao tác bên trong cùng thành công hoặc cùng bị hủy. "
       "Nếu một thao tác ghi bên ngoài transaction đã sửa document mà một thao tác trong transaction sau đó định sửa, transaction bị hủy do xung đột ghi, "
       "và ứng dụng phải hủy rồi chạy lại transaction khi gặp lỗi [@txprod]. Việc kiểm một giá trị tham chiếu có tồn tại hay không vẫn do ứng dụng viết (mục 2.5).", "D 2.2.3")
_insert("Write concern quy định bao nhiêu thành viên", "thay đổi vào oplog cục bộ",
        "; khi không chỉ định j, thay đổi đó còn được ghi vào journal trên đĩa nếu tham số writeConcernMajorityJournalDefault giữ giá trị mặc định true", "D 2.2.3")
xedit("Về bảo mật, hai thiết lập này phục vụ mục tiêu", "không biến mất khi primary gặp sự cố.",
      "không bị hoàn tác khi primary gặp sự cố, theo tài liệu [39]; báo cáo chưa thử chuyển đổi dự phòng để kiểm điều này.", "D 2.2.3")
append("An toàn thông tin có ba mục tiêu: bí mật, toàn vẹn và sẵn sàng",
       " Báo cáo kiểm chủ yếu tính bí mật và một phần tính toàn vẹn; tính sẵn sàng chỉ được đánh giá một phần qua trạng thái và chi phí của replica set. "
       "Vì vậy không cấu hình nào trong báo cáo được coi là đáp ứng đầy đủ ba mục tiêu CIA.", "D 2.3.1")
xedit("Mỗi người dùng được gán một hoặc nhiều vai trò hệ thống", "Ba đặc điểm sau", "Bốn đặc điểm sau", "D 2.3.3")
insert_after_para("Đơn vị nhỏ nhất là collection hoặc view, như đã nêu ở mục 2.1.",
    new_para(ppr_from("Quyền chỉ cộng thêm. Một role"), lead("Vai trò quản trị có thể tự nâng quyền.",
        " Theo tài liệu [44], role userAdmin cho phép cấp bất kỳ quyền nào cho bất kỳ người dùng nào, kể cả chính mình, còn dbAdmin có collMod và bypassDocumentValidation. "
        "Role system_admin của môi trường thực nghiệm gồm userAdmin, dbAdmin và readWrite trên secure_hr_db (init-rbac.js), nên có thể tự cấp cho mình mọi quyền trên database đó; "
        "root có toàn quyền trên server. Báo cáo giả định hai tài khoản này được tin cậy và không đưa chúng vào phép thử tấn công; "
        "rủi ro tương ứng được liệt kê ở Bảng PL.3 và chưa được thử.")),
    "D 2.3.3", exact=True)
xedit("chỉ kiểm  Nó không biết giá trị nhị phân", "chỉ kiểm  Nó không biết giá trị nhị phân có phải ciphertext hợp lệ hay không.",
      "chỉ kiểm hình thức của giá trị.", "D 2.4.2")
append("Bằng bsonType, validator chỉ kiểm kiểu; bằng encrypt",
       " Vì vậy một giá trị mang nhãn subtype 6 chưa chắc là bản mã hợp lệ, và một bản mã hợp lệ chưa chắc nằm đúng document, đúng trường: "
       "mã hóa giữ bí mật của giá trị nhưng không bảo đảm toàn vẹn nghiệp vụ. Mục 5.4.3 đo giới hạn này và mục 5.5 đề xuất cách bổ sung.", "D 2.4.2")
append("Xóa DEK là một cách xóa dữ liệu.",
       " Hiệu quả xóa còn phụ thuộc ba điều kiện: DEK phải bị xóa ở mọi nơi còn giữ, gồm key vault, các bản sao lưu của key vault và bộ nhớ đệm của tiến trình ứng dụng; "
       "bản rõ đã ra khỏi cơ sở dữ liệu, như tệp xuất hoặc log, không bị xóa theo; và việc xóa không có hiệu lực tức thời với tiến trình còn giữ DEK trong cache (mục 6.2).", "D 2.4.3")
_insert("Toàn vẹn thực thể và toàn vẹn tham chiếu.", "trong cùng một transaction trên replica set [34]",
        " (transaction một mình chưa đủ, xem mục 2.2.3)", "D 2.5")
xedit("Các cơ chế của MongoDB đóng những mối đe dọa khác nhau", "đóng những mối đe dọa", "nhắm tới những mối đe dọa", "D 2.7")

# =====================================================================================================
# E. CHƯƠNG 3
# =====================================================================================================
xedit("Mỗi lượt thí nghiệm được gán một mã, từ E1 đến E20.", "từ E1 đến E20", "từ E1 đến E22", "E 3.4")
xedit("Mỗi lượt thí nghiệm được gán một mã", "để người đọc biết số nào đến từ lượt nào", "để truy được nguồn gốc của từng số liệu", "E 3.4")
xedit("Script tính PASS khi thao tác báo lỗi, bất kể lỗi gì", "Script tính PASS khi thao tác báo lỗi",
      "Bản script dùng cho các lượt E1-SEC, E1-SEC', E3, E7, E9 và E11 tính PASS khi thao tác báo lỗi", "E 3.4.1")
SEC_PPR = ppr_from("Các thông báo này phù hợp với control mà từng ca nhắm tới.")
insert_after_para("Các thông báo này phù hợp với control mà từng ca nhắm tới.",
    new_para(BODY_PPR, lead("Sửa cách chấm (bản v5).",
        " Script kiểm thử và script ma trận tấn công được sửa để một ca từ chối chỉ đạt (PASS, hoặc BLOCKED trong ma trận) khi lỗi trả về đúng là lỗi mà control nhắm tới: "
        "code 13 kèm \"requires authentication\" cho truy cập không xác thực, code 18 cho sai mật khẩu, code 13 kèm \"not authorized\" cho phân quyền, "
        "code 121 cho $jsonSchema, thông báo không có bộ máy JavaScript cho $where, và lỗi InputValidationError của hàm kiểm đầu vào (scripts/security/lib/outcome-classifier.mjs). "
        "Lỗi kết nối, hết thời gian chờ và mọi lỗi khác được ghi là ERROR, không tính là đạt. Trước khi chấm, script kiểm mọi tài khoản đăng nhập được (preflight). "
        "SEC10 chỉ đạt khi kết nối TLS hợp lệ thành công cả trước và sau phép thử, kết nối không TLS bị server đóng chứ không bị từ chối hay hết thời gian chờ, "
        "và log của mongod ghi SSLHandshakeFailed.")) +
    new_para(BODY_PPR, lead("Kiểm lại kết quả đã có (E21-R) và chạy lại (E21).",
        " Áp quy tắc mới lên thông báo lỗi và log đã lưu của các lượt trước, không đo thêm (E21-R), cho kết quả không đổi: E1-SEC' 15/15, E7 và E9 22/22, "
        "21 ô bị chặn của ma trận E3 và 9/9 ô của E11 đều khớp lỗi mà control nhắm tới. Lượt E1-SEC ngày 22/08/2026 chỉ còn bảng tổng hợp nên không phân tích lại được. "
        "Lượt chạy lại E21 ngày 19/12/2026, từ 07:56 đến 07:59 UTC trên máy Ryzen 5 5500U, với script đã sửa, cho C4 đạt 15/15 và C5 đạt 22/22, không có FAIL hay ERROR; "
        "ma trận C0–C5 chặn lần lượt 0, 1, 2, 3, 6, 9 tấn công, không có ERROR. Kết quả lưu ở benchmark/extension/e21/. "
        "Các số liệu SEC và ma trận ở Chương 4 và 5 vì vậy được giữ nguyên.")),
    "E 3.4.1", exact=True)
xedit("SEC01–SEC15 chỉ chạy trên C4. Ma trận tấn công chạy", "mối đe dọa được đóng ở bước nào", "mối đe dọa bị chặn từ cấu hình nào", "E 3.4.2")
append("CPU và RAM. Script gọi docker stats", " Mục 5.4.4 đo lại CPU và RAM bằng bộ đếm cgroup (E19).", "E 3.4.4")

# =====================================================================================================
# F. CHƯƠNG 4
# =====================================================================================================
append("Ma trận tấn công không cùng đợt và không cùng máy với benchmark gốc.",
       " Cách chấm kết quả SEC và ma trận được kiểm lại ở mục 3.4.1 (E21-R, E21).", "F 4")
xedit("Theo Bảng 4.6, xác thực thay đổi rất nhỏ", "nằm trong mức nhiễu do cache, JIT, lập lịch và trạng thái hệ thống.",
      "nằm trong mức nhiễu đo: CI95 của trung vị là [−1,4; 0,6]% và chứa 0, trong khi MDE trung vị là 6,4% (Bảng 4.7). "
      "Cache, JIT, lập lịch và trạng thái hệ thống là các nguồn nhiễu có thể có; thí nghiệm không đo riêng từng nguồn.", "F 4.3.1")
xedit("Theo Bảng 4.6, xác thực thay đổi rất nhỏ", "thay đổi hiệu năng của nó nằm trong mức nhiễu.",
      "thí nghiệm không phát hiện được chi phí hiệu năng của nó, điều này không chứng minh chi phí bằng 0.", "F 4.3.1")
append("Số liệu CPU và RAM từ Docker stats chỉ được dùng làm chỉ báo phụ", " Mục 5.4.4 đo lại CPU và RAM bằng bộ đếm cgroup (E19).", "F 4.2")
join_next("Thứ ba, chi phí RBAC có cùng hướng ở 16/16 tổ hợp", "F 4.3.3")
join_next("Muốn phát hiện g ≈ 0,37 với công suất 80%", "F 4.3.3")
xedit("Mỗi ca SEC chỉ kiểm đúng một điều kiện, nên 15/15 PASS", "mỗi lớp đóng được mối đe dọa nào", "mỗi lớp chặn được mối đe dọa nào", "F 4.1")
xedit("SEC01–SEC15 cho biết chính sách của C4 hoạt động", "lớp nào đóng mối đe dọa nào", "lớp nào chặn mối đe dọa nào", "F 4.4.1")
append("Một tấn công được ghi là thành công khi đạt mục tiêu theo tiêu chí đó.",
       " Mục 3.4.1 trình bày cách chấm đã sửa; khi kiểm lại theo cách chấm đó, kết quả của ma trận không đổi (E21-R, E21).", "F 4.4.1")
xedit("Xác thực đóng A1.", "đóng", "chặn", "F 4.4.1", exact=True)
xedit("RBAC theo nguyên tắc quyền tối thiểu đóng A2.", "đóng", "chặn", "F 4.4.1", exact=True)
xedit("TLS đóng A4.", "đóng", "chặn", "F 4.4.1", exact=True)
xedit("CSFLE đóng đồng thời A3, A5 và A6.", "đóng", "chặn", "F 4.4.1", exact=True)
for k in ["Về RQ1, ở phần C0–C4,", "Trong ma trận, C4 chặn 6/9 tấn công", "Ba tấn công còn lại (A7–A9) đi qua", "Ma trận cũng làm lộ giới hạn của phân quyền theo collection: ở C2–C3"]:
    join_next(k, "F Tiểu kết RQ1")
xedit("Trong ma trận, C4 chặn 6/9 tấn công", "với mỗi lớp đóng đúng nhóm", "với mỗi lớp chặn đúng nhóm", "F Tiểu kết")
xedit("Đối chiếu với H1: kết quả ủng hộ vế thứ nhất", "lần lượt đóng A1", "lần lượt chặn A1", "F Tiểu kết")
xedit("Đối chiếu với H1: kết quả ủng hộ vế thứ nhất", "chỉ control bổ sung mới đóng được", "chỉ biện pháp kiểm soát bổ sung mới ngăn được", "F Tiểu kết")
xedit("Về RQ2, với dữ liệu gốc, xác thực không tạo chi phí", "xác thực không tạo chi phí vượt nhiễu đo.",
      "thí nghiệm không phát hiện chi phí của xác thực vượt nhiễu đo (CI95 chứa 0, MDE 6,4%); điều này không có nghĩa là chi phí bằng 0.", "F Tiểu kết")

# =====================================================================================================
# G. CHƯƠNG 5
# =====================================================================================================
xedit("Chương 4 kết thúc với hai vấn đề C4 chưa giải quyết.", "nhắm vào bốn điểm đó", "nhắm vào bốn tấn công đó (A3, A7, A8, A9)", "G 5")
xedit("Chương 4 kết thúc với hai vấn đề C4 chưa giải quyết.", "ước lượng còn đứng được khi", "ước lượng nào vẫn giữ được khi", "G 5")
append("Chương 4 kết thúc với hai vấn đề C4 chưa giải quyết.", " Mục 5.5 đề xuất, chưa triển khai, cách bảo đảm toàn vẹn bản mã cho các rủi ro còn lại.", "G 5")
insert_after_para("Phân tích lại dữ liệu benchmark gốc trên 8 workload chung với RCBD",
    new_para(ppr_from("Phép thử quyền ghi của hai tài khoản còn quyền ghi (E15)"),
             ["Kiểm lại cách chấm SEC và ma trận (E21-R, E21) và bản quét giải mã với mongodb-client-encryption 7.2.1 và 7.2.2 (E22), ngày 19/12/2026 trên máy AMD Ryzen 5 5500U."]),
    "G 5")
xedit("Thiết kế C5, lý do chọn view và cái giá về nghiệp vụ", "cái giá về nghiệp vụ", "tác động đến nghiệp vụ", "G 5.1", style="Heading2")
xedit("Cái giá về nghiệp vụ khi bỏ quyền ghi của hr_staff", "Cái giá về nghiệp vụ", "Tác động đến nghiệp vụ", "G 5.1.3", style="Heading3")
xedit("So với C4, C5 đóng thêm A7, A8 và A9.", "C5 đóng thêm", "C5 chặn thêm", "G 5.2.2")
xedit("Tổng hợp 5.2. Sau khi bỏ quyền ghi của hr_staff", "C5 đóng được A3", "C5 chặn được A3", "G 5.2")
split_before("Mức tuyệt đối khác giữa hai thí nghiệm.", "Tổng C4/C0 có trung vị", "G 5.3.3")
split_before("Mức tuyệt đối khác giữa hai thí nghiệm.", "Mức nền lớn làm loãng tỷ lệ phần trăm", "G 5.3.3")
P533 = "Ở W1 của RCBD, p50 của C3 hơn C2 khoảng 22 µs"
xedit(P533, "Mức nền lớn làm loãng tỷ lệ phần trăm: cùng", "Hiệu ứng mức nền: cùng", "G 5.3.3")
xedit(P533, "Pha loãng không giải thích được", "Hiệu ứng mức nền không giải thích được", "G 5.3.3")
xedit(P533, "nếu chỉ có pha loãng,", "nếu chỉ có hiệu ứng này,", "G 5.3.3")
xedit("Số tấn công bị chặn tăng đơn điệu 0 → 1 → 2 → 3 → 6 → 9", "Bước C4 → C5 đóng thêm", "Bước C4 → C5 chặn thêm", "G 5.4.2")
xedit("Số tấn công bị chặn tăng đơn điệu 0 → 1 → 2 → 3 → 6 → 9", "Riêng A8 được đóng ở tầng ứng dụng", "Riêng A8 được chặn ở tầng ứng dụng", "G 5.4.2")
xedit("Số tấn công bị chặn tăng đơn điệu 0 → 1 → 2 → 3 → 6 → 9", "không chứng minh C5 an toàn.", "không chứng minh C5 an toàn tuyệt đối.", "G 5.4.2")
xedit("Bỏ quyền ghi của hr_staff chỉ đóng đường ghi", "chỉ đóng đường ghi", "chỉ chặn đường ghi", "G 5.4.3")
xedit("không phân biệt subtype (WPM1)", "Toán tử biểu thức $subtype chỉ có từ 8.3, nhưng không cần cho việc này.",
      "Toán tử biểu thức $subtype chỉ có từ phiên bản 8.3 [@subtype], nên không dùng được trên 8.0.13; nó cũng không cần cho việc này.", "G 5.4.3")
xedit("$merge (WPM4). Phép thử dùng đúng các quyền ghi", "nên kết quả chỉ giới hạn ở 2/2 canary của mỗi vai trò.",
      "nên phép thử được giới hạn ở 2 canary cho mỗi vai trò.", "G 5.4.3")
xedit("Lỗ hổng ghi BinData không phải subtype 6 được đóng ở server.", "được đóng ở server", "được chặn ở server", "G 5.4.3")
append("Như vậy, từ khóa encrypt nâng validator từ kiểm kiểu",
       " Validator dùng encrypt chưa được đưa vào cấu hình C5: C5 vẫn khai báo bsonType: \"binData\", và các kết quả SEC, ma trận và RCBD của C5 đều đo với validator này. "
       "E20 là phép đánh giá một cải tiến; việc áp dụng nó vào C5 mới là khuyến nghị.", "G 5.4.3")
xedit("Hành vi này khớp với CVE-2026-106434", "(CWE-354, CVSS 4.0 là 5,3)", "(CWE-354; hồ sơ CNA ghi CVSS 4.0 là 5,3 và CVSS 3.1 là 4,3)", "G 5.4.3")
_insert("Hành vi này khớp với CVE-2026-106434", "đến trước 1.20.5 [64].",
        " E16 là bằng chứng thực nghiệm về hành vi; việc gắn hành vi này với CVE dựa trên đối chiếu với mô tả trong hồ sơ CVE.", "G 5.4.3")
xedit("Hành vi này khớp với CVE-2026-106434", "ảnh hưởng từ 1.1.0 đến trước 1.20.5.",
      "ảnh hưởng từ 1.1.0 (theo hồ sơ CNA; cấu hình CPE của NVD ghi từ 1.5.0) đến trước 1.20.5.", "G 5.4.3")
_insert("Môi trường thực nghiệm dùng mongodb-client-encryption 7.2.1 (libmongocrypt 1.20.1). Bản vá", "đóng gói trong mongodb-client-encryption 7.2.2 [66].",
        " Ngoài hai CVE trên, các bản 1.20.2 đến 1.20.5 của libmongocrypt còn vá bốn lỗ hổng khác ảnh hưởng tới bản 1.20.1 [@lmcrel]: "
        "CVE-2026-84962 (giả mạo yêu cầu KMS qua chèn CRLF trong định danh khóa GCP, vá ở 1.20.2), "
        "CVE-2026-81523 (chèn dấu chấm hoặc ký tự NUL vào chuỗi namespace để chuyển truy vấn sang database khác, vá ở 1.20.3), "
        "CVE-2026-84971 (client lặp lại lỗi dừng khi giải mã bản mã FLE2 insert-update quá ngắn, vá ở 1.20.4) và "
        "CVE-2026-106429 (từ chối dịch vụ do điểm cuối KMS sai định dạng, vá ở 1.20.5). "
        "Báo cáo chỉ liệt kê, không phân tích bốn lỗ hổng này; môi trường thực nghiệm dùng KMS loại local.", "G 5.4.3")
insert_after_para("Môi trường thực nghiệm dùng mongodb-client-encryption 7.2.1 (libmongocrypt 1.20.1). Bản vá",
    new_para(BODY_PPR, lead("Kiểm bản vá trong môi trường tách riêng (E22).",
        " Để biết bản vá thay đổi hành vi giải mã thế nào, bản quét của E16 được chạy lại ngày 19/12/2026 trên máy Ryzen 5 5500U, với C5 dựng mới và hai thư mục thư viện tách riêng, "
        "không đổi package-lock.json của dự án. Với mongodb-client-encryption 7.2.1 (libmongocrypt 1.20.1), kết quả lặp lại E16: 245/256 trường hợp trả lại nguyên đầu vào "
        "và 11/256 báo lỗi ở đúng các byte đầu đã báo lỗi ở E16 (1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17), với cả hai kiểu phần đệm. Với 7.2.2 (libmongocrypt 1.20.5), cả 256/256 trường hợp đều báo lỗi, ví dụ "
        "\"unsupported FLE blob subtype: 0\" hoặc \"not all keys requested were satisfied\", với cả hai kiểu phần đệm. "
        "E22 chỉ chạy bản quét giải mã; bộ SEC, các phép thử quyền ghi và benchmark chưa được chạy lại trên 7.2.2. Kết quả lưu ở benchmark/extension/e22/.")),
    "G 5.4.3")
append("Bảng rủi ro còn lại. Bảng 5.13 tổng hợp",
       " Rủi ro từ hai tài khoản quản trị system_admin và root, vốn được giả định là tin cậy (mục 2.3.3), nằm ở Bảng PL.3.", "G 5.4.3")
append("Đã quan sát (E16: 245/256 trả lại trùng từng byte", "; E22: với libmongocrypt 1.20.5, 256/256 báo lỗi", "G Bảng 5.13")
xedit("Khai báo trường bằng encrypt kèm bsonType thay cho bsonType", "chỉ có từ 8.3.", "chỉ có từ 8.3, không dùng được trên 8.0.13.", "G Bảng 5.13")
insert_row("Key document độc hại gây nhầm kiểu", "Key document độc hại gây nhầm kiểu trong libmongocrypt (CVE-2026-106433)",
           ["Bốn lỗ hổng khác của libmongocrypt 1.20.1 (CVE-2026-84962, CVE-2026-81523, CVE-2026-84971, CVE-2026-106429)",
            "Tùy lỗ hổng: ai kiểm soát được định danh khóa hoặc điểm cuối KMS (môi trường thực nghiệm dùng KMS local), chuỗi namespace hoặc bản mã FLE2 mà client xử lý",
            "Liệt kê từ hồ sơ CVE và ghi chú phát hành [@lmcrel]; chưa phân tích, chưa thử",
            "mongodb-client-encryption ≥ 7.2.2", "Quét phụ thuộc trong CI"], "G Bảng 5.13")
append("Tổng hợp 5.4.3. Với hai tài khoản còn quyền ghi", " Mục 5.5 đề xuất cách tổ chức các biện pháp này thành nhiều lớp.", "G 5.4.3")
xedit("Tài nguyên (H2). RAM đỉnh tăng từ 266,6 MiB", "không làm tăng RAM của server trong phép đo này.",
      "không làm tăng RAM đỉnh của server trong phép đo này. RAM đỉnh là memory.peak tính từ lúc container khởi động, gồm cả lúc nạp dữ liệu, "
      "nên phản ánh cả bước nạp chứ không riêng lúc đo. Mức tăng khoảng 100 MiB từ C0 lên C1 chưa được giải thích; bước khởi tạo người dùng và role khi bật xác thực "
      "là một giả thuyết, chưa được kiểm.", "G 5.4.4")
xedit("Tài nguyên (H2). RAM đỉnh tăng từ 266,6 MiB", "không tốn thêm RAM ở server", "không làm tăng RAM đỉnh của server", "G 5.4.4")
xedit("Về RQ1, phần C5. C5 đóng được A3", "C5 đóng được A3", "C5 chặn được A3", "G Tiểu kết")
xedit("Đối chiếu với H1: kết quả ủng hộ H1 trong phạm vi đã kiểm.", "chỉ các control bổ sung của C5 mới đóng được.",
      "chỉ các biện pháp kiểm soát bổ sung của C5 mới ngăn được.", "G Tiểu kết")
append("được ủng hộ cho CSFLE. Với TLS, mới có xu hướng cùng chiều",
       " Theo E19, CSFLE tốn thêm 227–524 µs CPU phía client mỗi thao tác ở W1, W5, W10 và không làm tăng RAM đỉnh của server, "
       "còn CPU phía server theo từng lớp chưa tách được khỏi CPU nền của mongod.", "G Tiểu kết")
insert_before_para("Chương 6 chuyển sang các câu hỏi mở rộng của RQ3",
    new_para(ppr_from("Chương 6 chuyển sang các câu hỏi mở rộng của RQ3"),
             ["Các rủi ro còn lại về toàn vẹn bản mã được tổng hợp thành đề xuất nhiều lớp ở mục 5.5. Đề xuất chưa được triển khai hay đo; "
              "phần duy nhất đã có số đo là validator dùng từ khóa encrypt (E20)."]), "G Tiểu kết")
# ---- mục 5.5 mới (đề xuất, chưa triển khai), đặt trước Tiểu kết của Chương 5 ----
H2_PPR = '<w:pPr><w:pStyle w:val="Heading2"/></w:pPr>'
S55 = [new_para(H2_PPR, [("Đề xuất bảo đảm toàn vẹn bản mã (chưa triển khai)", "")]),
    new_para(BODY_PPR, [
        "Mục này tổng hợp các rủi ro toàn vẹn ở mục 5.4.3 thành một thiết kế nhiều lớp. Đây là phương án đề xuất, chưa được triển khai và chưa được đo; "
        "phần duy nhất có số đo là validator dùng từ khóa encrypt (E20). Theo đặc tả định dạng [@binenc], một giá trị CSFLE lưu trên server gồm byte loại blob, "
        "keyId 16 byte, byte kiểu BSON gốc và phần bản mã; blob không chứa _id hay tên trường. Thuật toán AEAD_AES_256_CBC_HMAC_SHA_512 kiểm tính toàn vẹn của chính bản mã "
        "bằng HMAC, nên bản mã bị sửa nội dung làm bước giải mã báo lỗi (WPM2c ghi lỗi HMAC validation failure). Nhưng một bản mã thật được chép nguyên sang document khác "
        "hoặc trường khác dùng cùng khóa vẫn giải mã được, như ở WPM3a và WPM3b, vì không có gì gắn bản mã với vị trí của nó."]),
    new_para(BODY_PPR, lead("Lớp 1 – Ràng buộc ở server.",
        " Khai báo ba trường bằng từ khóa encrypt kèm bsonType trong $jsonSchema thay cho bsonType: \"binData\", và chỉ cấp quyền ghi employees cho tài khoản thật sự cần. "
        "Theo E20, lớp này chặn bản ghi không phải subtype 6, bản mã giả có byte đầu 0xFF và phép tráo khác kiểu, nhưng không chặn bản mã giả có phần đầu hợp lệ, "
        "phép tráo cùng kiểu và phép chép bản mã giữa hai document.")),
    new_para(BODY_PPR, lead("Lớp 2 – Kiểm tra ở ứng dụng sau khi giải mã.",
        " Ứng dụng kiểm kiểu và miền giá trị của kết quả (ví dụ salary phải là số nguyên trong khoảng hợp lệ), từ chối mọi kết quả vẫn còn là Binary, "
        "và kiểm keyId của blob có khớp với khóa được phép cho trường đó. Lớp này phát hiện được phép tráo khác kiểu và trường hợp thư viện trả lại nguyên đầu vào "
        "(CVE-2026-106434); phép tráo cùng kiểu chỉ bị phát hiện khi miền giá trị của hai trường khác nhau, và phép chép bản mã cùng trường giữa hai document thì không bị phát hiện.")),
    new_para(BODY_PPR, lead("Lớp 3 – Tách khóa.",
        " Dùng DEK riêng cho từng trường, hoặc cho từng chủ thể, và chỉ cho mỗi dịch vụ dùng khóa của trường mình. Như mục 5.4.3 đã nêu, tách khóa chỉ có tác dụng "
        "khi ứng dụng kiểm keyId; chi phí của việc tăng số DEK (số khóa trong key vault, bộ nhớ đệm, xoay vòng) chưa được đo.")),
    new_para(BODY_PPR, lead("Lớp 4 – Mã xác thực gắn vị trí.",
        " Mỗi trường nhạy cảm đi kèm một thẻ t = HMAC-SHA-256(K_mac, _id ‖ tên trường ‖ phiên bản ‖ bản mã) [@hmac], lưu trong document. Khi đọc, ứng dụng tính lại t "
        "và từ chối giá trị nếu không khớp hoặc thiếu thẻ. Vì t gắn bản mã với _id và tên trường, phép chép bản mã sang document khác hoặc trường khác sẽ bị phát hiện, "
        "kể cả khi hai trường cùng kiểu và cùng khóa. Đây là vai trò của dữ liệu liên kết (associated data) trong mã hóa xác thực AEAD [@rfc5116]; "
        "tuy nhiên các tùy chọn của ClientEncryption.encrypt trong driver 7.5.0 không có tham số dữ liệu liên kết, nên lớp này phải do ứng dụng tự làm. "
        "Khóa K_mac phải được quản lý tách khỏi DEK và CMK, và không cấp cho tài khoản chỉ cần ghi dữ liệu.")),
    new_para(BODY_PPR, lead("Chống ghi lại giá trị cũ.",
        " Thẻ ở lớp 4 không phát hiện việc ghi lại đúng bản mã và thẻ cũ của chính document đó, ví dụ khôi phục mức lương trước khi tăng. "
        "Muốn phát hiện, phiên bản trong thẻ phải lấy từ một bộ đếm mà kẻ ghi dữ liệu không sửa được, ví dụ lưu ở một hệ thống khác.")),
    new_para(BODY_PPR, lead("Điều kiện và giới hạn.",
        " (a) Đề xuất không chống được tài khoản giữ cả quyền ghi lẫn K_mac, hoặc kẻ chiếm được tiến trình ứng dụng. "
        "(b) Thẻ làm document lớn thêm và thêm một phép HMAC cho mỗi lần đọc, ghi; chi phí này chưa được đo. "
        "(c) K_mac bị lộ thì kẻ tấn công tự tạo được thẻ hợp lệ, nên K_mac cần xoay vòng và lưu như một khóa bí mật. "
        "(d) Lớp này không phát hiện việc xóa cả document (WPM5); phần đó cần sao lưu và log đặt ngoài cơ sở dữ liệu. "
        "(e) Đề xuất không thay cho việc nâng mongodb-client-encryption lên từ 7.2.2.")),
    new_para(BODY_PPR, lead("Cách kiểm chứng đề xuất.",
        " Cài lớp 2 và lớp 4 vào lớp truy cập dữ liệu của SecureHR, chạy lại các phép thử WPM1–WPM5 của E15 và WPM2c, WPM3c của E20 với application_user và hr_manager, "
        "với kỳ vọng mọi giá trị bị làm giả, tráo hoặc chép đều bị ứng dụng từ chối khi đọc; đo thêm chi phí độ trễ bằng thiết kế khối ngẫu nhiên như RCBD."))]
a5, _, p5 = find_para("Tiểu kết chương", nth=2, style="Heading2")
prev_h = [m for m in PARA.finditer(doc, 0, a5) if '<w:pStyle w:val="Heading3"/>' in m.group(0)][-1]
assert text_of(prev_h.group(0)).startswith("Đo bổ sung: view, kiểm đầu vào"), text_of(prev_h.group(0))
doc = doc[:a5] + "".join(S55) + doc[a5:]
log("[G 5.5] chèn mục 5.5 (9 đoạn) trước Tiểu kết của Chương 5")

# =====================================================================================================
# H. CHƯƠNG 6
# =====================================================================================================
append("COLLSCAN, giải mã ở client / ≈ N/2", " (ước tính, không đo)", "H Bảng 6.1")
xedit("Deterministic biến 10.000 mức lương thành đúng 20 bản mã", "Cả hai tỷ lệ đều thấp hơn nhiều so với mức đoán mù.",
      "Hai tỷ lệ này không so trực tiếp được với mức đoán mù: vì chỉ 20/10.000 bản ghi được gán dự đoán (run-encrypted-query.mjs), tỷ lệ khôi phục của randomized tối đa là 0,2%. "
      "Mức đoán mù trong script (5,41% với phụ trợ chính xác, 5,59% với phụ trợ độc lập) là tỷ lệ của mức lương phổ biến nhất trong dữ liệu phụ trợ, tức kết quả của việc luôn đoán mức đó mà không cần bản mã. "
      "Kết quả chỉ cho thấy tần suất của bản mã randomized không cho thêm tín hiệu nào so với cách đoán này.", "H 6.1.3")
append("K1. Đổi CMK chỉ ghi lại các DEK trong key vault",
       " Vì rewrapManyDataKey chỉ bọc lại DEK [57], xoay vòng CMK không xử lý được trường hợp DEK bị lộ; khi đó phải tạo DEK mới và mã hóa lại dữ liệu, việc thí nghiệm chưa đo.", "H 6.2")
_insert("K2. Crypto-shredding là một cách", "Thực nghiệm không kiểm điều kiện này.",
        " Bản rõ đã ra khỏi cơ sở dữ liệu, như tệp xuất hoặc log, cũng không bị xóa theo, và tiến trình còn giữ DEK trong cache vẫn giải mã được (K3), "
        "nên crypto-shredding không có hiệu lực tức thời.", "H 6.2")
_insert("K3. Instance đã nạp DEK vẫn giải mã được", "thí nghiệm không đo thời gian sống của cache.",
        " Theo tài liệu của driver, thời gian sống mặc định của DEK trong cache (keyExpirationMS) là 60.000 ms, và giá trị 0 nghĩa là không hết hạn [@keyexp]; "
        "thí nghiệm không đặt tham số này.", "H 6.2")
xedit("Cả 7/7 ca đạt. Ba ca cần bàn thêm.", "Ba ca cần bàn thêm.", "Bốn ca cần bàn thêm.", "H 6.3.2")
_insert("Độ trễ của ghi w:majority được đo riêng ở mục 6.3.3.", "đã ghi bền vững thay đổi vào oplog cục bộ",
        " (khi không chỉ định j, thay đổi còn được ghi vào journal nếu writeConcernMajorityJournalDefault giữ mặc định true; báo cáo không đọc giá trị này từ cụm, "
        "và script dựng cụm scripts/rs-lab.mjs không đặt tham số này)", "H 6.3.2")
insert_after_para("Độ trễ của ghi w:majority được đo riêng ở mục 6.3.3.",
    new_para(BODY_PPR, lead("RS02 và RS03.",
        " Script run-replica-qe.mjs chấm hai ca này theo cách cũ: ca đạt khi thao tác báo lỗi bất kỳ, giống vấn đề đã sửa ở mục 3.4.1. "
        "Thông báo lỗi đã lưu khớp với control: RS02 ghi \"Command find requires authentication\", RS03 ghi kết nối tới 127.0.0.1:27038 bị đóng. "
        "Với RS03, script không đối chiếu log của mongod như SEC10 sau khi sửa, nên chưa loại trừ hẳn được khả năng kết nối bị đóng vì lý do khác. "
        "Script này chưa được sửa và hai ca này chưa được chạy lại; E19 chỉ chạy lại phần đo hiệu năng của E6.")),
    "H 6.3.2")
xedit("ack w:majority sau 45.6 ms", "45.6 ms", "45,6 ms", "H Bảng 6.4")
append("Trong lượt đo này, p50 của w:majority gấp khoảng 7,4 lần w:1",
       " Tài liệu cũng lưu ý rằng chỉ đặt j: true thì không bảo đảm bản ghi không bị hoàn tác khi chuyển đổi dự phòng [39].", "H 6.3.3")
append("Lần đo này có 10.000 bản mã citizenId khác nhau",
       " Như ở mục 6.1.3, phép tấn công chỉ gán dự đoán cho 20 lớp bản mã đứng đầu, nên 0,00% cần được đọc là tần suất bản mã không cho tín hiệu, "
       "không phải là tỷ lệ thấp hơn mức đoán mù.", "H 6.4.2")
_insert("0,00% chỉ là kết quả của phép khôi phục tần suất", "QE không che được hai thông tin này [20], [21]",
        ". Gui và cộng sự [@gui] còn chỉ ra rò rỉ thống kê qua log của hệ thống trước kẻ chụp được trạng thái server, loại rò rỉ mà thực nghiệm không kiểm", "H 6.4.2")
xedit("Quản lý khóa. Xoay vòng CMK không chạm vào bản mã", "vẫn giải mã được ngay sau khi xóa.",
      "vẫn giải mã được ngay sau khi xóa, nên việc xóa không có hiệu lực tức thời.", "H Tiểu kết")
xedit("Replica set. Cụm ba node với keyFile", "đổi lại độ bền khi primary gặp sự cố.",
      "đổi lại độ bền khi primary gặp sự cố theo tài liệu [39]; chuyển đổi dự phòng chưa được thử.", "H Tiểu kết")
xedit("Queryable Encryption. Chạy được truy vấn bằng và khoảng", "Cái giá là", "Đổi lại là", "H Tiểu kết")

# =====================================================================================================
# I. KẾT LUẬN
# =====================================================================================================
K = "RQ1 – Mỗi lớp chặn được gì và còn lại rủi ro gì."
xedit(K, "Xác thực đóng truy cập", "Xác thực chặn truy cập", "I KL")
xedit(K, "Phân quyền tối thiểu đóng việc", "Phân quyền tối thiểu chặn việc", "I KL")
xedit(K, "TLS đóng nghe lén", "TLS chặn nghe lén", "I KL")
xedit(K, "CSFLE đóng ba tấn công", "CSFLE chặn ba tấn công", "I KL")
xedit(K, "riêng A8 được đóng bởi mã ứng dụng", "riêng A8 được chặn bởi mã ứng dụng", "I KL")
append(K, " Kết quả này không chứng minh C5 an toàn tuyệt đối hay đáp ứng đầy đủ ba mục tiêu CIA: tính sẵn sàng chỉ được đánh giá một phần, và các rủi ro ở đoạn sau vẫn còn.", "I KL")
xedit("C5 không loại bỏ hết rủi ro.", "vẫn thực hiện được cả 14 kết quả thử, gồm 7 phép trên mỗi tài khoản, trên dữ liệu canary.",
      "vẫn thực hiện được cả 14 lượt thử (7 phép × 2 tài khoản) trên dữ liệu canary.", "I KL")
append("C5 không loại bỏ hết rủi ro.", " Validator dùng encrypt mới được đánh giá trong E20, chưa áp dụng vào C5; thiết kế ở mục 5.5 là đề xuất, chưa triển khai.", "I KL")
K2 = "RQ2 – Mỗi lớp tốn bao nhiêu"
xedit(K2, "và ước lượng nào đứng vững.", "và ước lượng nào vẫn giữ được khi ngẫu nhiên hóa thứ tự chạy.", "I KL")
xedit(K2, "Chi phí của CSFLE đứng vững nhất.", "Chi phí của CSFLE ổn định nhất qua hai thí nghiệm.", "I KL")
xedit(K2, "CSFLE không làm tăng RAM của server", "Thí nghiệm không thấy CSFLE làm tăng RAM đỉnh của server", "I KL")
xedit(K2, "228–524 µs", "227–524 µs", "I KL")
append("RQ3 – Đánh đổi khi mở rộng.", " Các tỷ số này đo ở 10.000 hồ sơ trên một máy. Vì R quét toàn bộ collection và giải mã ở client, chi phí của R được dự đoán tăng theo kích thước collection; dự đoán này và các số khác chưa được kiểm ở quy mô lớn hơn.", "I KL")
insert_after_para("Bài học về phương pháp áp dụng được ngoài phạm vi MongoDB.",
    new_para(BODY_PPR, [
        "Đóng góp của báo cáo gồm sáu điểm đã nêu ở mục 1.4.3: (1) chuỗi cấu hình C0–C5 tái lập được bằng mã nguồn; "
        "(2) ma trận 9 tấn công × 6 cấu hình cho thấy lớp nào chặn mối đe dọa nào, và cho thấy kiểm thử theo collection có thể đạt trong khi lương nhúng vẫn đọc được; "
        "(3) chi phí từng lớp được kiểm định qua hai thí nghiệm, với thứ tự chạy cố định và ngẫu nhiên; "
        "(4) số đo về truy vấn, lưu trữ và rò rỉ tần suất của bốn chế độ mã hóa trường và Queryable Encryption; "
        "(5) phát hiện giới hạn của chính các kiểm thử ban đầu, gồm quyền ghi của hr_staff ở C5 và cách chấm tính mọi lỗi là đạt, rồi sửa và kiểm lại (E8, E13, E21-R, E21); "
        "(6) đề xuất bảo đảm toàn vẹn bản mã nhiều lớp, trong đó phần validator đã được đo (E20) và phần còn lại chưa triển khai."]), "I KL")
append("Giữ quyền ghi ở mức tối thiểu và kiểm tra dữ liệu sau khi giải mã.",
       " Validator này chưa được áp dụng vào C5; khi áp dụng cần chạy lại bộ SEC và benchmark.", "I Khuyến nghị")
insert_after_para("Giữ quyền ghi ở mức tối thiểu và kiểm tra dữ liệu sau khi giải mã.",
    new_para(ppr_from("Không dùng C0 và C1 cho môi trường thật."), lead("Tách nhiệm vụ quản trị.",
        " Không gộp userAdmin, dbAdmin và readWrite vào một tài khoản như system_admin của môi trường thực nghiệm, và quản lý tài khoản root theo quy trình riêng (Bảng PL.3).")),
    "I Khuyến nghị")
xedit("Nâng mongodb-client-encryption lên từ 7.2.2", "và CVE-2026-106433.", "và CVE-2026-106433, cùng bốn lỗ hổng khác nêu ở mục 5.4.3.", "I Khuyến nghị")
append("Đặt CMK trong KMS và sao lưu key vault riêng.", " Bản rõ đã ra khỏi cơ sở dữ liệu (tệp xuất, log) phải được xóa riêng.", "I Khuyến nghị")
LIM_PPR = ppr_from("Không dùng C0 và C1 cho môi trường thật.")
LIMS = [
    ("Quy mô dữ liệu.", " Mọi phép đo dùng 10.000 hồ sơ; kết quả chưa được kiểm ở quy mô lớn hơn."),
    ("Dữ liệu giả lập.", " Lương được sinh ngẫu nhiên đều trên 20 mức (scripts/lib/dataset.mjs), khác dữ liệu thật; điều này ảnh hưởng trực tiếp tới phép đo rò rỉ tần suất."),
    ("Replica set trên một máy.", " Ba node chạy trên một Docker host, không có độ trễ mạng thật."),
    ("Chưa thử chuyển đổi dự phòng.", " Độ bền của w:majority được lấy từ tài liệu, không được thử."),
    ("Chưa chạy compaction cho Queryable Encryption.", " Số liệu lưu trữ của QE là trước compaction."),
    ("Không dùng KMS thật.", " CMK là tệp cục bộ, nên độ trễ lấy khóa từ KMS chưa được đo."),
    ("Số đo mô tả ở Chương 6.", " Các phép đo ở Chương 6 không có kiểm định thống kê giữa các phương án."),
    ("Kích thước lưu trữ không phải dung lượng đĩa.", " Số liệu là kích thước dữ liệu chưa nén cộng index do server báo cáo."),
    ("Rò rỉ tần suất.", " Tỷ lệ khôi phục 0,00% chỉ nói về một phép tấn công tần suất trên bản sao tĩnh, không phải khả năng chống mọi tấn công suy luận [@gui]."),
    ("Điều kiện ghi journal của w:majority.", " Giá trị writeConcernMajorityJournalDefault không được đọc từ cụm mà suy ra từ cấu hình mặc định.")]
insert_after_para("Phần này theo phân loại của Wohlin và cộng sự",
    new_para(BODY_PPR, ["Mười hạn chế chính được tóm tắt dưới đây, sau đó được phân tích theo bốn loại tính hợp lệ."]) +
    "".join(new_para(LIM_PPR, lead(b, r)) for b, r in LIMS), "I Hạn chế")
xedit("Tính hợp lệ cấu trúc. Độ trễ đo ở client", "Các phép đo mã hóa chưa chạy lại trên libmongocrypt từ 1.20.5.",
      "Cách chấm cũ của script SEC và ma trận tính mọi lỗi là đạt; cách chấm đã được sửa và kiểm lại trên kết quả đã lưu (E21-R) và một lượt chạy mới (E21), "
      "riêng RS02 và RS03 của replica set chưa được chạy lại theo cách chấm mới (mục 6.3.2). Trên libmongocrypt 1.20.5 mới chạy lại bản quét giải mã (E22); "
      "bộ SEC, phép thử quyền ghi và benchmark chưa chạy lại.", "I Hạn chế")
xedit("Chống tráo bản mã. Dùng DEK theo trường", "rồi chạy lại phép thử quyền ghi.", "rồi chạy lại phép thử quyền ghi, theo đề xuất ở mục 5.5.", "I Hướng phát triển")
xedit("Nâng libmongocrypt lên từ 1.20.5 và chạy lại", "Nâng libmongocrypt lên từ 1.20.5 và chạy lại bộ SEC, phép thử quyền ghi và bản quét giải mã.",
      "Áp dụng libmongocrypt từ 1.20.5 cho toàn bộ môi trường và chạy lại bộ SEC, phép thử quyền ghi và benchmark; bản quét giải mã đã được chạy lại ở E22.", "I Hướng phát triển")
insert_after_para("Đưa bộ SEC và ma trận tấn công vào quy trình tích hợp liên tục",
    new_para(ppr_from("Đưa bộ SEC và ma trận tấn công vào quy trình tích hợp liên tục"),
             ["Sửa cách chấm của run-replica-qe.mjs cho RS02 và RS03 theo quy tắc ở mục 3.4.1, rồi chạy lại hai ca này."]), "I Hướng phát triển")

# =====================================================================================================
# J. PHỤ LỤC
# =====================================================================================================
xedit("Mã nguồn, script và tệp kết quả nằm trong kho", "chưa có trên kho", "có trong commit c4f31cd:", "J B.1")
append("Mã nguồn, script và tệp kết quả nằm trong kho",
       " Script đã sửa cách chấm, kết quả E21, E22 và bản v5 chưa có trên kho [CẦN BỔ SUNG: mã commit sau khi nhóm đồng ý đưa lên kho].", "J B.1")
insert_after_para("Ghi chú Ví dụ PL.4.",
    new_para(ppr_from("Ghi chú Ví dụ PL.4."), [
        ("Ghi chú bổ sung (bản v5).", '<w:rPr><w:i/><w:iCs/><w:color w:val="auto"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'),
        (" Các lệnh sau chạy trong thư mục MongoDB. E21-R: node benchmark/scripts/extra/reclassify-e21.mjs (chỉ đọc kết quả và log đã lưu). "
        "E21: node benchmark/scripts/extra/run-e21.mjs (dựng lại C4, C5 và C0–C5, chạy SEC và ma trận với script đã sửa, ghi vào benchmark/extension/e21/). "
        "E22: chạy npm install trong benchmark/scripts/extra/e22/lib-7.2.1 và benchmark/scripts/extra/e22/lib-7.2.2, rồi node benchmark/scripts/extra/e22/run-e22.mjs "
        "(ghi vào benchmark/extension/e22/). Các lệnh này không ghi đè tệp kết quả của các lượt trước.",
         '<w:rPr><w:color w:val="auto"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>')]), "J B.1")
xedit("Các thí nghiệm trong báo cáo chạy ở bốn đợt", "để người đọc biết số nào đến từ lượt nào", "để truy được nguồn gốc của từng số liệu", "J B.2")
xedit("Các thí nghiệm trong báo cáo chạy ở bốn đợt", "bốn đợt: 22/08, 26/11, 17/12 và 18/12/2026", "năm đợt: 22/08, 26/11, 17/12, 18/12 và 19/12/2026", "J B.2")
PL1 = "Bootstrap theo khối cho CI cấp lớp của RCBD"
insert_row(PL1, "E20", ["E21-R", "Kiểm lại cách chấm SEC và ma trận trên kết quả đã lưu (E1-SEC', E7, E9, E3, E11), không đo thêm", "19/12, 07:56", "—", "3.4.1"], "J PL.1")
insert_row(PL1, "E21-R", ["E21", "SEC trên C4, C5 và ma trận C0–C5 với script đã sửa cách chấm", "19/12, 07:56–07:59", "Ryzen 5 5500U", "3.4.1"], "J PL.1")
insert_row(PL1, "E21", ["E22", "Quét phản ứng của hàm giải mã với mongodb-client-encryption 7.2.1 và 7.2.2", "19/12, 08:03", "Ryzen 5 5500U", "5.4.3"], "J PL.1")
xedit("Ghi rõ phiên bản của C5.", "E9 đến E15, E19 và E20 chạy sau.", "E9 đến E15 và E19 đến E22 chạy sau.", "J B.2")
xedit("Tách phân tích lại khỏi đo lại.", "E1-TK và E17 tính lại", "E1-TK, E17, E18 và E21-R tính lại", "J B.2")
PL2 = "extension/e20/encrypt-validator-probes.json"
insert_row(PL2, "E20", ["E21-R", "extension/e21/reclassify-recorded.json (script scripts/extra/reclassify-e21.mjs)"], "J PL.2")
insert_row(PL2, "E21-R", ["E21", "extension/e21/ (e21-run.json, security/, attack-matrix/; script scripts/extra/run-e21.mjs)"], "J PL.2")
insert_row(PL2, "E21", ["E22", "extension/e22/ (decrypt-scan-7.2.1.json, decrypt-scan-7.2.2.json; script scripts/extra/e22/)"], "J PL.2")

# =====================================================================================================
# K. TÀI LIỆU THAM KHẢO: sửa mục cũ (số cũ), rồi thêm mục mới và đánh số lại
# =====================================================================================================
xedit("[4] Quốc hội nước CHXHCN Việt Nam", "91/2025/QH15, 2025.", "91/2025/QH15, thông qua ngày 26/06/2025, hiệu lực từ 01/01/2026.", "K TLTK")
xedit("[64] National Vulnerability Database, “CVE-2026-106434.”",
      "National Vulnerability Database, “CVE-2026-106434.” [Online]. Available: https://nvd.nist.gov/vuln/detail/cve-2026-106434 (truy cập 17/12/2026); bản sao hồ sơ: https://app.opencve.io/cve/CVE-2026-106434.",
      "CVE Program, “CVE-2026-106434,” CVE record (CNA: MongoDB). [Online]. Available: https://www.cve.org/CVERecord?id=CVE-2026-106434 (truy cập 19/12/2026); NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-106434.", "K TLTK")
xedit("[65] OpenCVE, “CVE-2026-106433.”",
      "OpenCVE, “CVE-2026-106433.” [Online]. Available: https://app.opencve.io/cve/CVE-2026-106433 (truy cập 17/12/2026).",
      "CVE Program, “CVE-2026-106433,” CVE record (CNA: MongoDB). [Online]. Available: https://www.cve.org/CVERecord?id=CVE-2026-106433 (truy cập 19/12/2026); NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-106433.", "K TLTK")
for n in (39, 44, 49, 57, 63, 66, 67, 68):
    xedit(f"[{n}] MongoDB Inc.", "(truy cập 17/12/2026)", "(truy cập 19/12/2026)", "K TLTK ngày truy cập")
NEWREFS = {
    "almarwani": [("M. Almarwani, B. Konev, and A. Lisitsa, “Release-aware In-out Encryption Adjustment in MongoDB Query Processing,” in ", 0),
                  ("Proc. 7th Int. Conf. Information Systems Security and Privacy (ICISSP)", 1), (", 2021, pp. 714–722, doi: 10.5220/0010395007140722.", 0)],
    "gui": [("Z. Gui, K. G. Paterson, and T. Tang, “Security Analysis of MongoDB Queryable Encryption,” in ", 0), ("Proc. 32nd USENIX Security Symposium", 1),
            (", Anaheim, CA, USA, 2023, pp. 7445–7462. [Online]. Available: https://www.usenix.org/conference/usenixsecurity23/presentation/gui (truy cập 19/12/2026).", 0)],
    "shastri": [("S. Shastri, V. Banakar, M. Wasserman, A. Kumar, and V. Chidambaram, “Understanding and Benchmarking the Impact of GDPR on Database Systems,” ", 0),
                ("Proceedings of the VLDB Endowment", 1), (", vol. 13, no. 7, pp. 1064–1077, 2020, doi: 10.14778/3384345.3384354.", 0)],
    "mailewa": [("A. Mailewa, S. Mengel, L. Gittner, and H. Khan, “Mechanisms and techniques to enhance the security of big data analytic framework with MongoDB and Linux Containers,” ", 0),
                ("Array", 1), (", vol. 15, Art. no. 100236, 2022, doi: 10.1016/j.array.2022.100236.", 0)],
    "txprod": [("MongoDB Inc., “Production Considerations (Transactions),” ", 0), ("MongoDB Database Manual v8.0", 1),
               (". [Online]. Available: https://www.mongodb.com/docs/v8.0/core/transactions-production-consideration/ (truy cập 19/12/2026).", 0)],
    "subtype": [("MongoDB Inc., “$subtype (expression operator),” ", 0), ("MongoDB Database Manual", 1),
                (". [Online]. Available: https://www.mongodb.com/docs/manual/reference/operator/aggregation/subtype/ (truy cập 19/12/2026).", 0)],
    "lmcrel": [("MongoDB Inc., “libmongocrypt releases 1.20.2–1.20.5,” ", 0), ("GitHub Releases", 1),
               (". [Online]. Available: https://github.com/mongodb/libmongocrypt/releases (truy cập 19/12/2026).", 0)],
    "binenc": [("MongoDB Inc., “BSON Binary Encrypted,” ", 0), ("MongoDB Specifications", 1),
               (". [Online]. Available: https://github.com/mongodb/specifications/blob/master/source/bson-binary-encrypted/binary-encrypted.md (truy cập 19/12/2026).", 0)],
    "hmac": [("H. Krawczyk, M. Bellare, and R. Canetti, “HMAC: Keyed-Hashing for Message Authentication,” ", 0), ("RFC 2104", 1), (", IETF, 1997, doi: 10.17487/RFC2104.", 0)],
    "rfc5116": [("D. McGrew, “An Interface and Algorithms for Authenticated Encryption,” ", 0), ("RFC 5116", 1), (", IETF, 2008, doi: 10.17487/RFC5116.", 0)],
    "keyexp": [("MongoDB Inc., “AutoEncryptionOptions: keyExpirationMS,” ", 0), ("MongoDB Node.js Driver API v7.0", 1),
               (". [Online]. Available: https://mongodb.github.io/node-mongodb-native/7.0/interfaces/AutoEncryptionOptions.html (truy cập 19/12/2026).", 0)],
}

# ---------- kiểm số liệu trước khi đánh số lại ----------
def accepted_text(x):
    x = DEL_EL.sub("", x)
    out = []
    for m in PARA.finditer(x):
        st = (re.search(r'<w:pStyle w:val="([^"]+)"', m.group(0)) or [None, "N"])[1]
        if st.startswith("TOC") or st == "TableofFigures": continue
        out.append(text_of(m.group(0)))
    return "\n".join(out)
CITE = re.compile(r"\[(?:\d+|@[a-z0-9]+)\]")
NUM = re.compile(r"\d+(?:[.,]\d+)*")
A0, A1 = accepted_text(SRC_DOC), accepted_text(doc)
c0, c1 = collections.Counter(NUM.findall(CITE.sub("", A0))), collections.Counter(NUM.findall(CITE.sub("", A1)))
log(f"[kiểm số] bớt: {dict(c0 - c1)}")
log(f"[kiểm số] thêm: {dict(c1 - c0)}")

# ---------- đánh số lại tài liệu tham khảo (tracked) ----------
def ref_bounds():
    h_ref = find_para("DANH MỤC TÀI LIỆU THAM KHẢO", style="Heading1")
    h_next = find_para("PHỤ LỤC A.", style="Heading1")
    return h_ref[1], h_next[0]
R0, R1 = ref_bounds()
S = structure()
EXCL = [(m.start(), m.end()) for m in PARA.finditer(doc) if re.search(r'<w:pStyle w:val="(TOC\d|TableofFigures)"/>', m.group(0))] + [(R0, R1)]
EXCL.sort()
TOK = re.compile(r"\[(\d+|@[a-z0-9]+)\]")
order = []
for m in RUN.finditer(doc):
    if find_iv(EXCL, m.start()) or find_iv(S["dele"], m.start()): continue
    for t in T_RE.findall(m.group(0)):
        for k in TOK.findall(html.unescape(t)):
            assert "Consolas" not in rpr_of_run(m.group(0)), m.group(0)[:200]
            k = int(k) if k.isdigit() else k[1:]
            if k not in order: order.append(k)
olds = [k for k in order if isinstance(k, int)]
assert olds == sorted(olds) == list(range(1, 70)), olds
assert set(k for k in order if isinstance(k, str)) == set(NEWREFS), set(k for k in order if isinstance(k, str)) ^ set(NEWREFS)
mapping = {k: i for i, k in enumerate(order, 1)}
def renum_run(m):
    r, pos = m.group(0), m.start()
    if find_iv(EXCL, pos) or find_iv(S["dele"], pos): return r
    ts = T_RE.findall(r)
    if len(ts) != 1: return r
    s = html.unescape(ts[0])
    ops = []
    for x in TOK.finditer(s):
        k = x.group(1); k = int(k) if k.isdigit() else k[1:]
        new = f"[{mapping[k]}]"
        if new != x.group(0): ops.append((x.start(), x.end(), new))
    return rewrite_run(r, pos, ops, S) if ops else r
doc = RUN.sub(renum_run, doc)
log(f"[K TLTK] đánh số lại trích dẫn: {sum(1 for k, v in mapping.items() if k != v)} tài liệu đổi số; thêm {len(NEWREFS)} tài liệu")
# danh mục: đổi số đầu mục cũ (tracked), chèn mục mới đúng vị trí
R0, R1 = ref_bounds()
S = structure()
block = doc[R0:R1]
rp = [m for m in PARA.finditer(block) if re.match(r"\[\d+\] ", text_of(m.group(0)))]
assert PARA.sub("", block[rp[0].start():rp[-1].end()]).strip() == ""
assert len(PARA.findall(block[rp[0].start():rp[-1].end()])) == len(rp) == 69, len(rp)
REF_PPR = ppr_of(rp[0].group(0))
entries = {}
for m in rp:
    p = m.group(0)
    old = int(re.match(r"\[(\d+)\]", text_of(p)).group(1))
    new = mapping[old]
    if new != old:
        rm = RUN.search(p)
        s = html.unescape(T_RE.search(rm.group(0)).group(1))
        assert s.startswith(f"[{old}] ")
        p = p[:rm.start()] + rewrite_run(rm.group(0), R0 + m.start() + rm.start(), [(0, len(f"[{old}]"), f"[{new}]")], S) + p[rm.end():]
    entries[new] = p
for k, parts in NEWREFS.items():
    entries[mapping[k]] = new_para(REF_PPR, [(f"[{mapping[k]}] ", PLAIN)] + [(t, ITAL if it else PLAIN) for t, it in parts])
assert sorted(entries) == list(range(1, len(order) + 1))
doc = doc[:R0] + block[:rp[0].start()] + "".join(entries[i] for i in sorted(entries)) + block[rp[-1].end():] + doc[R1:]

# dọn w:ins rỗng
doc, n_empty = re.subn(r"<w:ins (?:(?!/>)[^>])*></w:ins>", "", doc)

# ---------- kiểm sau cùng ----------
A2 = accepted_text(doc)
R0, R1 = ref_bounds()
body_acc = accepted_text(doc[:R0]) + "\n" + accepted_text(doc[R1:])
first = []
for k in re.findall(r"\[(\d+)\]", body_acc):
    if int(k) not in first: first.append(int(k))
assert first == list(range(1, len(order) + 1)), first[:90]
assert "[@" not in A2
ref_acc = accepted_text(doc[R0:R1])
listed = [int(x) for x in re.findall(r"^\[(\d+)\] ", ref_acc, re.M)]
assert listed == list(range(1, len(order) + 1)), listed
# mỗi trích dẫn cũ trỏ đúng mục cũ: so phần chữ sau số
old_ref = {int(n): t for n, t in re.findall(r"^\[(\d+)\] (.*)$", A0, re.M)}
assert sorted(old_ref) == list(range(1, 70)), sorted(old_ref)[:5]
new_ref = {int(n): t for n, t in re.findall(r"^\[(\d+)\] (.*)$", ref_acc, re.M)}
changed_entries = {4, 39, 44, 49, 57, 63, 64, 65, 66, 67, 68}
for o in range(1, 70):
    if o in changed_entries: assert new_ref[mapping[o]][:25] == old_ref[o][:25] or o in (64, 65), (o, new_ref[mapping[o]][:40], old_ref[o][:40])
    else: assert new_ref[mapping[o]] == old_ref[o], (o, mapping[o])
for g in re.findall(r"\[\d+\](?:, \[\d+\])+", body_acc):
    ns = [int(x) for x in re.findall(r"\d+", g)]
    assert ns == sorted(ns), g
for bad in ["Cái giá về nghiệp vụ", "Đóng tấn công", "Ước lượng nào còn đứng được", "Số nào đến từ lượt nào", "Pha loãng tỷ lệ", "Chạy lại để xem", "đứng vững", "còn đứng được"]:
    hits = [A2[max(0, m.start() - 40):m.end() + 30] for m in re.finditer(re.escape(bad), A2, re.I)]
    log(f"[kiểm văn phong] '{bad}': {len(hits)} {hits[:3]}")
log(f"[kiểm] còn chữ 'đóng': {[A2[max(0, m.start() - 35):m.end() + 25] for m in re.finditer(r'(?i)\bđóng\b', A2)]}")
log(f"[kiểm] số tài liệu: {len(listed)}; ánh xạ mới: { {k: v for k, v in mapping.items() if isinstance(k, str)} }")
log(f"[dọn] bỏ {n_empty} w:ins rỗng")

files["word/document.xml"] = doc.encode("utf8")
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for n, data in files.items():
        out.writestr(n, data)
Path(DST).with_suffix(".refmap.json").write_text(json.dumps({str(k): v for k, v in mapping.items()}, ensure_ascii=False, indent=1), encoding="utf8")
Path(DST).with_suffix(".log.txt").write_text("\n".join(LOG), encoding="utf8")
print("ghi", DST, "| số id tracked đã dùng:", _id[0] - 960000)
