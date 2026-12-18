"""Ghép các bản thảo .md thành báo cáo Word theo mẫu bản Định dạng.
Chạy từ thư mục gốc:  python -X utf8 cong_cu/ghep_word.py  (sau đó cập nhật mục lục bằng Word)."""
import copy, re, sys
from pathlib import Path
import docx
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Emu
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / "Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Bao_cao_CSDLNC_MongoDB_Security_BanMoi.docx"
C, X = ROOT / "MongoDB/benchmark/charts", ROOT / "MongoDB/benchmark/extension/charts"
FIG = {
    "2.1": None,  # lấy ảnh có sẵn trong mẫu
    "2.2": ROOT / "hinh_moi/hinh_2_2_phong_ve_nhieu_lop.png", "3.1": ROOT / "hinh_moi/hinh_3_1_kien_truc_lab.png",
    "4.1": C / "average-latency-c0-c4.png", "4.2": C / "throughput-c0-c4.png", "4.3": C / "p95-latency-c0-c4.png",
    "4.4": C / "throughput-by-concurrency.png", "4.5": C / "field-encryption-overhead.png", "4.6": X / "forest-original-layers.png",
    "5.1": X / "rcbd-relative-latency.png", "5.2": X / "layer-overhead-original-vs-rcbd.png", "5.3": X / "attack-matrix.png",
    "6.1": X / "encrypted-query-latency.png", "6.2": X / "encryption-storage.png", "6.3": X / "frequency-attack.png",
    "6.4": X / "replica-qe-latency.png", "6.5": X / "replica-qe-storage.png",
}
URL = {"core/views/": 51, "invalidateUserCache/": 52, "reference/limitations/": 53, "write-concern/": 54,
       "manage-collections/": 55, "core/auditing/": 12, "encryption-at-rest/": 11}
TW = 9120  # bề rộng bảng trong mẫu (twip)

doc = docx.Document(str(TPL)); body = doc.element.body
ch = list(body); final_sect = ch[-1]
fig21 = next(e for e in ch[178:] if e.find(".//" + qn("w:drawing")) is not None)
for e in ch[13:114] + ch[115:156] + ch[157:176] + ch[178:-1]: body.remove(e)
abbr = ch[177]

# ---------- đoạn văn ----------
def el(tag, **a):
    e = OxmlElement(tag)
    for k, v in a.items(): e.set(qn("w:" + k), str(v))
    return e

def para(style=None, num=None, before=None, after=None, line=None, first=None, jc=None, keep=False, tabs=False):
    p = el("w:p"); pr = el("w:pPr")
    if style: pr.append(el("w:pStyle", val=style))
    if keep: pr.append(el("w:keepNext"))
    if num is not None:
        n = el("w:numPr"); n.append(el("w:ilvl", val=0)); n.append(el("w:numId", val=num)); pr.append(n)
    sp = {k: v for k, v in (("before", before), ("after", after), ("line", line)) if v is not None}
    if line: sp["lineRule"] = "auto"
    if sp: pr.append(el("w:spacing", **sp))
    if first is not None: pr.append(el("w:ind", firstLine=first))
    if jc: pr.append(el("w:jc", val=jc))
    if len(pr): p.append(pr)
    return p

def run(p, text, b=False, i=False, sz=None, font=None):
    r = el("w:r"); rp = el("w:rPr")
    if font: rp.append(el("w:rFonts", ascii=font, hAnsi=font, cs=font))
    if b: rp.extend([el("w:b"), el("w:bCs")])
    if i: rp.extend([el("w:i"), el("w:iCs")])
    if sz: rp.extend([el("w:sz", val=sz), el("w:szCs", val=sz)])
    if len(rp): r.append(rp)
    for k, part in enumerate(text.split("\n")):
        if k: r.append(el("w:br"))
        t = el("w:t"); t.text = part; t.set(qn("xml:space"), "preserve"); r.append(t)
    p.append(r); return r

