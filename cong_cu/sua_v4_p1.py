"""Nhóm P1 của yêu cầu biên tập ngày 19/12/2026, áp lên bản v4 sau P0 (đầu ra của sua_v3_thanh_v4.py, trước khi Word cập nhật trường).
Thay đổi nội dung được ghi bằng Track Changes (tác giả "Claude"). Riêng việc đánh số lại tài liệu tham khảo theo thứ tự trích dẫn
lần đầu (IEEE) là thay đổi hình thức toàn văn: không track, ánh xạ cũ -> mới ghi vào <out>.refmap.json và nhật ký.
Chạy:  python -X utf8 cong_cu/sua_v4_p1.py <v4_p0.docx> <v4_p1.docx>
Đọc: hinh_moi/hinh_2_1_phan_loai_nosql.png, hinh_2_2_phong_ve_nhieu_lop.png, hinh_3_1_kien_truc_lab.png,
     MongoDB/benchmark/summary/statistical-tests.json, extension/rcbd/rcbd-analysis.json,
     extension/reanalysis/rcbd-robust-effect-size.json, extension/e19/resources.json."""
import html, json, re, struct, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "MongoDB/benchmark"
SRC, DST = sys.argv[1], sys.argv[2]
AUTH, DATE = "Claude", "2026-12-19T00:00:00Z"
_id = [920000]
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
    if not rpr: return f"<w:rPr>{el}</w:rPr>"
    body = rpr[len("<w:rPr>"):-len("</w:rPr>")]
    pos = min([body.find(b) for b in before if body.find(b) >= 0] or [len(body)])
    return f"<w:rPr>{body[:pos]}{el}{body[pos:]}</w:rPr>"
YELLOW = '<w:highlight w:val="yellow"/>'
def new_run(s, rpr="", yellow=False):
    if yellow: rpr = rpr_add(rpr, YELLOW)
    return f"<w:r>{rpr}{t_el(s)}</w:r>"
