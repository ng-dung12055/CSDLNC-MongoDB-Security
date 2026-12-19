"""Cân lại độ rộng cột của các bảng trong bản v4 (thay đổi định dạng, không track).
Sau P0, chữ trong bảng là 12 pt và mọi bảng được thu về bề rộng chữ 9071 twip; vài cột vì vậy hẹp hơn từ dài nhất của nó,
Word phải ngắt giữa từ ("Authenticatio|n", "Hol|m"). Bước này chỉ sửa các bảng có cột như vậy:
  need(cột) = bề rộng từ dài nhất trong cột (từ <= 16 ký tự; tiêu đề in đậm đo bằng Times New Roman Bold) + lề ô 2 x 108 twip + 40
  nếu tổng need <= bề rộng bảng: rộng mới = need + phần dư chia theo tỷ lệ độ rộng cũ; nếu không: chia theo tỷ lệ need.
  Từ được đo theo từng mảnh sau dấu gạch nối, vì Word ngắt dòng được sau "-".
Bảng vẫn thiếu chỗ ở lề ô mặc định thì lề trái/phải của ô giảm còn 57 twip (0,1 cm).
Bỏ qua: khung mã (Consolas), bảng bìa, phiếu chấm và bảng phân công, bảng có ô gộp ngang (gridSpan).
Chạy: python -X utf8 cong_cu/can_cot_bang_v4.py <in.docx> <out.docx>"""
import html, re, sys, zipfile
from pathlib import Path
from PIL import ImageFont

SRC, DST = sys.argv[1], sys.argv[2]
REG = ImageFont.truetype("C:/Windows/Fonts/times.ttf", 120)
BLD = ImageFont.truetype("C:/Windows/Fonts/timesbd.ttf", 120)
PAD = 2 * 108 + 40


def twips(word, bold, pt):
    f = BLD if bold else REG
    return f.getlength(word) / 120 * pt * 20


z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
doc = files["word/document.xml"].decode("utf8")
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
TR = re.compile(r"<w:tr(?: [^>]*)?>.*?</w:tr>", re.S)
TC = re.compile(r"<w:tc>.*?</w:tc>", re.S)
RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
def text_of(x): return html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", x)))
LOG = []
def log(s): LOG.append(s)


def fix(m):
    t = m.group(0)
    txt = text_of(t)
    if "Consolas" in t or "Chuyên ngành" in txt or "Giảng viên chấm" in txt or "Nhiệm vụ được giao" in txt or "MSV :" in txt:
        return t
    if "<w:gridSpan" in t or "<w:tbl>" in t[6:]:
        return t
    grid = [int(g) for g in re.findall(r'<w:gridCol w:w="(\d+)"/>', t)]
    total = sum(grid)
    need = needs(t, grid, PAD)
    if need is None:
        return t
    narrow = False
    if any(n > g for n, g in zip(need, grid)) and sum(need) > total:
        need2 = needs(t, grid, 2 * 57 + 40)  # lề ô 0,1 cm thay cho 0,19 cm
        narrow = True
        need = need2
    if all(n <= g for n, g in zip(need, grid)):
        return apply(t, txt, grid, grid, True) if narrow else t
    if sum(need) > total:  # vẫn không đủ chỗ cho mọi cột: chia theo tỷ lệ nhu cầu
        new = [n * total / sum(need) for n in need]
        log(f"thiếu chỗ, chia theo nhu cầu: {txt[:50]!r} need={need}")
    else:
        extra = total - sum(need)
        new = [n + extra * g / total for n, g in zip(need, grid)]
    return apply(t, txt, grid, new, narrow)


def needs(t, grid, pad):
    need = [0] * len(grid)
    for tr in TR.findall(t):
        tcs = TC.findall(tr)
        if len(tcs) != len(grid):
            return None
        for j, tc in enumerate(tcs):
            for r in RUN.findall(tc):
                if "<w:delText" in r and "<w:t" not in r.replace("<w:delText", ""):
                    continue
                rpr = (re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)", r, re.S) or [None, ""])[1]
                bold = "<w:b/>" in rpr
                sz = re.search(r'<w:sz w:val="(\d+)"/>', rpr)
                pt = int(sz.group(1)) / 2 if sz else 12
                for word in text_of(r).split():
                    for piece in re.split(r"(?<=[-–])", word):  # Word ngắt được sau dấu gạch nối
                        if piece and len(piece) <= 16:
                            need[j] = max(need[j], twips(piece, bold, pt) + pad)
    return [round(x) for x in need]


def apply(t, txt, grid, new, narrow):
    total = sum(grid)
    if narrow:
        mar = '<w:tblCellMar><w:left w:w="57" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar>'
        tblpr = re.search(r"<w:tblPr>.*?</w:tblPr>", t, re.S).group(0)
        tp2 = re.sub(r"<w:tblCellMar>.*?</w:tblCellMar>", "", tblpr, flags=re.S)
        k = min([tp2.find(x) for x in ("<w:tblLook", "<w:tblCaption", "<w:tblDescription") if tp2.find(x) >= 0] or [tp2.index("</w:tblPr>")])
        tp2 = tp2[:k] + mar + tp2[k:]
        t = t.replace(tblpr, tp2, 1)
    new = [round(x) for x in new]
    new[-1] += total - sum(new)
    it = iter(new)
    t2 = re.sub(r'<w:gridCol w:w="\d+"/>', lambda _: f'<w:gridCol w:w="{next(it)}"/>', t)

    def fix_row(rm):
        row = rm.group(0)
        k = iter(new)
        return re.sub(r'<w:tcW w:w="\d+" w:type="dxa"/>', lambda _: f'<w:tcW w:w="{next(k)}" w:type="dxa"/>', row)
    t2 = TR.sub(fix_row, t2)
    log(f"cân cột{' (lề ô 0,1 cm)' if narrow else ''}: {txt[:50]!r}\n   cũ {grid}\n   mới {new}")
    return t2


doc = TBL.sub(fix, doc)
files["word/document.xml"] = doc.encode("utf8")
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as out:
    for n, data in files.items():
        out.writestr(n, data)
Path(DST).with_suffix(".cancot.log.txt").write_text("\n".join(LOG), encoding="utf8")
print("\n".join(LOG))
print("số bảng cân lại:", sum(1 for x in LOG if x.startswith("cân cột")))