def clean(s):
    def link(m):
        n = next((v for k, v in URL.items() if m[2].endswith(k)), None)
        assert n, m[0]
        return f"[{n}]"
    s = re.sub(r"\(\[([^\]]+)\]\((https?://[^)]+)\)\)", lambda m: link(m), s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", lambda m: m[1].replace(" v8.0", "") + " " + link(m), s)
    s = re.sub(r"\[((?:E\d)[^\]]*)\]", r"(\1)", s)          # mã bằng chứng: ngoặc tròn, tránh lẫn với tài liệu tham khảo
    return s

TOK = re.compile(r"(`[^`]+`|\*\*.+?\*\*|(?<![\w*])\*(?!\s)[^*]+?\*(?![\w*]))")
def inline(p, s, sz=None, b=False, i=False):
    for part in TOK.split(s):
        if not part: continue
        if part[0] == "`" and part[-1] == "`" and len(part) > 2: run(p, part[1:-1], b, i, sz)
        elif part.startswith("**") and part.endswith("**") and len(part) > 4: inline(p, part[2:-2], sz, True, i)
        elif part[0] == "*" and part[-1] == "*" and len(part) > 2: inline(p, part[1:-1], sz, b, True)
        else: run(p, part, b, i, sz)

def plain(s): return re.sub(r"[`]|\*\*", "", s)
def add(e): final_sect.addprevious(e); return e
def field(p, instr, shown="1"):
    for kind in ("begin", None, "separate", "txt", "end"):
        r = el("w:r")
        if kind is None: t = el("w:instrText"); t.text = instr; t.set(qn("xml:space"), "preserve"); r.append(t)
        elif kind == "txt": t = el("w:t"); t.text = shown; r.append(t)
        else: r.append(el("w:fldChar", fldCharType=kind))
        p.append(r)

def caption(text, before=None):
    m = re.match(r"(Bảng|Hình) (\d|PL)\.(\d+)\. (.+)$", text)
    p = para("Caption", before=before)
    if m:
        run(p, f"{m[1]} {m[2]}.")
        field(p, f" SEQ {m[1]} \\* ARABIC " + (f"\\r {m[3]} " if m[2] == "PL" else "\\s 1 "), m[3])
        run(p, f". {plain(m[4])}")
        count.setdefault((m[1], m[2]), []).append(int(m[3]))
    else: run(p, plain(text))
    return add(p)

# ---------- bảng ----------
SPL = re.compile(r" |(?<=\w-)(?=\w)")
FONTS = {}
def width(s, half, bold=False):
    k = (half, bold)
    if k not in FONTS: FONTS[k] = ImageFont.truetype("C:/Windows/Fonts/" + ("timesbd.ttf" if bold else "times.ttf"), half * 10)
    return FONTS[k].getlength(s)            # đơn vị: 1/20 pt = twip
def lines(s, w, half, bold):
    n, cur = 1, 0; sp = width(" ", half, bold)
    for word in SPL.split(s):
        x = width(word, half, bold)
        if cur and cur + x > w: n += 1; cur = 0
        while x > w: n += 1; x -= w
        cur += x + sp
    return n
PAD = 230
def layout(rows, half, cap=3300):
    txt = [[plain(c) for c in r] for r in rows]; n = len(rows[0])
    def token(c): return max([1] + [len(t) for t in SPL.split(c)])
    mins = []
    for j in range(n):
        m = 0
        for i, r in enumerate(txt):
            for t in SPL.split(r[j]): m = max(m, width(t, half, i == 0 or "**" in rows[i][j]))
        mins.append(int(min(m, cap)) + PAD)
    if sum(mins) > TW: return None
    w = mins[:]; left = TW - sum(w)
    def h(j, ww): return [lines(r[j], ww - PAD + 20, half, i == 0) for i, r in enumerate(txt)]
    H = [h(j, w[j]) for j in range(n)]
    while left > 0:
        step = min(60, left); best = None
        tot = [max(H[j][i] for j in range(n)) for i in range(len(txt))]
        for j in range(n):
            for mult in (1, 4, 10):
                s = min(step * mult, left); nh = h(j, w[j] + s)
                gain = sum(tot[i] - max(nh[i], *(H[k][i] for k in range(n) if k != j)) if n > 1 else 0 for i in range(len(txt)))
                sc = gain / s
                if best is None or sc > best[0] + 1e-12: best = (sc, j, s, nh)
        if best[0] <= 0:                    # không giảm được số dòng nữa: chia đều phần dư
            for j in range(n): w[j] += left // n
            w[-1] += TW - sum(w); break
        _, j, s, nh = best; w[j] += s; H[j] = nh; left -= s
    tot = sum(max(h(j, w[j])[i] for j in range(n)) for i in range(len(txt)))
    return w, tot * half

def table(rows):
    n = len(rows[0]); assert all(len(r) == n for r in rows), rows[0]
    chars = sum(len(c) for r in rows for c in r)
    res = None
    for half in (21, 20):                   # 10,5 pt như bảng của mẫu; 10 pt nếu không vừa
        res = layout(rows, half)
        if res: break
    if not res: half = 20; res = layout(rows, 20, 2600) or layout(rows, 20, 1800); print("  cột có từ bị ngắt:", rows[0][0])
    assert res, (rows[0], chars)
    w = res[0]; used.append((rows[0][0] + "|" + rows[0][1], n, half))
    tb = parse_xml(f'<w:tbl {nsdecls("w")}><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="{TW}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0620" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid/></w:tbl>')
    for x in w: tb.tblGrid.append(el("w:gridCol", w=x))
    body_rows = rows[1:]
    center = [max(len(plain(r[j])) for r in body_rows) <= 14 for j in range(n)]
    sz = half
    short = res[1] / 2 * 1.15 + len(rows) * 5 < 320    # chiều cao ước lượng (pt) dưới khoảng nửa trang
    def keep(i):                            # bảng thấp: giữ liền một trang; bảng cao: không để hàng lẻ đầu/cuối
        if i == len(rows) - 1: return False
        return short or i <= 1 or i == len(rows) - 2
    group = any(r[0] == "" for r in body_rows) and body_rows[-1][0] != ""  # hàng tổng có ô đầu trống thì không gộp
    for i, r in enumerate(rows):
        tr = el("w:tr"); tp = el("w:trPr"); tp.append(el("w:cantSplit"))
        if i == 0: tp.append(el("w:tblHeader"))
        tp.append(el("w:jc", val="center")); tr.append(tp)
        for j, c in enumerate(r):
            tc = el("w:tc"); pr = el("w:tcPr"); pr.append(el("w:tcW", w=w[j], type="dxa"))
            if group and j == 0 and i:
                if c: pr.append(el("w:vMerge", val="restart"))
                else: pr.append(el("w:vMerge"))
            pr.append(el("w:vAlign", val="center")); tc.append(pr)
            p = para(after=0, line=276, first=0, jc="center" if i == 0 or center[j] else "left", keep=keep(i))
            inline(p, c, sz, b=(i == 0)); tc.append(p); tr.append(tc)
        tb.append(tr)
    return add(tb)

def code(text, sz=20):
    tb = parse_xml(f'<w:tbl {nsdecls("w")}><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="{TW}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0620" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid><w:gridCol w:w="{TW}"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{TW}" w:type="dxa"/></w:tcPr></w:tc></w:tr></w:tbl>')
    p = para(after=0, line=240, first=0, jc="left"); run(p, text, sz=sz, font="Consolas"); tb.find(".//" + qn("w:tc")).append(p)
    return add(tb)

# ---------- danh sách đánh số ----------
numbering = doc.part.numbering_part.element
def new_list():
    ids = [int(x.get(qn("w:numId"))) for x in numbering.findall(qn("w:num"))]; i = max(ids) + 1
    numbering.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{i}"><w:abstractNumId w:val="8"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'))
    return i

# ---------- ảnh ----------
def picture(key):
    if FIG[key] is None: return add(fig21)
    iw, ih = Image.open(FIG[key]).size
    cx = 5580000 if key not in ("4.5",) else 4700000
    p = doc.add_paragraph(); p.add_run().add_picture(str(FIG[key]), width=Emu(cx)); e = p._p; body.remove(e)
    pr = e.get_or_add_pPr(); q = para(after=120, line=240, first=0, jc="center"); e.remove(pr); e.insert(0, q.pPr)
    for dp in e.iter(qn("wp:docPr")): dp.set("descr", f"Hình {key}")
    return add(e)

# ---------- phân tích markdown ----------
count, used = {}, []
hn = [0, 0, 0]
def block(md, numbered):
    L = md.replace("\r\n", "\n").split("\n"); i = 0; gap = False; numid = None
    while i < len(L):
        s = L[i].rstrip()
        if not s.strip(): i += 1; continue
        if not re.match(r"\d+\. ", s): numid = None
        m = re.match(r"(#{1,3}) (.+)$", s)
        if m:
            lv = len(m[1]); t = plain(m[2]); sty = f"Heading{lv}"
            if numbered:
                mm = re.match(r"(?:CHƯƠNG (\d+)|(\d+(?:\.\d+)+))\. (.+)$", t); assert mm, t
                hn[lv - 1] += 1; hn[lv:] = [0] * (3 - lv)
                assert (mm[1] or mm[2]) == ".".join(map(str, hn[:lv])), (t, hn)
                p = para(sty); run(p, mm[3])
            else: p = para(sty, num=0); run(p, t)
            add(p); i += 1; gap = False; continue
        if s.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                cells = [clean(c.strip()).replace("\x00", "|") for c in L[i].strip().replace("\\|", "\x00").strip("|").split("|")] if not L[i].startswith("| |") else [""] + [clean(c.strip()) for c in L[i].strip()[3:].strip("|").split("|")]
                rows.append(cells); i += 1
            table([rows[0]] + rows[2:]); gap = True; continue
        if s.startswith("```"):
            j = i + 1
            while not L[j].startswith("```"): j += 1
            code("\n".join(L[i + 1:j])); i = j + 1; gap = True; continue
        m = re.match(r"\[(Hình (\d\.\d+)\. .+?)(?: — .*)?\]$", s)
        if m: caption(m[1], before=160 if gap else None); picture(m[2]); i += 1; gap = False; continue
        m = re.match(r"\*((?:Bảng|Ví dụ) (?:\d|PL)\.\d+\. .+)\*$", s)
        if m: caption(clean(m[1]), before=160 if gap else None); i += 1; gap = False; continue
        s = clean(s)
        if re.match(r"\*Ghi chú (Bảng|Hình|Ví dụ)", s):
            p = para(before=120 if gap else 0, after=160, line=276, first=0, jc="left"); inline(p, s, 24); add(p); i += 1; gap = False; continue
        if re.match(r"- ", s):
            p = para("ListParagraph", num=8, before=120 if gap else None); inline(p, s[2:]); add(p); gap = False; i += 1
            if not (i < len(L) and re.match(r"- ", L[i])): end_list(p)
            continue
        m = re.match(r"\d+\. (.+)", s)
        if m:
            if numid is None: numid = new_list()
            p = para("ListParagraph", num=numid, before=120 if gap else None); inline(p, m[1]); add(p); gap = False; i += 1
            if not (i < len(L) and re.match(r"\d+\. ", L[i])): end_list(p)
            continue
        assert not re.match(r"\s|>|---|\{\{", s), s
        p = para(before=120 if gap else None, jc="left" if re.search(r"\S{40,}", plain(s)) else None); inline(p, s); add(p); i += 1; gap = False

def end_list(p):  # ListParagraph dùng contextualSpacing; giữ khoảng cách với đoạn sau
    pass

def src(name): return (ROOT / name).read_text(encoding="utf8").replace("\r\n", "\n")
def main_part(t): return re.split(r"\n---\n+## ", t)[0]
def between(t, a, b=None):
    t = t[t.index(a):]; return t[:t.index(b)] if b else t

# ---------- mục lục và danh mục ----------
def toc(after, instr, style):
    p = para(style)
    for kind in ("begin", None, "separate", "txt", "end"):
        r = el("w:r")
        if kind is None: t = el("w:instrText"); t.text = instr; t.set(qn("xml:space"), "preserve"); r.append(t)
        elif kind == "txt": t = el("w:t"); t.text = "Nhấn F9 để cập nhật"; r.append(t)
        else: r.append(el("w:fldChar", fldCharType=kind))
        p.append(r)
    after.addnext(p)
toc(ch[12], ' TOC \\o "1-3" \\h \\z \\u ', "TOC1"); toc(ch[114], ' TOC \\h \\z \\c "Bảng" ', "TableofFigures"); toc(ch[156], ' TOC \\h \\z \\c "Hình" ', "TableofFigures")

# ---------- chữ viết tắt ----------
refs_md = src("TAI_LIEU_VA_VIET_TAT.md"); ref_part, ab = refs_md.split("# THAY ĐỔI Ở DANH MỤC CHỮ VIẾT TẮT SO VỚI MẪU")
trs = abbr.findall(qn("w:tr")); data = {}
def ctext(tc): return "".join(t.text or "" for t in tc.iter(qn("w:t")))
for tr in trs[1:]: c = [ctext(x) for x in tr.findall(qn("w:tc"))]; data[c[0]] = c
for l in ab.strip().split("\n"):
    k, v = l.split(": ", 1)
    if k == "Bỏ": [data.pop(x.strip()) for x in v.split(",")]
    else: c = [x.strip() for x in v.split("|")]; assert (c[0] in data) == (k == "Sửa"), c; data[c[0]] = c
proto = copy.deepcopy(trs[1])
for tr in trs[1:]: abbr.remove(tr)
for k in sorted(data, key=str.lower):
    tr = copy.deepcopy(proto)
    for tc, v in zip(tr.findall(qn("w:tc")), data[k]):
        ts = list(tc.iter(qn("w:t"))); ts[0].text = v; ts[0].set(qn("xml:space"), "preserve")
        for t in ts[1:]: t.text = ""
    abbr.append(tr)
AW = [1700, 3300, 4120]                     # cột 1 rộng hơn mẫu (1500) để COLLSCAN, SHA-256 không bị ngắt
for g, x in zip(abbr.iter(qn("w:gridCol")), AW): g.set(qn("w:w"), str(x))
for tr in abbr.findall(qn("w:tr")):
    for tc, x in zip(tr.findall(qn("w:tc")), AW): tc.find(qn("w:tcPr")).find(qn("w:tcW")).set(qn("w:w"), str(x))

# ---------- nội dung ----------
pdc = main_part(src("PHAN_DAU_CUOI_BAN_THAO.md")); c3, c5 = src("CHUONG_3_BAN_THAO.md"), src("CHUONG_5_BAN_THAO.md")
pl3 = between(c3, "## Phần chuyển sang phụ lục", "\n---\n\n## Ghi chú")
pdc = pdc.replace("{{PL_MONGOD}}", between(pl3, "*Ví dụ PL.2.", "*Bảng PL.1.")).replace("{{PL_EVIDENCE}}", between(pl3, "*Bảng PL.1."))
pdc = pdc.replace("{{PL_RISK}}", between(c5, "*Bảng PL.2. Các rủi ro", "\n---\n")); assert "{{" not in pdc
opening, rest = pdc.split("# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN"); concl, appx = rest.split("# PHỤ LỤC A.")
block(opening, False)
for n in range(1, 7):
    t = main_part(src(f"CHUONG_{n}_BAN_THAO.md")).split("\n## Phụ lục đề xuất cho Chương 5")[0]
    block(t, True)
block("# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN" + concl, False)
block("# DANH MỤC TÀI LIỆU THAM KHẢO", False)
for l in ref_part.split("\n"):
    if re.match(r"\[\d+\] ", l):
        p = para(before=60, after=60, first=0, jc="left")
        for k, part in enumerate(re.split(r"(?<![\w*])\*([^*]+)\*", l)):
            if part: run(p, part, i=bool(k % 2))
        add(p)
block("# PHỤ LỤC A." + appx, False)

# ---------- bìa, section và số trang ----------
# Bìa và phiếu chấm: không số trang. Mục lục, danh mục, chữ viết tắt: i, ii, ... Từ Lời mở đầu: 1, 2, ...
for t in ch[7].iter(qn("w:t")): t.text = t.text.replace("tháng 10 năm 2026", "tháng 12 năm 2026")
assert "tháng 12 năm 2026" in "".join(t.text for t in ch[7].iter(qn("w:t")))
SP_ORDER = ["footnotePr", "endnotePr", "type", "pgSz", "pgMar", "paperSrc", "pgBorders", "lnNumType", "pgNumType"]
def pgnum(sp, fmt):
    for x in sp.findall(qn("w:pgNumType")): sp.remove(x)
    nxt = next((c for c in sp if c.tag.split("}")[1] not in SP_ORDER + ["headerReference", "footerReference"]), None)
    e = el("w:pgNumType", fmt=fmt, start=1)
    if nxt is not None: nxt.addprevious(e)
    else: sp.append(e)
def sect_break(after):
    sp = copy.deepcopy(final_sect)
    for x in sp.findall(qn("w:headerReference")) + sp.findall(qn("w:footerReference")) + sp.findall(qn("w:pgNumType")): sp.remove(x)
    p = el("w:p"); pr = el("w:pPr"); pr.append(sp); p.append(pr); after.addnext(p); return sp
sect_break(ch[11])                          # hết phiếu chấm
pgnum(sect_break(abbr), "lowerRoman")       # hết chữ viết tắt
pgnum(final_sect, "decimal")
assert len(doc.sections) == 4
for k in (2, 3):
    sec = doc.sections[k]; sec.footer.is_linked_to_previous = False
    fp = sec.footer.paragraphs[0]._p
    for x in list(fp): fp.remove(x)
    q = para(after=0, line=240, first=0, jc="center"); fp.append(q.pPr); field(fp, " PAGE ", "1")

# ---------- dọn ảnh không dùng ----------
xml = "".join(__import__("lxml.etree", fromlist=["x"]).tostring(body, encoding="unicode"))
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.endswith("/image") and f'"{rid}"' not in xml: del doc.part.rels[rid]
doc.core_properties.title = "Nghiên cứu, triển khai và đánh giá các cơ chế bảo mật trong hệ quản trị cơ sở dữ liệu NoSQL MongoDB"
doc.core_properties.author = ""; doc.core_properties.comments = ""; doc.core_properties.last_modified_by = ""

for k, v in count.items(): print(k, v, "OK" if v == list(range(1, len(v) + 1)) else "LỆCH")
for u in used: print(u)
doc.save(str(OUT)); print("Đã ghi", OUT)
