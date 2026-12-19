"""Dựng bản v4 từ bản v3, nhóm P0 của yêu cầu biên tập ngày 19/12/2026.
Thay đổi nội dung được ghi bằng Track Changes (tác giả "Claude"); thay đổi định dạng toàn văn không track.
Đầu vào nên là v3 đã gộp run (merge_runs.py) để tìm được chuỗi trong một run.
Chạy:  python -X utf8 cong_cu/sua_v3_thanh_v4.py <v3_merged.docx> <v4.docx>
Đọc: hinh_moi/hinh_5_2_chi_phi_theo_lop.png, MongoDB/benchmark/extension/e20/encrypt-validator-probes.json."""
import html, json, re, struct, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = sys.argv[1], sys.argv[2]
AUTH, DATE = "Claude", "2026-12-19T00:00:00Z"
_id = [900000]
def nid():
    _id[0] += 1
    return str(_id[0])
def esc(s): return escape(s, {'"': "&quot;"})
def text_of(xml): return html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", xml)))
def t_el(s, deleted=False):
    tag = "w:delText" if deleted else "w:t"
    sp = ' xml:space="preserve"' if s[:1].isspace() or s[-1:].isspace() else ""
    return f"<{tag}{sp}>{esc(s)}</{tag}>"
def ins(inner): return f'<w:ins w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}">{inner}</w:ins>'
def dele(inner): return f'<w:del w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}">{inner}</w:del>'
def mark(tag): return f'<w:{tag} w:id="{nid()}" w:author="{AUTH}" w:date="{DATE}"/>'
AFTER_HL = ("<w:u ", "<w:u/", "<w:effect", "<w:bdr", "<w:shd", "<w:fitText", "<w:vertAlign", "<w:rtl", "<w:cs", "<w:em ", "<w:lang", "<w:eastAsianLayout", "<w:specVanish", "<w:oMath")
def rpr_add(rpr, el, before=AFTER_HL):
    """Chèn phần tử el vào rPr đúng thứ tự (trước các phần tử đứng sau highlight/sz trong schema)."""
    if not rpr: return f"<w:rPr>{el}</w:rPr>"
    body = rpr[len("<w:rPr>"):-len("</w:rPr>")]
    pos = min([body.find(b) for b in before if body.find(b) >= 0] or [len(body)])
    return f"<w:rPr>{body[:pos]}{el}{body[pos:]}</w:rPr>"
YELLOW = '<w:highlight w:val="yellow"/>'
def new_run(s, rpr="", yellow=False):
    if yellow: rpr = rpr_add(rpr, YELLOW)
    return f"<w:r>{rpr}{t_el(s)}</w:r>"

z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")
LOG = []
def log(msg): LOG.append(msg); print(msg)