def fmt(x, nd=2):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn, dấu trừ U+2212."""
    s = f"{abs(x):,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("−" if x < 0 else "") + s

z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")
LOG = []
def log(msg): LOG.append(msg); print(msg)
# <w:lastRenderedPageBreak/> chỉ là gợi ý dàn trang Word ghi lại; bỏ nó để hai w:t liền nhau trong một run gộp được (không đổi nội dung)
doc, n_lrpb = re.subn(r"<w:t(?: [^>]*)?>([^<]*)</w:t><w:lastRenderedPageBreak/><w:t(?: [^>]*)?>([^<]*)</w:t>", r'<w:t xml:space="preserve">\1\2</w:t>', doc)
log(f"[chuẩn bị] gộp {n_lrpb} cặp w:t bị tách bởi lastRenderedPageBreak")

PARA = re.compile(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>|<w:p(?: [^>]*)?/>", re.S)
def find_para(key, nth=None, style=None):
    hits = [m for m in PARA.finditer(doc) if key in text_of(m.group(0)) and (style is None or f'<w:pStyle w:val="{style}"/>' in m.group(0))]
    if nth is None and len(hits) != 1: raise SystemExit(f"Khóa đoạn không duy nhất ({len(hits)}): {key!r}")
    m = hits[nth or 0]
    return m.start(), m.end(), m.group(0)
RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
def rpr_of_run(r): return (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
def split_run_edit(p, old, new, after=None, yellow_marks=True):
    """Trong đoạn p: thay old bằng new (tracked). Nếu old rỗng: chèn new ngay sau chuỗi after.
    Đoạn [CẦN BỔ SUNG...] trong new được tô vàng."""
    target = old or after
    for m in RUN.finditer(p):
        r = m.group(0)
        pre = p[:m.start()]
        if pre.rfind("<w:del ") > pre.rfind("</w:del>") or pre.rfind("<w:ins ") > pre.rfind("</w:ins>"): continue
        ts = re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", r)
        if len(ts) != 1: continue
        s = html.unescape(ts[0])
        if s.count(target) != 1: continue
        rpr = rpr_of_run(r)
        open_tag = re.match(r"<w:r(?: [^>]*)?>", r).group(0)
        i = s.index(target)
        def ins_runs(txt):
            segs = re.split(r"(\[CẦN BỔ SUNG[^\]]*\])", txt) if yellow_marks else [txt]
            return "".join(new_run(x, rpr, x.startswith("[CẦN BỔ SUNG")) for x in segs if x)
        if old:
            a, b = s[:i], s[i + len(old):]
            mid = f'{open_tag}{rpr}{t_el(old, True)}</w:r>'
            out = (f"{open_tag}{rpr}{t_el(a)}</w:r>" if a else "") + dele(mid) + (ins(ins_runs(new)) if new else "") + (f"{open_tag}{rpr}{t_el(b)}</w:r>" if b else "")
        else:
            a, b = s[:i + len(after)], s[i + len(after):]
            out = f"{open_tag}{rpr}{t_el(a)}</w:r>" + ins(ins_runs(new)) + (f"{open_tag}{rpr}{t_el(b)}</w:r>" if b else "")
        return p[:m.start()] + out + p[m.end():]
    raise SystemExit(f"Không tìm thấy {target!r} trong một run của đoạn: {text_of(p)[:90]!r}")
def edit(key, old, new, after=None, tag="", **kw):
    global doc
    a, b, p = find_para(key, **kw)
    doc = doc[:a] + split_run_edit(p, old, new, after) + doc[b:]
    log(f"[{tag}] {'thay' if old else 'chèn'}: {(old or after)[:60]!r} -> {new[:80]!r}")
def ppr_of(p):
    m = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    return m.group(0) if m else "<w:pPr></w:pPr>"
def ppr_ins(ppr):
    ppr = re.sub(r"<w:sectPr.*?</w:sectPr>", "", ppr, flags=re.S)
    if "<w:rPr>" in ppr: return ppr.replace("<w:rPr>", "<w:rPr>" + mark("ins"), 1)
    return ppr.replace("</w:pPr>", f"<w:rPr>{mark('ins')}</w:rPr></w:pPr>")
def new_para(ppr, parts):
    """parts: list of (text, rpr); đoạn [CẦN BỔ SUNG...] tự tô vàng."""
    runs = []
    for t, r in parts:
        for s in re.split(r"(\[CẦN BỔ SUNG[^\]]*\])", t):
            if s: runs.append(new_run(s, r, s.startswith("[CẦN BỔ SUNG")))
    return f"<w:p>{ppr_ins(ppr)}" + "".join(ins(x) for x in runs) + "</w:p>"
def insert_after_para(key, xml, tag="", **kw):
    global doc
    a, b, p = find_para(key, **kw)
    doc = doc[:b] + xml + doc[b:]
    log(f"[{tag}] chèn khối sau đoạn {key[:60]!r}")
def insert_before_para(key, xml, tag="", **kw):
    global doc
    a, b, p = find_para(key, **kw)
    doc = doc[:a] + xml + doc[a:]
    log(f"[{tag}] chèn khối trước đoạn {key[:60]!r}")
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
def insert_after_table(keys, xml, tag=""):
    global doc
    keys = [keys] if isinstance(keys, str) else keys
    key = " + ".join(keys)
    hits = [m for m in TBL.finditer(doc) if all(k in text_of(m.group(0)) for k in keys)]
    if len(hits) != 1: raise SystemExit(f"Khóa bảng không duy nhất ({len(hits)}): {key!r}")
    doc = doc[:hits[0].end()] + xml + doc[hits[0].end():]
    log(f"[{tag}] chèn khối sau bảng chứa {key[:50]!r}")
def del_para(p):
    """Xóa cả đoạn (tracked): bọc từng run trong w:del, đổi w:t/w:instrText sang dạng đã xóa, đánh dấu xóa dấu đoạn."""
    def conv(m):
        r = m.group(0)
        r = re.sub(r"<w:t( [^>]*)?>", r"<w:delText\1>", r).replace("</w:t>", "</w:delText>")
        r = re.sub(r"<w:instrText( [^>]*)?>", r"<w:delInstrText\1>", r).replace("</w:instrText>", "</w:delInstrText>")
        return dele(r)
    body = RUN.sub(conv, p)
    ppr = ppr_of(body)
    ppr2 = ppr.replace("<w:rPr>", "<w:rPr>" + mark("del"), 1) if "<w:rPr>" in ppr else ppr.replace("</w:pPr>", f"<w:rPr>{mark('del')}</w:rPr></w:pPr>")
    return body.replace(ppr, ppr2, 1)
def replace_image(old_rid, png_rel, media_name, new_rid, docpr_id, descr, tag):
    """Thay ảnh (tracked): xóa run ảnh cũ, chèn run ảnh mới cùng bề rộng, chiều cao theo tỷ lệ ảnh mới."""
    global doc
    png = (ROOT / png_rel).read_bytes()
    w_px, h_px = struct.unpack(">II", png[16:24])
    files[f"word/media/{media_name}"] = png
    rels = files["word/_rels/document.xml.rels"].decode("utf8")
    assert f'Id="{new_rid}"' not in rels
    rels = rels.replace("</Relationships>", f'<Relationship Id="{new_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{media_name}"/></Relationships>')
    files["word/_rels/document.xml.rels"] = rels.encode("utf8")
    hits = [m for m in RUN.finditer(doc) if f'r:embed="{old_rid}"' in m.group(0)]
    assert len(hits) == 1, (old_rid, len(hits))
    old_run = hits[0].group(0)
    assert old_run.count("<w:drawing>") == 1
    cx = 5580000
    cy = round(cx * h_px / w_px)
    nr = old_run.replace(f'r:embed="{old_rid}"', f'r:embed="{new_rid}"')
    nr = re.sub(r'<wp:extent cx="\d+" cy="\d+"', f'<wp:extent cx="{cx}" cy="{cy}"', nr)
    nr = re.sub(r'<a:ext cx="\d+" cy="\d+"', f'<a:ext cx="{cx}" cy="{cy}"', nr)
    nr = re.sub(r'<wp:docPr id="\d+"', f'<wp:docPr id="{docpr_id}"', nr)
    nr = re.sub(r'<pic:cNvPr id="\d+"', f'<pic:cNvPr id="{docpr_id}"', nr)
    nr = re.sub(r'(<wp:docPr [^>]*?)descr="[^"]*"', rf'\1descr="{esc(descr)}"', nr)
    nr = re.sub(r'(<pic:cNvPr [^>]*?)descr="[^"]*"', rf'\1descr="{esc(descr)}"', nr)
    open_tag = re.match(r"<w:r(?: [^>]*)?>", nr).group(0)
    nr = "<w:r>" + nr[len(open_tag):]
    doc = doc.replace(old_run, dele(old_run) + ins(nr), 1)
    log(f"[{tag}] thay ảnh {old_rid} -> {media_name} ({w_px}x{h_px}px, cx={cx}, cy={cy})")

# định dạng dùng chung
PLAIN = '<w:rPr><w:color w:val="auto"/></w:rPr>'
BOLD = '<w:rPr><w:b/><w:bCs/><w:color w:val="auto"/></w:rPr>'
_, _, p_body = find_para("Điều khiển đồng thời. WiredTiger điều khiển")
BODY_PPR = ppr_of(p_body)
assert BODY_PPR == '<w:pPr><w:rPr><w:color w:val="auto"/></w:rPr></w:pPr>', BODY_PPR
_, _, p_h2 = find_para("Tổng hợp: từ đặc điểm kiến trúc đến thực nghiệm", style="Heading2")
H2_PPR = ppr_of(p_h2)

# số liệu nguồn
stat = json.load(open(BENCH / "summary/statistical-tests.json", encoding="utf8"))
def st_row(cmp, wid, c): return [t for t in stat["tests"] if t["comparison"] == cmp and t["workloadId"] == wid and t["concurrency"] == c][0]
w9 = {c: st_row("C3/C2", "W9", c) for c in (10, 20)}
assert round(w9[10]["latencyChangePercent"], 2) == 20.56 and round(w9[20]["latencyChangePercent"], 2) == 20.87
l2 = [x for x in stat["layerSummary"] if x["comparison"] == "C2/C1"][0]
assert l2["medianHedgesG"] == 0.373 and l2["repetitionsNeededForMedianEffect"] == 113
rcbd = json.load(open(BENCH / "extension/rcbd/rcbd-analysis.json", encoding="utf8"))
r_w9 = [t for t in rcbd["tests"] if t["comparison"] == "C3/C2" and t["workload"] == "W9c10"][0]
r_w1 = [t for t in rcbd["tests"] if t["comparison"] == "C3/C2" and t["workload"] == "W1c1"][0]
interf17 = [x for x in rcbd["integrity"]["interference"] if x["block"] == 17][0]
assert interf17["config"] == "C3" and interf17["workload"] == "W1c1"
rob = {r["workload"]: r for r in json.load(open(BENCH / "extension/reanalysis/rcbd-robust-effect-size.json", encoding="utf8"))["rows"]}
assert rob["W1c1"]["d"] == 0.303
e19 = json.load(open(BENCH / "extension/e19/resources.json", encoding="utf8"))["table"]
single = [e19[c][w]["p50Ms"] for c in e19 for w in ("W1c1", "W2c1", "W3c1", "W5c1")]
p50_lo, p50_hi = min(single), max(single)
# Bảng 4.4 (throughput ops/s, E1): đọc từ văn bản để không chép tay
t44 = [m for m in TBL.finditer(doc) if "W9 – Concurrent Write" in text_of(m.group(0))][0].group(0)
def tput(clients, cfg):
    for tr in re.findall(r"<w:tr(?: [^>]*)?>.*?</w:tr>", t44, re.S):
        cells = [text_of(tc) for tc in re.findall(r"<w:tc>.*?</w:tc>", tr, re.S)]
        if cells[0].startswith("W9") and cells[1] == str(clients):
            return float(cells[["C0", "C1", "C2", "C3", "C4"].index(cfg) + 2].replace(".", "").replace(",", "."))
tp = {c: 100 * (tput(c, "C3") / tput(c, "C2") - 1) for c in (10, 20)}
log(f"[số liệu] W9 C3/C2 throughput Bảng 4.4: c10 {tp[10]:.2f}%, c20 {tp[20]:.2f}%; E19 p50 một thao tác {p50_lo}–{p50_hi} ms")

# ====================== P1.1 tiểu mục đối chiếu lý thuyết ở Chương 2 ======================
TB, BER = "[68]", "[69]"  # số tạm, được đánh lại ở bước P1.6
sec = [
    new_para(H2_PPR, [("Đối chiếu với lý thuyết toàn vẹn, tương tranh và bảo mật bằng view", PLAIN)]),
    new_para(BODY_PPR, [(f"Ba nhóm khái niệm kinh điển của cơ sở dữ liệu quan hệ giúp đọc đúng các lựa chọn của MongoDB ở trên: ràng buộc toàn vẹn, điều khiển tương tranh theo tiêu chuẩn khả tuần tự, và bảo mật bằng view {TB}.", PLAIN)]),
    new_para(BODY_PPR, [("Toàn vẹn thực thể và toàn vẹn tham chiếu.", BOLD),
        (f" Mô hình quan hệ đòi hỏi khóa chính duy nhất và khác rỗng (toàn vẹn thực thể), và mỗi giá trị khóa ngoại phải trỏ tới một bộ đang tồn tại ở quan hệ được tham chiếu (toàn vẹn tham chiếu); hệ quản trị tự kiểm hai ràng buộc này khi ghi {TB}. MongoDB bảo đảm vế thứ nhất qua trường _id, luôn có mặt và duy nhất trong collection, và cho phép thêm unique index trên khóa nghiệp vụ như ux_employeeCode của employees. MongoDB không có khóa ngoại. Trong SecureHR, employees.departmentId (DEP001–DEP020) trỏ tới departments._id, nhưng server không kiểm department đó có tồn tại hay không. $jsonSchema [34] của C5 chỉ kiểm định dạng ^DEP[0-9]{{3}}$, tức một ràng buộc miền, nên theo định nghĩa của validator, giá trị DEP999 vẫn được nhận; điểm này suy ra từ validator, chưa được chạy thử. Muốn có toàn vẹn tham chiếu, ứng dụng phải tự kiểm: đọc department và ghi employee trong cùng một transaction trên replica set [15], định kỳ dùng $lookup để tìm document mồ côi, hoặc nhúng thông tin department vào employees khi dữ liệu này ít thay đổi (mục 2.1).", PLAIN)]),
    new_para(BODY_PPR, [("Điều khiển tương tranh.", BOLD),
        (f" Lý thuyết kinh điển lấy tính khả tuần tự (serializability) làm tiêu chuẩn đúng cho việc thực hiện đồng thời các giao tác, và giao thức khóa hai pha (two-phase locking) là cách phổ biến để đạt tiêu chuẩn đó {TB}. WiredTiger đi theo hướng khác: thao tác đọc làm việc trên snapshot đa phiên bản (MVCC), còn hai thao tác ghi cùng sửa một document thì một bên gặp write conflict [18]; transaction với read concern \"snapshot\" đọc dữ liệu tại một thời điểm [56]. Cách làm này gần với cô lập snapshot (snapshot isolation), mức cô lập mà Berenson và cộng sự chỉ ra là không tương đương khả tuần tự: hai giao tác cùng đọc một điều kiện rồi ghi vào hai đối tượng khác nhau có thể cùng thành công và làm hỏng ràng buộc (write skew) {BER}. Với ví dụ trên, một transaction kiểm DEP005 tồn tại rồi chèn nhân viên mới, trong khi một transaction khác xóa DEP005; hai bên không ghi chung document nào nên không có write conflict, và nhân viên mới trỏ tới một department đã bị xóa. Muốn chặn, cả hai transaction phải cùng ghi vào document của department đó. Lab chạy mongod standalone, không dùng được transaction (mục 2.2.3), nên đây là phân tích, chưa được thử.", PLAIN)]),
    new_para(BODY_PPR, [("View như một cơ chế bảo mật.", BOLD),
        (f" Trong cơ sở dữ liệu quan hệ, view kết hợp với lệnh GRANT là cơ chế bảo mật kinh điển: người dùng được cấp quyền trên view chứ không trên bảng gốc, nên chỉ thấy các cột và các dòng mà view chọn ra {TB}. MongoDB có cơ chế tương ứng: view chỉ đọc được định nghĩa bằng một aggregation pipeline trên collection nguồn [51], và role có thể cấp find trên view mà không cấp find trên collection nguồn. C5 dùng đúng cách này: hr_staff chỉ đọc được view employees_directory, view không trả về citizenId, salary và bankAccount, còn find trực tiếp trên employees bị từ chối (SEC17 và A3, mục 5.2). Khác với SQL, nơi một số view cập nhật được, view của MongoDB chỉ đọc [51], nên quyền ghi vẫn phải cấp trên chính collection employees; mục 5.2 và 5.4.3 cho thấy quyền ghi này là chỗ còn hở.", PLAIN)]),
]
insert_after_para("Lab dùng CMK cục bộ đặt trong một tệp ở phía client.", "".join(sec), tag="P1.1 Chương 2, mục mới trước 'Tổng hợp'")

# ====================== P1.2 W9 giảm throughput khi bật TLS ======================
w9p = new_para(BODY_PPR, [("Trung vị cấp lớp che một ngoại lệ ở workload ghi đồng thời.", BOLD),
    (f" Ở W9 với 10 và 20 client, throughput của C3 thấp hơn C2 lần lượt {fmt(-tp[10], 1)}% và {fmt(-tp[20], 1)}% ({fmt(tput(10, 'C2'))} → {fmt(tput(10, 'C3'))} và {fmt(tput(20, 'C2'))} → {fmt(tput(20, 'C3'))} ops/s, Bảng 4.4). Độ trễ trung bình tăng tương ứng +{fmt(w9[10]['latencyChangePercent'])}% và +{fmt(w9[20]['latencyChangePercent'])}% (Hình 4.6; Welch p = {fmt(w9[10]['welchP'], 3)} và {fmt(w9[20]['welchP'], 3)}; Hedges' g = {fmt(w9[10]['hedgesG'])} và {fmt(w9[20]['hedgesG'])}), nhưng không còn ý nghĩa sau Holm (p Holm = {fmt(w9[10]['holmP'], 0)} và {fmt(w9[20]['holmP'], 3)}) (E1-TK). Con số TLS +3,08% là trung vị của 16 tổ hợp nên không phản ánh hai tổ hợp này. Có hai giả thuyết: chi phí bắt tay TLS khi pool mở thêm kết nối cho nhiều client, hoặc việc mã hóa và giải mã bản ghi TLS tranh 2 CPU của container với việc ghi. Cả hai chưa được kiểm. RCBD chỉ đo W9 với 10 client; ở đó p50 của C3 cao hơn C2 +{fmt(r_w9['latencyChangePercent'])}% (CI95 [{fmt(r_w9['ci95LowPercent'])}; {fmt(r_w9['ci95HighPercent'])}]%, Wilcoxon p = {fmt(r_w9['wilcoxonP'], 3)}, p Holm = {fmt(r_w9['holmP'], 0)}) (E2), cùng hướng nhưng chưa đủ để kết luận.", PLAIN)])
insert_after_para("Vì vậy các con số", w9p, tag="P1.2 4.3.3")
edit("RQ2 – Mỗi lớp tốn bao nhiêu", "", " Trung vị này che một ngoại lệ: ở W9 với 10 và 20 client, throughput giảm khoảng 17% khi bật TLS (Bảng 4.4); mức giảm chưa có ý nghĩa sau Holm và chưa rõ nguyên nhân (mục 4.3.3).",
     after="TLS tăng khoảng 3–4% ở cả hai thí nghiệm nhưng chưa có ý nghĩa ở từng workload.", tag="P1.2 Kết luận")

# ====================== P1.3 mức nền của máy Ryzen và hiệu ứng pha loãng ======================
d_us = round(1000 * (r_w1["treatmentP50Ms"] - r_w1["baselineP50Ms"]))
pct_rcbd = 100 * (r_w1["treatmentP50Ms"] / r_w1["baselineP50Ms"] - 1)
base_e19 = e19["C2"]["W1c1"]["p50Ms"]
pct_e19 = 100 * (d_us / 1000) / base_e19
assert d_us == 22 and round(pct_rcbd) == 5 and round(pct_e19) == 1
edit("Mức tuyệt đối khác giữa hai thí nghiệm.", "",
     f" E19 chạy trên chính máy Ryzen của benchmark gốc, với thứ tự cấu hình ngẫu nhiên trong 10 khối, và vẫn cho p50 từ {fmt(p50_lo)} đến {fmt(p50_hi)} ms ở các workload một thao tác W1, W2, W3, W5 (extension/e19/resources.json). Như vậy mức nền khoảng 2 ms gắn với máy đo, gồm cả đường kết nối qua Docker Desktop trên máy đó, chứ không do thứ tự chạy cố định của E1; E19 không tách được phần do CPU và phần do đường mạng. Mức nền lớn làm loãng tỷ lệ phần trăm: cùng một chi phí tuyệt đối chiếm tỷ lệ nhỏ hơn khi thao tác nền chậm hơn. Ở W1 của RCBD, p50 của C3 hơn C2 khoảng {d_us} µs ({fmt(r_w1['baselineP50Ms'], 4)} so với {fmt(r_w1['treatmentP50Ms'], 4)} ms, trung vị qua 20 khối), tức khoảng +{round(pct_rcbd)}%; cộng {d_us} µs vào p50 {fmt(base_e19)} ms của C2 ở E19 thì chỉ còn khoảng +{round(pct_e19)}%. Với nền khoảng 2,2 ms, chi phí vài chục micro giây của RBAC hay TLS chỉ còn vài phần trăm, nhỏ hơn nhiều so với MDE khoảng 16% của hai lớp này ở E1 (mục 4.3.3), nên không tách được khỏi nhiễu ở từng workload. Pha loãng không giải thích được việc ước lượng RBAC của E1 (+4,04%) lớn hơn của RCBD (+0,76%): nếu chỉ có pha loãng, tỷ lệ ở máy có nền cao phải nhỏ hơn. Mục 5.4.1 xét các nguồn khác của chênh lệch này.",
     after="nên không quy chênh lệch này riêng cho phần cứng.", tag="P1.3 5.3.3")

# ====================== P1.4 lặp giả, cỡ hiệu ứng vững, công thức 113 ======================
a, b, p_lop = find_para("Cấp lớp: trung vị của 16")
insert_after_para("Cấp lớp: trung vị của 16", new_para(ppr_of(p_lop), [("Giới hạn của cấp lớp:", BOLD if "<w:b/>" in p_lop else PLAIN),
    (" 16 tổ hợp không phải 16 mẫu độc lập. Chúng dùng chung container, dataset, thứ tự cấu hình và khoảng thời gian chạy; bốn mức client của W8 và W9 lại là cùng một loại thao tác. Một nhiễu chung, chẳng hạn trôi theo thời gian, đẩy nhiều tổ hợp cùng hướng, nên CI bootstrap và giá trị p của kiểm định dấu, Wilcoxon ở cấp lớp có thể hẹp và nhỏ hơn thực tế (lặp giả, pseudo-replication). Các số cấp lớp vì vậy chỉ được đọc là mô tả xu hướng cùng chiều. Chương 5 xử lý điểm này bằng cách lấy mẫu lại theo khối (E18).", PLAIN)]), tag="P1.4 4.3.2")
edit("Muốn phát hiện g ≈ 0,37 với công suất 80%", "", " (n = ⌈2(z₀,₉₇₅ + z₀,₈₀)²/g²⌉ với g = 0,373 là trung vị Hedges' g của 16 tổ hợp C2/C1, xấp xỉ chuẩn, α = 0,05 hai phía; hàm requiredSampleSize trong scripts/lib/inferential.mjs, E1-TK). Nếu làm tròn g thành 0,37, công thức cho 115; dùng phân phối t thay cho xấp xỉ chuẩn cho 114–116",
     after="cần khoảng 113 lần lặp mỗi nhóm", tag="P1.4 4.3.3")
_, _, n57 = find_para("Ghi chú Bảng 5.7.")
n57r = [rpr_of_run(r) for r in RUN.findall(n57)]
if len(n57r) == 1: n57r = n57r * 2  # ghi chú Bảng 5.7 là một run 12 pt
note58 = new_para(ppr_of(n57), [("Ghi chú Bảng 5.8.", n57r[0]),
    (f" Cột cuối là cỡ hiệu ứng d = trung bình / độ lệch chuẩn của ln(p50 sau / p50 trước) qua 20 khối (E2). Ở W1, d = {fmt(rob['W1c1']['d'])} nhỏ so với 19/20 khối tăng vì một lần đo nhiễu: ở khối {interf17['block']}, p50 của C3 là {fmt(interf17['p50Ms'], 3)} ms, gấp {fmt(interf17['factor'])} lần mức điển hình {fmt(interf17['typicalP50Ms'], 3)} ms (danh sách nhiễu của E2), làm ln tỷ số của khối này bằng {fmt(rob['W1c1']['block17LnRatio'])} và kéo độ lệch chuẩn lên. Cỡ hiệu ứng vững trung vị / (1,4826 × MAD) của ln tỷ số, tính lại trên raw/ của E2 (extension/reanalysis/rcbd-robust-effect-size.json), là {fmt(rob['W1c1']['dRobust'])} ở W1, {fmt(rob['W5c1']['dRobust'])} ở W5, {fmt(rob['W7c1']['dRobust'])} ở W7 và {fmt(rob['W10c1']['dRobust'])} ở W10; bỏ riêng khối 17 thì d của W1 là {fmt(rob['W1c1']['dExcludingBlock17'])}. Các giá trị p không đổi vì Wilcoxon dựa trên thứ hạng.", n57r[1])])
insert_after_table(["W1 Insert", "Cỡ hiệu ứng", "Khối tăng"], note58, tag="P1.4 Bảng 5.8")

# ====================== P1.5 sơ đồ ======================
replace_image("rId10", "hinh_moi/hinh_2_1_phan_loai_nosql.png", "image_v4_hinh_2_1.png", "rIdV4Hinh21", 1756777401, "Hình 2.1. Phân loại khái quát các mô hình NoSQL", "P1.5 Hình 2.1")
replace_image("rId11", "hinh_moi/hinh_2_2_phong_ve_nhieu_lop.png", "image_v4_hinh_2_2.png", "rIdV4Hinh22", 1756777402, "Hình 2.2. Mô hình phòng vệ nhiều lớp", "P1.5 Hình 2.2")
replace_image("rId12", "hinh_moi/hinh_3_1_kien_truc_lab.png", "image_v4_hinh_3_1.png", "rIdV4Hinh31", 1756777403, "Hình 3.1. Kiến trúc môi trường thực nghiệm", "P1.5 Hình 3.1")
edit("Các cơ chế trên bù cho nhau theo nguyên tắc phòng vệ nhiều lớp", "", " Lớp này nằm ở phía client: driver mã hóa trường nhạy cảm trước khi dữ liệu đi qua TLS, nên cả đường truyền lẫn server chỉ thấy ciphertext.",
     after="Mã hóa cấp trường bảo vệ dữ liệu ngay cả khi server bị đọc.", tag="P1.5 2.5")
edit("Phía server là một mongod standalone", "", " Khi cần mã hóa hoặc giải mã, driver đọc DEK đã bọc từ key vault qua chính kết nối tới server, rồi giải bọc bằng CMK ở client.",
     after="nó không có CMK.", tag="P1.5 3.1.2")
edit("Phía client là Node.js runner chạy trực tiếp", "", " C5 (Chương 5) dùng lại đúng các thành phần mã hóa này.", after="và khóa chủ (CMK) nằm ở phía này.", tag="P1.5 3.1.2")
# bỏ Hình 5.3 (trùng Bảng 5.10): xóa đoạn ảnh và chú thích (tracked)
hits = [m for m in PARA.finditer(doc) if 'r:embed="rId21"' in m.group(0)]
assert len(hits) == 1
a, b, p_img = hits[0].start(), hits[0].end(), hits[0].group(0)
doc = doc[:a] + del_para(p_img) + doc[b:]
a, b, p_cap = find_para("Ma trận tấn công thực nghiệm trên sáu cấu hình", style="Caption")
assert "SEQ Hình" in p_cap
doc = doc[:a] + del_para(p_cap) + doc[b:]
log("[P1.5 Hình 5.3] xóa ảnh và chú thích Hình 5.3 (tracked); số liệu giữ ở Bảng 5.10")
edit("→ 6 → 9 từ C0 đến C5 (Hình 5.3)", "(Hình 5.3)", "(Bảng 5.10)", tag="P1.5 5.4.2")

# ====================== P1.6 cách tìm tài liệu ở 1.3.4 ======================
_, _, p266 = find_para("Trong phạm vi tìm kiếm của nhóm, chưa có công trình bình duyệt")
insert_before_para("Trong phạm vi tìm kiếm của nhóm, chưa có công trình bình duyệt", new_para(ppr_of(p266), [(
    "Các công trình ở mục 1.3 được tìm trên [CẦN BỔ SUNG: tên các cơ sở dữ liệu học thuật đã tra cứu] với các từ khóa [CẦN BỔ SUNG: các từ khóa tìm kiếm]. Nhận định về khoảng trống dưới đây chỉ xét công trình bình duyệt giai đoạn 2018–2025 [CẦN BỔ SUNG: thời điểm tìm kiếm và tiêu chí chọn hoặc loại công trình]. Tài liệu kỹ thuật về cơ chế của MongoDB lấy từ MongoDB Database Manual bản 8.0.", PLAIN)]), tag="P1.6 1.3.4")

# ====================== P1.7 Bảng PL.1 và kho mã ======================
edit("Ghi chú Bảng PL.1.", "E10, E12 và E14 là các lượt trung gian, được thay bằng E13 và E16.",
     "E10, E12 và E14 là các lượt trung gian, giữ trong extension/_archive/ (Bảng PL.2). E10 (script bản 1) chạy 5 phép WP1–WP5 với hr_staff; cả 5 bị từ chối với thông báo \"not authorized\", tệp không phân loại mã lỗi và không ghi máy đo. E12 (bản 2) thêm WP1b; cả 6 phép bị từ chối với code 13, ciphertext giả có byte đầu 0x00. E13 thay cả hai vì mở rộng lên 12 phép, phân loại theo mã lỗi 13, 121 và 166, dùng byte đầu 0xFF, dọn canary trong khối finally và ghi tên máy; kết luận không đổi: mọi phép ghi của hr_staff đều bị từ chối. E14 cho cùng số đếm với E16 (245 trả lại, 11 báo lỗi trên 256 giá trị byte đầu, ở cả deterministic và random) nhưng chỉ ghi \"PASSTHROUGH\", chưa so byte đầu ra với đầu vào; E16 thêm SHA-256 của đầu vào và đầu ra, và xác nhận cả 245 trường hợp trả lại nguyên vẹn (PASSTHROUGH_IDENTICAL).",
     tag="P1.7 PL.1")
insert_after_para("Chạy các lệnh trong thư mục MongoDB.", new_para(BODY_PPR, [(
    "Mã nguồn, script và tệp kết quả nằm trong kho https://github.com/ng-dung12055/CSDLNC-MongoDB-Security. Commit d264ce2 chứa mã và kết quả của E1–E19. Script và kết quả của E20, script tính cỡ hiệu ứng vững ở Bảng 5.8 và bản v4 của báo cáo chưa có trên kho [CẦN BỔ SUNG: mã commit sau khi đẩy bản v4 lên kho]. Kho không chứa tệp .env, khóa riêng, CMK cục bộ và khóa của chứng chỉ.", PLAIN)]), tag="P1.7 B.1")

# ====================== tài liệu tham khảo mới ======================
_, _, p33 = find_para("[33] C. Wohlin")
r33 = [rpr_of_run(r) for r in RUN.findall(p33)]
_, _, p24 = find_para("[24] A. Georges")
r24 = [rpr_of_run(r) for r in RUN.findall(p24)]
refs_new = new_para(ppr_of(p33), [("[68] Hồ Thuần và Hồ Cẩm Hà, ", r33[0]), ("Các hệ cơ sở dữ liệu: Lý thuyết và thực hành", r33[1]), (". NXB Giáo Dục, 2009.", r33[2])]) + \
           new_para(ppr_of(p24), [("[69] H. Berenson, P. Bernstein, J. Gray, J. Melton, E. O’Neil, and P. O’Neil, “A Critique of ANSI SQL Isolation Levels,” in ", r24[0]), ("Proc. ACM SIGMOD", r24[1]), (", 1995, pp. 1–10, doi: 10.1145/223784.223785.", r24[2])])
insert_after_para("[67] MongoDB Inc., “CSFLE Server-Side Schema Enforcement", refs_new, tag="P1.1 TLTK")

# ====================== P1.6 đánh số lại theo thứ tự trích dẫn lần đầu (không track) ======================
import os
SKIP_RENUM = os.environ.get("P1_SKIP_RENUM") == "1"  # chỉ để kiểm: bản không đánh số lại phải qua validate --author
h_ref = find_para("DANH MỤC TÀI LIỆU THAM KHẢO", style="Heading1")
h_next = find_para("PHỤ LỤC A. CẤU HÌNH THAM KHẢO CHO LAB", style="Heading1")
R0, R1 = h_ref[1], h_next[0]
CIT = re.compile(r"\[(\d+)\]")
def run_iter(segment_start, segment_end):
    for m in RUN.finditer(doc, segment_start, segment_end):
        yield m
def is_code(run): return "Consolas" in rpr_of_run(run)
order = []
code_hits = []
for s0, s1 in ((0, R0), (R1, len(doc))):
    for m in run_iter(s0, s1):
        r = m.group(0)
        for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", r):
            for n in CIT.findall(html.unescape(t)):
                if is_code(r): code_hits.append(n); continue
                if int(n) not in order: order.append(int(n))
assert not code_hits, f"Có [n] trong khung mã: {code_hits}"
ref_paras = [m for m in PARA.finditer(doc, R0, R1) if re.match(r"\[\d+\] ", text_of(m.group(0)))]
listed = [int(re.match(r"\[(\d+)\]", text_of(m.group(0))).group(1)) for m in ref_paras]
assert sorted(listed) == list(range(1, len(listed) + 1)), listed
assert sorted(order) == sorted(listed), (set(order) ^ set(listed))
mapping = {old: new for new, old in enumerate(order, 1)}
# thay trong w:t và w:delText ngoài danh mục; sắp xếp nhóm "[a], [b]" tăng dần
GROUP = re.compile(r"\[\d+\](?:, \[\d+\])+")
def renum_text(s):
    s = CIT.sub(lambda m: f"[{mapping[int(m.group(1))]}]", s)
    return GROUP.sub(lambda m: ", ".join(f"[{n}]" for n in sorted(int(x) for x in CIT.findall(m.group(0)))), s)
def renum_runs(segment):
    def fix_run(m):
        r = m.group(0)
        if is_code(r): return r
        def fix_t(x):
            t = html.unescape(x.group(2))
            return x.group(0) if not CIT.search(t) else x.group(1) + esc(renum_text(t)) + x.group(3)
        return re.sub(r"(<w:(?:t|delText)(?: [^>]*)?>)([^<]*)(</w:(?:t|delText)>)", fix_t, r)
    return RUN.sub(fix_run, segment)
ref_block = doc[R0:R1]
# danh mục: đổi số đầu mục và sắp lại theo số mới
rp = [m for m in PARA.finditer(ref_block) if re.match(r"\[\d+\] ", text_of(m.group(0)))]
first, last = rp[0].start(), rp[-1].end()
between = PARA.sub("", ref_block[first:last]).strip()
assert between == "", "Có nội dung khác chen giữa các mục tài liệu"
assert all("<w:sectPr" not in m.group(0) for m in rp)
items = []
for m in rp:
    p = m.group(0)
    old = int(re.match(r"\[(\d+)\]", text_of(p)).group(1))
    new = mapping[old]
    p2 = re.sub(r"(<w:t(?: [^>]*)?>)\[" + str(old) + r"\]", lambda x: x.group(1) + f"[{new}]", p, count=1)
    assert p2 != p
    items.append((new, p2))
items.sort()
ref_block2 = ref_block[:first] + "".join(p for _, p in items) + ref_block[last:]
if not SKIP_RENUM: doc = renum_runs(doc[:R0]) + ref_block2 + renum_runs(doc[R1:])
# kiểm lại: thứ tự xuất hiện lần đầu phải là 1, 2, 3, ...
h_ref = find_para("DANH MỤC TÀI LIỆU THAM KHẢO", style="Heading1"); h_next = find_para("PHỤ LỤC A. CẤU HÌNH THAM KHẢO CHO LAB", style="Heading1")
R0, R1 = h_ref[1], h_next[0]
order2 = []
for s0, s1 in ((0, R0), (R1, len(doc))):
    for m in run_iter(s0, s1):
        for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", m.group(0)):
            for n in CIT.findall(html.unescape(t)):
                if int(n) not in order2: order2.append(int(n))
assert SKIP_RENUM or order2 == list(range(1, len(order2) + 1)), order2
listed2 = [int(re.match(r"\[(\d+)\]", text_of(m.group(0))).group(1)) for m in PARA.finditer(doc, R0, R1) if re.match(r"\[\d+\] ", text_of(m.group(0)))]
assert SKIP_RENUM or listed2 == list(range(1, len(listed2) + 1))
log(f"[P1.6 TLTK] đánh số lại {len(mapping)} tài liệu theo thứ tự trích dẫn lần đầu (không track); {sum(1 for k, v in mapping.items() if k != v)} số thay đổi")
Path(DST).with_suffix(".refmap.json").write_text(json.dumps({str(k): v for k, v in sorted(mapping.items())}, ensure_ascii=False, indent=1), encoding="utf8")

files["word/document.xml"] = doc.encode("utf8")
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for n, data in files.items():
        out.writestr(n, data)
Path(DST).with_suffix(".log.txt").write_text("\n".join(LOG), encoding="utf8")
print("ghi", DST, "| số id tracked đã dùng:", _id[0] - 920000)