# ---------------- paragraph helpers ----------------
PARA = re.compile(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>|<w:p(?: [^>]*)?/>", re.S)
def find_para(key, nth=None):
    hits = [m for m in PARA.finditer(doc) if key in text_of(m.group(0))]
    if nth is None and len(hits) != 1: raise SystemExit(f"Khóa đoạn không duy nhất ({len(hits)}): {key!r}")
    m = hits[nth or 0]
    return m.start(), m.end(), m.group(0)
RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
def split_run_edit(p, old, new, after=None):
    """Trong đoạn p: thay old bằng new (tracked). Nếu old rỗng: chèn new ngay sau chuỗi after."""
    target = old or after
    for m in RUN.finditer(p):
        r = m.group(0)
        # bỏ qua run đã nằm trong ins/del
        pre = p[:m.start()]
        if pre.rfind("<w:del ") > pre.rfind("</w:del>") or pre.rfind("<w:ins ") > pre.rfind("</w:ins>"): continue
        ts = re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", r)
        if len(ts) != 1: continue
        s = html.unescape(ts[0])
        if s.count(target) != 1: continue
        rpr = (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
        open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0)
        i = s.index(target)
        if old:
            a, b = s[:i], s[i + len(old):]
            mid = f'{open_tag}{rpr}{t_el(old, True)}</w:r>'
            out = (f"{open_tag}{rpr}{t_el(a)}</w:r>" if a else "") + dele(mid) + (ins(f"<w:r>{rpr}{t_el(new)}</w:r>") if new else "") + (f"{open_tag}{rpr}{t_el(b)}</w:r>" if b else "")
        else:
            a, b = s[:i + len(after)], s[i + len(after):]
            out = f"{open_tag}{rpr}{t_el(a)}</w:r>" + ins(f"<w:r>{rpr}{t_el(new)}</w:r>") + (f"{open_tag}{rpr}{t_el(b)}</w:r>" if b else "")
        return p[:m.start()] + out + p[m.end():]
    raise SystemExit(f"Không tìm thấy {target!r} trong một run của đoạn: {text_of(p)[:90]!r}")
def edit(key, old, new, after=None, tag=""):
    global doc
    a, b, p = find_para(key)
    doc = doc[:a] + split_run_edit(p, old, new, after) + doc[b:]
    log(f"[{tag}] {'thay' if old else 'chèn'}: {(old or after)[:60]!r} -> {new[:70]!r}")
def ppr_of(p):
    m = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    return m.group(0) if m else "<w:pPr></w:pPr>"
def ppr_ins(ppr, extra_before_rpr=""):
    """pPr của đoạn chèn mới: thêm dấu ins cho dấu đoạn; bỏ sectPr nếu có."""
    ppr = re.sub(r"<w:sectPr.*?</w:sectPr>", "", ppr, flags=re.S)
    if "<w:rPr>" in ppr: return ppr.replace("<w:rPr>", "<w:rPr>" + mark("ins"), 1)
    return ppr.replace("</w:pPr>", f"<w:rPr>{mark('ins')}</w:rPr></w:pPr>")
def lead_rpr(p, bold):
    for r in RUN.findall(p):
        rpr = (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
        if ("<w:b/>" in rpr) == bold and "<w:t" in r: return rpr
    return "<w:rPr><w:b/><w:bCs/></w:rPr>" if bold else ""
def new_para(ppr, parts):
    """parts: list of (text, rpr, yellow)."""
    return f"<w:p>{ppr_ins(ppr)}" + "".join(ins(new_run(t, r, y)) for t, r, y in parts) + "</w:p>"
def insert_after_para(key, xml, tag=""):
    global doc
    a, b, p = find_para(key)
    doc = doc[:b] + xml + doc[b:]
    log(f"[{tag}] chèn khối sau đoạn {key[:50]!r}")

# ---------------- table helpers ----------------
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
TR = re.compile(r"<w:tr(?: [^>]*)?>.*?</w:tr>", re.S)
TC = re.compile(r"<w:tc>.*?</w:tc>", re.S)
def find_table(key):
    hits = [m for m in TBL.finditer(doc) if key in text_of(m.group(0))]
    if len(hits) != 1: raise SystemExit(f"Khóa bảng không duy nhất ({len(hits)}): {key!r}")
    return hits[0]
def build_row(template_row, cells, header=False):
    """Hàng mới (tracked) cùng định dạng với template_row; cells: list[str | list[str]] (nhiều dòng = nhiều đoạn)."""
    open_tag = re.match(r"<w:tr(?: [^>]*)?>", template_row).group(0)
    trpr = (re.search(r"<w:trPr>.*?</w:trPr>", template_row, re.S) or [None])
    trpr = trpr.group(0) if hasattr(trpr, "group") else "<w:trPr></w:trPr>"
    trpr = trpr.replace("</w:trPr>", mark("ins") + "</w:trPr>")
    tcs = TC.findall(template_row)
    if len(tcs) != len(cells): raise SystemExit(f"Số ô không khớp: {len(tcs)} vs {len(cells)}")
    out = [open_tag, trpr]
    for tc, cell in zip(tcs, cells):
        tcpr = re.search(r"<w:tcPr>.*?</w:tcPr>", tc, re.S).group(0)
        p0 = PARA.search(tc).group(0)
        ppr = ppr_of(p0)
        r0 = RUN.search(tc)
        rpr = ""
        if r0: rpr = (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r0.group(0), re.S) or [None, ""])[1]
        else:
            m = re.search(r"<w:pPr>.*?<w:rPr>(.*?)</w:rPr>", p0, re.S)
            rpr = f"<w:rPr>{m.group(1)}</w:rPr>" if m else ""
        lines = cell if isinstance(cell, list) else [cell]
        paras = []
        for line in lines:
            segs = re.split(r"(\[CẦN BỔ SUNG[^\]]*\])", line)
            parts = [(s, rpr, s.startswith("[CẦN BỔ SUNG")) for s in segs if s]
            paras.append(new_para(ppr, parts) if parts else f"<w:p>{ppr_ins(ppr)}</w:p>")
        out.append(f"<w:tc>{tcpr}{''.join(paras)}</w:tc>")
    out.append("</w:tr>")
    return "".join(out)
def insert_row(table_key, after_first_cell, cells, template_index=1, tag=""):
    global doc
    m = find_table(table_key)
    t = m.group(0)
    rows = TR.findall(t)
    target = [r for r in rows if text_of(TC.findall(r)[0]).strip() == after_first_cell]
    if len(target) != 1: raise SystemExit(f"Không thấy hàng {after_first_cell!r}")
    new = build_row(rows[template_index], cells)
    t2 = t.replace(target[0], target[0] + new, 1)
    doc = doc[:m.start()] + t2 + doc[m.end():]
    log(f"[{tag}] chèn hàng sau {after_first_cell!r} trong bảng {table_key[:40]!r}")
def new_table(template_key, widths, header, rows, header_template=0, body_template=1):
    m = find_table(template_key)
    t = m.group(0)
    tblpr = re.search(r"<w:tblPr>.*?</w:tblPr>", t, re.S).group(0)
    tblpr = re.sub(r'<w:tblW w:w="\d+"', f'<w:tblW w:w="{sum(widths)}"', tblpr)
    grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"
    trs = TR.findall(t)
    def fit(row, n):
        """Dùng hàng mẫu, chỉnh số ô và độ rộng theo widths."""
        tcs = TC.findall(row)
        tcs = (tcs + [tcs[-1]] * n)[:n]
        tcs = [re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{w}"', tc, count=1) for tc, w in zip(tcs, widths)]
        head = re.match(r"<w:tr(?: [^>]*)?>(?:<w:tblPrEx>.*?</w:tblPrEx>)?(?:<w:trPr>.*?</w:trPr>)?", row, re.S).group(0)
        return head + "".join(tcs) + "</w:tr>"
    n = len(widths)
    out = [build_row(fit(trs[header_template], n), header)] + [build_row(fit(trs[body_template], n), r) for r in rows]
    return f"<w:tbl>{tblpr}{grid}{''.join(out)}</w:tbl>"

# ====================== P0.2 bìa và phần đầu ======================
edit("Giảng viên hướng dẫn", "hướng dẫn", "giảng dạy", tag="P0.2")
edit("Sinh viên thực hiện", "Sinh", "Học", tag="P0.2")
m = find_table("Chuyên ngành")
t = m.group(0); rows = TR.findall(t)
row_hp = build_row(rows[2], ["Học phần", ": Cơ sở dữ liệu nâng cao (CNTT004)"])
doc = doc[:m.start()] + t.replace(rows[0], row_hp + rows[0], 1) + doc[m.end():]
log("[P0.2] chèn hàng 'Học phần: Cơ sở dữ liệu nâng cao (CNTT004)' đầu bảng bìa")
edit("Họ và tên sinh viên", "sinh", "học", tag="P0.2")

# Lời cam đoan, khai báo AI, bảng phân công: chèn sau bảng chấm của giảng viên (trước ngắt phần sang MỤC LỤC)
_, _, p_title = find_para("MỤC LỤC", nth=0)
title_ppr = ppr_of(p_title)
title_rpr = lead_rpr(p_title, True)
_, _, p_body = find_para("Trong các hệ thống ứng dụng hiện đại")
body_ppr = ppr_of(p_body)
plain_rpr = "<w:rPr><w:color w:val=\"auto\"/></w:rPr>"
bold_rpr = "<w:rPr><w:b/><w:bCs/><w:color w:val=\"auto\"/></w:rPr>"
front = [
    new_para(title_ppr, [("LỜI CAM ĐOAN", title_rpr, False)]),
    new_para(body_ppr, [("[CẦN BỔ SUNG: nội dung lời cam đoan của nhóm học viên Nguyễn Hoàng Dũng và Phạm Quang Huy theo mẫu của Khoa (nếu có), kèm ngày và chữ ký]", plain_rpr, True)]),
    new_para('<w:pPr><w:keepNext/><w:spacing w:before="240"/><w:ind w:firstLine="0"/></w:pPr>', [("Khai báo sử dụng công cụ trí tuệ nhân tạo", bold_rpr, False)]),
    new_para(body_ppr, [("[CẦN BỔ SUNG: xác nhận quy định của Khoa về khai báo việc dùng công cụ AI. Nếu có yêu cầu: ghi công cụ đã dùng, dùng cho phần việc nào và phần nào nhóm đã tự kiểm chứng. Nếu không có yêu cầu: xóa mục này]", plain_rpr, True)]),
    new_para(title_ppr, [("BẢNG PHÂN CÔNG NHIỆM VỤ", title_rpr, False)]),
]
m = find_table("Giảng viên chấm 1")
tbl_pc = new_table("MSV : 23810310338", [700, 2450, 1650, 3020, 1300],
                   ["STT", "Họ và tên học viên", "Mã số", "Nhiệm vụ được giao", "Mức độ hoàn thành"],
                   [["1", "Nguyễn Hoàng Dũng", "23810310338", "[CẦN BỔ SUNG: nhiệm vụ]", "[CẦN BỔ SUNG]"],
                    ["2", "Phạm Quang Huy", "23810310347", "[CẦN BỔ SUNG: nhiệm vụ]", "[CẦN BỔ SUNG]"]])
doc = doc[:m.end()] + "".join(front) + tbl_pc + doc[m.end():]
log("[P0.2] chèn trang Lời cam đoan (kèm mục khai báo AI) và trang Bảng phân công nhiệm vụ, nội dung để [CẦN BỔ SUNG]")

# ====================== P0.3 từ khóa encrypt của $jsonSchema ======================
REF = "[67]"
edit("Khai báo bsonType: &quot;binData&quot;".replace("&quot;", '"'), "", f' Với CSFLE, $jsonSchema còn có từ khóa encrypt: khi một trường được khai báo bằng encrypt, server từ chối mọi thao tác ghi mà giá trị của trường đó không phải BSON Binary subtype 6 {REF}. C5 khai báo ba trường nhạy cảm bằng bsonType: "binData", tức chấp nhận mọi subtype; mục 5.4.3 so hai cách khai báo này bằng thực nghiệm (E20).',
     after="thành ràng buộc do server thực thi.", tag="P0.3 2.4.2")
edit("Validator chỉ kiểm kiểu.", "kiểu.", "hình thức của giá trị.", tag="P0.3 2.4.2")
edit("Nó không biết giá trị nhị phân có phải", " Nó không biết giá trị nhị phân có phải ciphertext hợp lệ hay không.",
     " Bằng bsonType, validator chỉ kiểm kiểu; bằng encrypt, nó kiểm thêm subtype và phần đầu của ciphertext. Server không giữ khóa nên không kiểm được nội dung ciphertext, và không biết ciphertext có thuộc đúng document, đúng trường hay không.", tag="P0.3 2.4.2")
edit("chỉ kiểm kiểu binData; việc giá trị đó", "$jsonSchema chỉ kiểm kiểu binData", "Validator của C5 chỉ kiểm kiểu binData", tag="P0.3 5.1")
edit("Server chấp nhận vì $jsonSchema chỉ kiểm kiểu binData", "vì $jsonSchema chỉ", "vì validator của C5 chỉ", tag="P0.3 5.2.3")
edit("$jsonSchema chấp nhận; decrypt báo lỗi", "$jsonSchema chấp nhận;", '$jsonSchema (bsonType: "binData") chấp nhận;', tag="P0.3 Bảng 5.12")
edit("không phân biệt subtype (WPM1).", "$jsonSchema không phân biệt", 'bsonType: "binData" không phân biệt', tag="P0.3 5.4.3")
edit("MongoDB 8.0 không có toán tử $subtype", "MongoDB 8.0 không có toán tử $subtype; toán tử này chỉ có từ 8.3.",
     f"Đây là giới hạn của cách khai báo, không phải của MongoDB 8.0: từ khóa encrypt của $jsonSchema buộc trường phải là Binary subtype 6 {REF}. Toán tử biểu thức $subtype chỉ có từ 8.3, nhưng không cần cho việc này.", tag="P0.3 5.4.3")

e20 = json.load(open(ROOT / "MongoDB/benchmark/extension/e20/encrypt-validator-probes.json", encoding="utf8"))
assert e20["final"]["countRestored"] and e20["final"]["validatorRestored"] and e20["final"]["leftoverCanaries"] == 0
res = {}
for r in e20["results"]: res.setdefault((r["variant"], r["id"]), []).append(r["outcome"])
for k, v in res.items(): assert len(v) == 2 and len(set(v)) == 1, (k, v)
def cell(variant, pid):
    o = res[(variant, pid)][0]
    return {"RISK_CONFIRMED": "Nhận (2/2)", "REJECTED": "Từ chối, code 121 (2/2)"}[o]
expect = {("encrypt-empty", "WPM1"): "REJECTED", ("encrypt-full", "WPM1"): "REJECTED", ("encrypt-full", "WPM2a"): "REJECTED",
          ("encrypt-full", "WPM3a"): "REJECTED", ("encrypt-full", "WPM4"): "REJECTED"}
for (v, p), o in res.items():
    assert o[0] == expect.get((v, p), "RISK_CONFIRMED"), (v, p, o)  # văn bản dưới đây viết theo đúng mẫu kết quả này
ty = e20["chosenEncryptBsonType"]
_, _, p780 = find_para("Ciphertext giả và CVE-2026-106434.")
_, _, p781 = find_para("245/256 trường hợp trả lại Binary")
_, _, p783 = find_para("Phạm vi của bản quét: chỉ payload 96 byte")
L = ppr_of(p781); N = ppr_of(p780); rN = lead_rpr(p783, False); rB = lead_rpr(p780, True); rL = lead_rpr(p781, False)
block = [
    new_para(N, [("Validator dùng từ khóa encrypt (E20).", rB, False), (f' Để kiểm điều trên, lượt E20 dựng lại C5 với dữ liệu mới, lần lượt áp ba validator bằng collMod và chạy lại các phép thử WPM với application_user và hr_manager, chỉ trên canary (Bảng PL.5, Phụ lục D). Ba validator chỉ khác nhau ở ba trường nhạy cảm: bsonType: "binData" như C5; encrypt: {{}} không kèm tham số; và encrypt kèm keyId, algorithm và bsonType như ví dụ trong tài liệu MongoDB {REF}, với bsonType lấy từ byte kiểu gốc của ciphertext đã seed ({ty["citizenId"]} cho citizenId và bankAccount, {ty["salary"]} cho salary). Với cả ba validator, server vẫn nhận bản ghi mang ciphertext thật do ứng dụng tạo. Kết quả giống nhau ở hai tài khoản:', rN, False)]),
    new_para(L, [("Cả hai cách khai báo bằng encrypt đều làm server từ chối WPM1 (code 121). Lỗ hổng ghi BinData không phải subtype 6 được đóng ở server.", rL, False)]),
    new_para(L, [('Chỉ khi encrypt kèm bsonType, server mới từ chối thêm WPM2a (subtype 6 giả, byte đầu 0xFF) và hai phép tráo khác kiểu WPM3a, WPM4 (salary nhận ciphertext của citizenId). Với encrypt: {}, các phép này vẫn được thực hiện như với bsonType: "binData".', rL, False)]),
    new_para(L, [("Không cách khai báo nào chặn được ciphertext giả có phần đầu hợp lệ (WPM2c: byte đầu 2, keyId thật, byte kiểu gốc đúng, phần còn lại ngẫu nhiên), tráo giữa hai trường cùng kiểu (WPM3c: citizenId và bankAccount) hay chép ciphertext salary giữa hai document (WPM3b). Với WPM2c, bước giải mã phía client báo lỗi HMAC validation failure.", rL, False)]),
    new_para(ppr_of(p783), [("Như vậy, từ khóa encrypt nâng validator từ kiểm kiểu lên kiểm hình thức của ciphertext, nhưng không thay được kiểm toàn vẹn ở ứng dụng. E20 không tách được WPM2a bị từ chối vì byte đầu hay vì byte kiểu gốc, và chưa thử ciphertext mang keyId không có trong key vault. Sau lượt đo, validator được trả về như lúc seed; số document là 10.000 trước và sau mỗi biến thể, không còn canary.", rN, False)]),
]
insert_after_para("$merge (WPM4). Phép thử dùng đúng các quyền ghi", "".join(block), tag="P0.3 5.4.3")
edit("Đã quan sát trên canary (E15: WPM1, 2/2)", "", "; E20: encrypt chặn WPM1, không chặn ciphertext giả có phần đầu hợp lệ và tráo cùng kiểu", after="(E15: WPM1, 2/2)", tag="P0.3 Bảng 5.13")
a, b, p = find_para("Mã hóa bắt buộc qua lớp ghi của ứng dụng; quyền ghi tối thiểu. $subtype")
p2 = split_run_edit(p, "$subtype chỉ có từ 8.3.", "Toán tử biểu thức $subtype chỉ có từ 8.3.")
p2 = split_run_edit(p2, "Mã hóa bắt buộc", 'Khai báo trường bằng encrypt kèm bsonType thay cho bsonType: "binData" (E20); mã hóa bắt buộc')
doc = doc[:a] + p2 + doc[b:]
log("[P0.3 Bảng 5.13] thêm biện pháp encrypt kèm bsonType; '$subtype' -> 'Toán tử biểu thức $subtype'")
edit("Tổng hợp 5.4.3.", "", ' Thay bsonType: "binData" bằng từ khóa encrypt kèm bsonType chỉ dời ranh giới này một phần: server chặn thêm bản ghi không phải subtype 6, ciphertext giả có byte đầu 0xFF và các phép tráo khác kiểu, nhưng vẫn nhận ciphertext giả có phần đầu hợp lệ và các phép tráo cùng kiểu (E20).',
     after="khi dùng $jsonSchema và một DEK chung.", tag="P0.3 5.4.3")
edit("Tổng hợp 5.4.3.", "ba khuyến nghị: quyền ghi tối thiểu", "bốn khuyến nghị: khai báo các trường mã hóa bằng encrypt, quyền ghi tối thiểu", tag="P0.3 5.4.3")
edit("Mã hóa giữ bí mật của giá trị nhưng tự nó", "", ' Khai báo validator bằng từ khóa encrypt kèm bsonType, thay cho bsonType: "binData" như C5, chặn thêm được bản ghi không phải ciphertext và ciphertext sai kiểu, nhưng không chặn được ciphertext giả có phần đầu hợp lệ hay phép tráo ciphertext cùng kiểu (E20).',
     after="không bảo đảm giá trị nằm đúng chỗ.", tag="P0.3 Kết luận")
a, b, p = find_para("Giữ quyền ghi ở mức tối thiểu và kiểm tra dữ liệu sau khi giải mã.")
s_last = text_of(p).rstrip()[-30:]
doc = doc[:a] + split_run_edit(p, "", ' Ở server, khai báo các trường mã hóa bằng từ khóa encrypt kèm bsonType trong $jsonSchema thay cho bsonType: "binData" (E20).', after=s_last) + doc[b:]
log("[P0.3 Khuyến nghị] thêm câu khai báo encrypt kèm bsonType")
_, _, p66 = find_para("[66] MongoDB Inc.")
rr = [(re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1] for r in RUN.findall(p66)]
ref = new_para(ppr_of(p66), [("[67] MongoDB Inc., “CSFLE Server-Side Schema Enforcement,” ", rr[0], False), ("MongoDB Database Manual v8.0", rr[1], False),
                             (". [Online]. Available: https://www.mongodb.com/docs/v8.0/core/csfle/reference/server-side-schema/ (truy cập 19/12/2026).", rr[2], False)])
insert_after_para("[66] MongoDB Inc.", ref, tag="P0.3 TLTK")

# Bảng PL.5 ở Phụ lục D
_, _, cap4 = find_para("Bảng PL.4. Độ trễ đuôi", nth=1)  # nth=0 là dòng trong danh mục bảng
assert "Caption" in cap4
cap5 = re.sub(r"<w:bookmark(Start|End)[^>]*/>", "", cap4)
cap5 = re.sub(r"\\r \d+ ", "", cap5)  # PL.5 tiếp nối SEQ, không đặt lại số
assert "SEQ Bảng" in cap5
cap5_runs = RUN.findall(cap5)
pieces = []
for r in cap5_runs:
    tt = text_of(r)
    if tt.startswith(". "): r = r.replace(re.search(r"<w:t(?: [^>]*)?>[^<]*</w:t>", r).group(0), t_el(". Phép thử ghi trên C5 với ba cách khai báo ba trường nhạy cảm trong $jsonSchema (E20)"))
    if tt.strip() == "4": r = r.replace(re.search(r"<w:t(?: [^>]*)?>[^<]*</w:t>", r).group(0), t_el("5"))
    pieces.append(r)
cap5_xml = f"<w:p>{ppr_ins(ppr_of(cap5))}" + ins("".join(pieces)) + "</w:p>"
_, _, note4 = find_para("Ghi chú Bảng PL.4.")
PROBES = [("CTRL", "Insert canary với ciphertext thật do ứng dụng tạo"), ("WPM1", "Insert BinData subtype 0 vào ba trường"),
          ("WPM2a", "Ghi đè salary bằng subtype 6 giả, byte đầu 0xFF"), ("WPM2c", "Ghi đè salary bằng subtype 6 giả có phần đầu hợp lệ"),
          ("WPM3a", "salary ← citizenId trong một document (khác kiểu)"), ("WPM3c", "citizenId ↔ bankAccount trong một document (cùng kiểu)"),
          ("WPM3b", "Chép ciphertext salary của A sang B"), ("WPM4", "$merge: salary ← citizenId trên 2 canary")]
tbl5 = new_table("WPM2b", [1050, 3070, 1600, 1600, 1800],
                 ["ID", "Phép thử", 'bsonType: "binData"', "encrypt: {}", "encrypt kèm keyId, algorithm, bsonType"],
                 [[pid, desc, cell("binData", pid), cell("encrypt-empty", pid), cell("encrypt-full", pid)] for pid, desc in PROBES])
n4 = [(re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1] for r in RUN.findall(note4)]
assert "<w:i/>" in n4[0] and "<w:i/>" not in n4[1]
note5 = new_para(ppr_of(note4), [("Ghi chú Bảng PL.5.", n4[0], False),
    (f' Nguồn: extension/e20/encrypt-validator-probes.json [E20]. C5 dựng mới, MongoDB {e20["server"]["version"]} Community (buildInfo.modules rỗng). "Nhận" là server thực hiện thao tác (RISK_CONFIRMED trong tệp; với CTRL đây là kết quả mong đợi); (2/2) là cả application_user và hr_manager. Kiểu gốc của bsonType lấy từ byte 17 của ciphertext đã seed: citizenId và bankAccount là {ty["citizenId"]}, salary là {ty["salary"]} (10.000/10.000 document). WPM2c: subtype 6, byte 0 = 2, byte 1–16 là keyId thật, byte 17 là kiểu {ty["salary"]}, phần còn lại ngẫu nhiên. Sau lượt đo, validator được trả về như lúc seed; số document 10.000 trước và sau mỗi biến thể.', n4[1], False)])
insert_after_para("Ghi chú Bảng PL.4.", cap5_xml + tbl5 + note5, tag="P0.3 Bảng PL.5")
edit("Bảng PL.4 bổ sung cho Bảng 4.2 và 4.3", "", " Bảng PL.5 là số liệu chi tiết của lượt E20 ở mục 5.4.3.", after="ở mục 4.2.", tag="P0.3 Phụ lục D")

# ====================== P0.4 CI của RBAC, Hình 5.2 ======================
edit("Với TLS và RBAC, mới có xu hướng", " và RBAC", "", tag="P0.4 Tiểu kết C5")
edit("Với TLS, mới có xu hướng", "(CI95 cấp lớp không chứa 0)", "(CI95 theo khối của trung vị cấp lớp là [1,34; 7,31]%, không chứa 0)", tag="P0.4 Tiểu kết C5")
edit("Với TLS, mới có xu hướng", "", " Với RBAC, CI95 theo khối là [−1,91; 2,84]% và chứa 0, 0/8 workload có ý nghĩa (mục 5.3.3), nên dữ liệu RCBD không ủng hộ vế này cho RBAC.", after="nên chưa đủ để nói vế này được ủng hộ.", tag="P0.4 Tiểu kết C5")
edit("Ghi chú Hình 5.2.", "Thanh CI của RCBD trong hình là bootstrap qua 8 workload của script gốc; CI bootstrap theo khối nằm ở Bảng 5.7.",
     'Thanh CI của RCBD là CI95 bootstrap theo khối (E18: rút lại 20 khối có hoàn lại, 10.000 lần), trùng với cột "CI95 theo khối" của Bảng 5.7. Thanh CI của benchmark gốc là bootstrap qua 16 tổ hợp của script phân tích gốc (E1-TK).', tag="P0.4 Hình 5.2")
edit("Ghi chú Hình 5.2.", "", " Với RBAC, CI theo khối của RCBD chứa 0.", after="không phải ý nghĩa thống kê ở từng workload (mục 5.3.3).", tag="P0.4 Hình 5.2")
# thay ảnh Hình 5.2 (tracked: xóa ảnh cũ, chèn ảnh mới)
png = (ROOT / "hinh_moi/hinh_5_2_chi_phi_theo_lop.png").read_bytes()
w_px, h_px = struct.unpack(">II", png[16:24])
files["word/media/image_v4_hinh_5_2.png"] = png
rels = files["word/_rels/document.xml.rels"].decode("utf8")
rels = rels.replace("</Relationships>", '<Relationship Id="rIdV4Hinh52" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image_v4_hinh_5_2.png"/></Relationships>')
files["word/_rels/document.xml.rels"] = rels.encode("utf8")
mi = re.search(r'<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?descr="Hình 5\.2".*?</w:r>', doc, re.S)
old_run = mi.group(0)
assert old_run.count("<w:drawing>") == 1 and 'r:embed="rId20"' in old_run
cx = int(re.search(r'<wp:extent cx="(\d+)"', old_run).group(1)); cy = round(cx * h_px / w_px)
new_run_xml = re.sub(r'r:embed="rId20"', 'r:embed="rIdV4Hinh52"', old_run)
new_run_xml = re.sub(r'(<wp:extent cx="\d+" cy=")\d+', rf"\g<1>{cy}", new_run_xml)
new_run_xml = re.sub(r'(<a:ext cx="\d+" cy=")\d+', rf"\g<1>{cy}", new_run_xml)
new_run_xml = re.sub(r'<wp:docPr id="\d+"', '<wp:docPr id="1756777400"', new_run_xml)
new_run_xml = re.sub(r'<pic:cNvPr id="\d+"', '<pic:cNvPr id="1756777400"', new_run_xml)
open_tag = re.match(r"<w:r(?: [^>]*)?>", new_run_xml).group(0)
new_run_xml = "<w:r>" + new_run_xml[len(open_tag):]
doc = doc.replace(old_run, dele(old_run) + ins(new_run_xml), 1)
log(f"[P0.4] thay ảnh Hình 5.2 (tracked), ảnh mới {w_px}x{h_px}px, cy={cy}")

# ====================== P0.5 mã lượt chạy ======================
edit("Mỗi lượt thí nghiệm được gán một mã, từ E1 đến E17.", "E17", "E20", tag="P0.5 3.4")
edit("Các thí nghiệm trong báo cáo chạy ở ba đợt", "ba đợt: 22/08, 26/11 và 17/12/2026", "bốn đợt: 22/08, 26/11, 17/12 và 18/12/2026", tag="P0.5 B.2")
edit("E9 đến E15 chạy sau", "", ", E19 và E20", after="E9 đến E15", tag="P0.5 B.2")
PL1 = "Thời điểm (UTC, năm 2026)"
insert_row(PL1, "E9", ["E10", "Phép thử quyền ghi của hr_staff sau khi sửa quyền, script bản 1 (WP1–WP5)", "17/12, 12:24", "Không ghi trong tệp", "— (thay bằng E13)"], tag="P0.5 PL.1")
insert_row(PL1, "E11", ["E12", "Như E10, script bản 2 (thêm WP1b)", "17/12, 13:23", "Không ghi trong tệp", "— (thay bằng E13)"], tag="P0.5 PL.1")
insert_row(PL1, "E13", ["E14", "Quét phản ứng của hàm giải mã, bản 1", "17/12, 13:49", "Ryzen 5 5500U", "— (thay bằng E16)"], tag="P0.5 PL.1")
t0 = e20["generatedAt"]
insert_row(PL1, "E19", ["E20", "Phép thử quyền ghi trên C5 với ba cách khai báo trường nhạy cảm trong $jsonSchema", f"{t0[8:10]}/{t0[5:7]}, {t0[11:16]}", "Ryzen 5 5500U", "2.4.2, 5.4.3, Phụ lục D"], tag="P0.5 PL.1")
insert_row("Tệp hoặc thư mục", "E19", ["E20", "extension/e20/encrypt-validator-probes.json (log .log cùng thư mục; script scripts/extra/run-e20.mjs)"], tag="P0.5 PL.2")

# ====================== P0.1 định dạng toàn văn (không track) ======================
A4W, A4H, TXT = 11906, 16838, 11906 - 1701 - 1134
doc = re.sub(r'<w:pgSz w:w="\d+" w:h="\d+"/>', f'<w:pgSz w:w="{A4W}" w:h="{A4H}"/>', doc)
doc = re.sub(r'<w:pgMar w:top="\d+" w:right="\d+" w:bottom="\d+" w:left="\d+"', '<w:pgMar w:top="1418" w:right="1134" w:bottom="1418" w:left="1701"', doc)
log(f"[P0.1] A4 {A4W}x{A4H}, lề 2,5/2,5/3/2 cm cho {doc.count('<w:sectPr')} section; bề rộng chữ {TXT} twip")
def set_sz(xml, half):
    """Đặt cỡ chữ half (nửa point) cho mọi run và dấu đoạn trong xml."""
    def fix_rpr(rpr):
        rpr = re.sub(r'<w:sz w:val="\d+"/>|<w:szCs w:val="\d+"/>', "", rpr)
        return rpr_add(rpr, f'<w:sz w:val="{half}"/><w:szCs w:val="{half}"/>', before=("<w:highlight",) + AFTER_HL)
    xml = re.sub(r"(<w:r(?: [^>]*)?>)(<w:rPr>.*?</w:rPr>)?", lambda m: m.group(1) + fix_rpr(m.group(2) or ""), xml, flags=re.S)
    xml = re.sub(r"(<w:pPr>(?:(?!</w:pPr>).)*?)(<w:rPr>.*?</w:rPr>)", lambda m: m.group(1) + fix_rpr(m.group(2)), xml, flags=re.S)
    return xml
def scale_table(t, target):
    cur = int(re.search(r'<w:tblW w:w="(\d+)"', t).group(1))
    if cur <= target: return t, False
    f = target / cur
    grid = [int(g) for g in re.findall(r'<w:gridCol w:w="(\d+)"/>', t)]
    new = [round(g * f) for g in grid]; new[-1] += target - sum(new)
    it = iter(new)
    t = re.sub(r'<w:gridCol w:w="\d+"/>', lambda m: f'<w:gridCol w:w="{next(it)}"/>', t)
    t = re.sub(r'<w:tblW w:w="\d+"', f'<w:tblW w:w="{target}"', t)
    t = re.sub(r'<w:tcW w:w="(\d+)" w:type="dxa"/>', lambda m: f'<w:tcW w:w="{round(int(m.group(1)) * f)}" w:type="dxa"/>', t)
    return t, True
stats = {"bảng": 0, "thu_hẹp": 0, "mã": 0}
def fmt_table(m):
    t = m.group(0); txt = text_of(t)
    stats["bảng"] += 1
    t, s = scale_table(t, TXT); stats["thu_hẹp"] += s
    if "Consolas" in t:  # khung mã (Ví dụ): giữ Consolas 10 pt để dòng lệnh không bị ngắt, chỉ chỉnh giãn dòng
        stats["mã"] += 1
    elif "Chuyên ngành" in txt:  # bảng thông tin trên bìa: giữ cỡ chữ của bìa
        pass
    elif "Giảng viên chấm" in txt or "MSV :" in txt or "Nhiệm vụ được giao" in txt:
        t = set_sz(t, 26)
    else:
        t = set_sz(t, 24)
    t = re.sub(r'(<w:spacing [^>]*?)w:line="276"', r'\1w:line="240"', t)
    return t
doc = TBL.sub(fmt_table, doc)
log(f"[P0.1] {stats['bảng']} bảng; thu hẹp {stats['thu_hẹp']} bảng về {TXT} twip; chữ trong bảng 12 pt (phiếu chấm, phân công 13 pt; {stats['mã']} khung mã giữ Consolas 10 pt); giãn dòng trong bảng 1,0")
doc = doc.replace('w:pos="9120"', f'w:pos="{TXT}"')
# chú thích: thêm SEQ cho Bảng 5.14, 5.15 và các Ví dụ
def fld(instr, result, rpr):
    return (f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{rpr}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{rpr}{t_el(result)}</w:r><w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>')
CAPRPR = '<w:rPr><w:color w:val="auto"/></w:rPr>'
for num in ("14", "15"):
    a, b, p = find_para(f"Bảng 5.{num}. ", nth=[k for k, m in enumerate(m for m in PARA.finditer(doc) if f"Bảng 5.{num}. " in text_of(m.group(0))) if text_of(m.group(0)).startswith(f"Bảng 5.{num}. ")][0])
    p2 = re.sub(r'<w:r(?: [^>]*)?><w:rPr><w:noProof/><w:color w:val="auto"/></w:rPr><w:t>' + num + r"</w:t></w:r>",
                lambda m: fld(r"SEQ Bảng \* ARABIC \s 1", num, CAPRPR), p, count=1)
    assert p2 != p; doc = doc[:a] + p2 + doc[b:]
first_pl = True
def add_vidu(m):
    global first_pl
    p = m.group(0)
    if '<w:pStyle w:val="Caption"/>' not in p: return p
    tx = text_of(p)
    mm = re.match(r"Ví dụ (\d+|PL)\.(\d+)\. ", tx)
    if not mm or "<w:instrText" in p: return p
    runs = RUN.findall(p); assert len(runs) == 1, tx
    r = runs[0]; rpr = (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
    head = f"Ví dụ {mm.group(1)}."
    if mm.group(1) == "PL":
        instr = r"SEQ Ví_dụ \* ARABIC \r 1" if first_pl else r"SEQ Ví_dụ \* ARABIC"; first_pl = False
    else:
        instr = r"SEQ Ví_dụ \* ARABIC \s 1"
    new = f"<w:r>{rpr}{t_el(head)}</w:r>" + fld(instr, mm.group(2), rpr) + f"<w:r>{rpr}{t_el(tx[len(head) + len(mm.group(2)):])}</w:r>"
    return p.replace(r, new, 1)
doc = PARA.sub(add_vidu, doc)
log("[P0.1] thêm trường SEQ cho Bảng 5.14, 5.15 và 8 chú thích Ví dụ")
# chú thích hình: chuyển xuống dưới hình
body_start = doc.index("<w:body>") + len("<w:body>")
BLK = re.compile(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>|<w:p(?: [^>]*)?/>|<w:tbl>.*?</w:tbl>", re.S)
segs, pos = [], body_start
for m in BLK.finditer(doc, body_start):
    segs.append(("gap", doc[pos:m.start()])); segs.append(("blk", m.group(0))); pos = m.end()
tail = doc[pos:]
moved = 0
i = 0
while i < len(segs):
    k, x = segs[i]
    if k == "blk" and '<w:pStyle w:val="Caption"/>' in x and text_of(x).startswith("Hình "):
        j = i + 1
        while segs[j][0] == "gap" and not segs[j][1].strip(): j += 1
        if segs[j][0] == "gap": j += 1
        img = segs[j][1]
        if "<w:drawing>" in img:
            img2 = img if "<w:keepNext/>" in img else img.replace("<w:pPr>", "<w:pPr><w:keepNext/>", 1)
            cap2 = x.replace('<w:pStyle w:val="Caption"/>', '<w:pStyle w:val="Caption"/><w:keepNext w:val="0"/>', 1)
            segs[i] = ("blk", img2); segs[j] = ("blk", cap2); moved += 1
            i = j
    i += 1
doc = doc[:body_start] + "".join(x for _, x in segs) + tail
log(f"[P0.1] chuyển {moved} chú thích hình xuống dưới hình")
doc, nlogo = re.subn(r'descr="A blue and white logo[^"]*"', 'descr="Logo Trường Đại học Điện lực"', doc)
assert nlogo >= 1  # docPr và pic:cNvPr
assert "AI-generated" not in doc
log("[P0.2] đổi alt text của logo thành 'Logo Trường Đại học Điện lực'")

# styles: Normal/docDefaults 14 pt, giãn dòng 1,25; Caption màu đen; tab mục lục
st = files["word/styles.xml"].decode("utf8")
dd = re.search(r"<w:docDefaults>.*?</w:docDefaults>", st, re.S).group(0)
dd2 = dd.replace('<w:sz w:val="26"/><w:szCs w:val="26"/>', '<w:sz w:val="28"/><w:szCs w:val="28"/>').replace('w:line="360"', 'w:line="300"')
assert dd2 != dd and 'w:val="28"' in dd2 and 'w:line="300"' in dd2
st = st.replace(dd, dd2)
cap = re.search(r'<w:style [^>]*w:styleId="Caption".*?</w:style>', st, re.S).group(0)
st = st.replace(cap, cap.replace('<w:color w:val="0E2841" w:themeColor="text2"/>', '<w:color w:val="000000"/>'))
st = st.replace('w:pos="9120"', f'w:pos="{TXT}"')
h2c = re.search(r'<w:style [^>]*w:styleId="Heading2Char".*?</w:style>', st, re.S).group(0)
st = st.replace(h2c, h2c.replace('<w:sz w:val="26"/>', '<w:sz w:val="28"/>').replace('<w:szCs w:val="26"/>', '<w:szCs w:val="28"/>'))
files["word/styles.xml"] = st.encode("utf8")
log("[P0.1] docDefaults: Times New Roman 14 pt, giãn dòng 1,25 (line 300); Caption màu đen 000000; tab mục lục ở lề phải mới")
# bật Track Changes
se = files["word/settings.xml"].decode("utf8")
if "<w:trackRevisions/>" not in se:
    nxt = [se.find(t) for t in ("<w:doNotTrackMoves", "<w:doNotTrackFormatting", "<w:documentProtection", "<w:autoFormatOverride", "<w:styleLockTheme", "<w:styleLockQFSet", "<w:defaultTabStop") if se.find(t) >= 0]
    assert nxt
    k = min(nxt); se = se[:k] + "<w:trackRevisions/>" + se[k:]
files["word/settings.xml"] = se.encode("utf8")

files["word/document.xml"] = doc.encode("utf8")
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for n, data in files.items():
        out.writestr(n, data)
Path(DST).with_suffix(".log.txt").write_text("\n".join(LOG), encoding="utf8")
print("ghi", DST, "| số thay đổi tracked (id):", _id[0] - 900000)
