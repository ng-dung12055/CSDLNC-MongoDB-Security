"""Sửa bản Word nhóm đã chỉnh tay (BanMoi_v2) thành BanMoi_v3 theo bản nhận xét giảng viên (18/12/2026).
Không ghép lại từ bản thảo .md để giữ các chỉnh sửa tay của nhóm. Các mục bị xóa nhầm được chép lại
nguyên khối từ bản dựng 18/12 (tham số thứ 2). Chạy:
  python -X utf8 cong_cu/sua_v2_thanh_v3.py <v2.docx> <ban_dung_18_12.docx> <v3.docx>
Sau đó cập nhật mục lục và xuất PDF bằng cong_cu/cap_nhat_muc_luc.ps1."""
import copy, re, sys
from pathlib import Path
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, OLD, OUT = sys.argv[1:4]
d = docx.Document(SRC); body = d.element.body
a = docx.Document(OLD); abody = a.element.body
def T(e): return "".join(x.text or "" for x in e.iter(qn("w:t")))
def paras(b=body): return list(b.iter(qn("w:p")))
def style(e):
    s = e.find(qn("w:pPr") + "/" + qn("w:pStyle")); return s.get(qn("w:val")) if s is not None else ""
log = []
def one(cands, what):
    assert len(cands) == 1, (what, len(cands)); return cands[0]
def find(sub, b=None, start=0):
    return one([e for e in paras(b if b is not None else body)[start:] if sub in T(e)], sub)

def replace(p, old, new):
    """Thay chuỗi trong một đoạn, kể cả khi chuỗi nằm qua nhiều run; chữ mới mang định dạng run đầu."""
    ts = [t for t in p.iter(qn("w:t"))]; full = "".join(t.text or "" for t in ts)
    k = full.find(old); assert k >= 0 and full.count(old) == 1, (old, full[:120])
    pos = 0; first = True
    for t in ts:
        s = t.text or ""; a0, a1 = pos, pos + len(s); pos = a1
        if a1 <= k or a0 >= k + len(old): continue
        lo, hi = max(k, a0) - a0, min(k + len(old), a1) - a0
        t.text = s[:lo] + (new if first else "") + s[hi:]; t.set(qn("xml:space"), "preserve"); first = False
    log.append(f"thay: {old[:50]!r}")

def set_text(p, text):
    rs = p.findall(qn("w:r")); keep = rs[0]
    for r in rs[1:]: p.remove(r)
    for t in keep.findall(qn("w:t"))[1:]: keep.remove(t)
    keep.find(qn("w:t")).text = text; keep.find(qn("w:t")).set(qn("xml:space"), "preserve")
    for b in keep.findall(qn("w:b")) + keep.findall(qn("w:bCs")): pass
    return p

def plain_copy(proto, text):
    p = copy.deepcopy(proto)
    for r in p.findall(qn("w:r"))[1:]: p.remove(r)
    r = p.find(qn("w:r")); rpr = r.find(qn("w:rPr"))
    if rpr is not None:
        for tag in ("w:b", "w:bCs", "w:i", "w:iCs", "w:rFonts"):
            for x in rpr.findall(qn(tag)): rpr.remove(x)
    return set_text(p, text)

PL = {"Bảng 3.8": "Bảng PL.1"}
def renumber(el):  # bản v2 chuyển Bảng 3.8 thành Bảng PL.1 và dời PL.1–PL.3 thành PL.2–PL.4
    for t in el.iter(qn("w:t")):
        s = t.text or ""
        s2 = re.sub(r"Bảng PL\.(\d)", lambda m: f"Bảng PL.{int(m[1]) + 1}", s).replace("Bảng 3.8", "Bảng PL.1")
        if s2 != s: t.text = s2
    return el

def restore(heading_text, heading_style, stop):
    """Chép khối từ bản dựng 18/12: từ tiêu đề đến trước phần tử thỏa stop(); trả về danh sách phần tử."""
    ch = list(abody); i = one([k for k, e in enumerate(ch) if e.tag == qn("w:p") and T(e).strip() == heading_text and style(e) == heading_style and ok(k, ch)], heading_text)
    j = i + 1
    while not stop(ch[j]): j += 1
    return [renumber(copy.deepcopy(e)) for e in ch[i:j]]

# ---------- 1. Khôi phục 5.5, Khuyến nghị, Hạn chế ----------
ch_a = list(abody)
c6_a = next(k for k, e in enumerate(ch_a) if style(e) == "Heading1" and T(e).startswith("ĐÁNH GIÁ MỞ RỘNG"))
def ok(k, ch): return True
ok = lambda k, ch: k < c6_a and k > c6_a - 40
blk55 = restore("Tiểu kết chương", "Heading2", lambda e: style(e) == "Heading1")
c6 = one([e for e in body if style(e) == "Heading1" and T(e).startswith("ĐÁNH GIÁ MỞ RỘNG")], "chương 6")
for e in blk55: c6.addprevious(e)
log.append(f"khôi phục 5.5: {len(blk55)} phần tử")
ok = lambda k, ch: True
blkKN = restore("Khuyến nghị", "Heading2", lambda e: style(e) == "Heading2" and T(e).strip() == "Hướng phát triển")
hpt = one([e for e in body if style(e) == "Heading2" and T(e).strip() == "Hướng phát triển"], "HPT")
for e in blkKN: hpt.addprevious(e)
log.append(f"khôi phục Khuyến nghị + Hạn chế: {len(blkKN)} phần tử")

# bổ sung vào phần vừa khôi phục
replace(find("Lựa chọn cấu hình theo chi phí và mức bảo vệ nằm ở Bảng 5.11"), "nằm ở Bảng 5.11;", "nằm ở Bảng 5.11, rủi ro còn lại ở Bảng 5.13;")
p = find("RCBD chạy trước khi sửa quyền của")
replace(p, "quyền của tài khoản dùng để đo không đổi.", "quyền của tài khoản dùng để đo không đổi. Các phép đo ở Chương 6 (E4, E6) chạy theo thứ tự cố định và bằng tài khoản root, ngoài ngữ cảnh RBAC của SecureHR; vì vậy các chênh lệch nhỏ giữa phương án, như p95 insert của P cao hơn D và QE ở Bảng 6.6, có thể do thứ tự chạy và chưa được giải thích.")
p = find("Phép thử quyền ghi chỉ chạy trên dữ liệu canary.")
replace(p, "Phép thử quyền ghi chỉ chạy trên dữ liệu canary.", "Phép thử quyền ghi chỉ chạy trên dữ liệu canary. RCBD chỉ đo đường truy cập của tài khoản ứng dụng trên collection employees; chi phí đọc qua view employees_directory của hr_staff, auditor và chi phí kiểm đầu vào ở ứng dụng chưa được đo. Vế tài nguyên của H2 chưa kiểm được: script lấy mẫu docker stats theo chu kỳ 500 ms nên 350/800 lượt của benchmark gốc không có mẫu hợp lệ, và RCBD không đo CPU, RAM.")
proto = find("Đo lại chi phí nhỏ với cỡ mẫu lớn hơn.")
new = copy.deepcopy(proto); proto.addnext(new)
for r in new.findall(qn("w:r"))[1:]: new.remove(r)
set_text(new, "Đo tài nguyên bằng bộ đếm cgroup đọc trước và sau mỗi lượt thay cho docker stats, và đo chi phí đọc qua view employees_directory cũng như chi phí kiểm đầu vào ở C5.")
for x in new.iter(qn("w:b")): x.getparent().remove(x)
log.append("thêm một ý ở Hướng phát triển")

# ---------- 1b. Khôi phục 2.6 Tiểu kết chương ----------
c3_a = next(k for k, e in enumerate(ch_a) if style(e) == "Heading1" and T(e).startswith("THIẾT KẾ VÀ TRIỂN KHAI"))
ok = lambda k, ch: c3_a - 10 < k < c3_a
blk26 = restore("Tiểu kết chương", "Heading2", lambda e: style(e) == "Heading1")
ok = lambda k, ch: True
c3 = one([e for e in body if style(e) == "Heading1" and T(e).startswith("THIẾT KẾ VÀ TRIỂN KHAI")], "chương 3")
for e in blk26: c3.addprevious(e)
log.append(f"khôi phục 2.6: {len(blk26)} phần tử")

# ---------- 2. Khôi phục đoạn E1-SEC' ở mục 4.1 ----------
src = find("hiện có trong thư mục là một lượt khác", abody)
prev = src.getprevious()
while prev.tag != qn("w:p") or not T(prev).strip(): prev = prev.getprevious()
anchor = find(T(prev)[:80])
anchor.addnext(copy.deepcopy(src)); log.append("khôi phục đoạn E1-SEC' ở 4.1")

# ---------- 3. Ghi chú Bảng 1.1 dính dấu chấm và dính đoạn ----------
note = find("Ghi chú Bảng 1.1.")
full = T(note); k = full.index("Bảng 1.1 cho thấy")
tail = full[k:]
replace(note, full[k - 2:], ".")       # bỏ ".." và phần đuôi, giữ một dấu chấm
normal = find("Năm vai trò truy cập hệ thống.")
note.addnext(plain_copy(normal, tail)); log.append("tách đoạn sau Ghi chú Bảng 1.1")

# ---------- 4. "21 tệp metadata" ----------
replace(find("Cả 21 tệp metadata nạp dữ liệu đang lưu đều ghi cùng giá trị."),
        "Cả 21 tệp metadata nạp dữ liệu đang lưu đều ghi cùng giá trị.",
        "Cả 21 tệp metadata nạp dữ liệu của các lượt đang dùng đều ghi cùng giá trị: 6 tệp ở benchmark/datasets, 6 ở RCBD, 6 ở ma trận tấn công, và mỗi thư mục security, attack-matrix-c5-sau-sua, encrypted-query một tệp. Mỗi thư mục giữ một tệp cho mỗi cấu hình và ghi đè ở lần nạp sau, nên 120 lần nạp của RCBD chỉ để lại 6 tệp.")

# ---------- 5. CI cấp lớp của RCBD: bootstrap theo khối (E18) ----------
BLK = {"C1/C0": "[−1,31; 2,31]", "C2/C1": "[−1,91; 2,84]", "C3/C2": "[1,34; 7,31]", "C4/C3": "[5,94; 13,46]", "C5/C4": "[−2,76; 1,37]", "C4/C0": "[9,62; 19,42]"}
p = find("RBAC: ước lượng nhỏ hơn nhiều so với dữ liệu gốc.")
replace(p, "Trung vị +0,76% (CI95 [0,21; 1,09]%).", "Trung vị +0,76% (CI95 theo khối [−1,91; 2,84]%).")
replace(p, "CI cấp lớp [0,21; 1,09]% không chứa 0 vì được bootstrap trên 8 ước lượng điểm, đều dương, mà không mang theo độ bất định bên trong từng workload. Tám workload lại dùng chung 20 lần dựng. CI cấp lớp vì vậy chỉ là chỉ báo xu hướng cùng chiều, không phải bằng chứng có ý nghĩa thống kê.",
        "Script phân tích gốc tính CI cấp lớp [0,21; 1,09]% bằng cách bootstrap trên 8 ước lượng điểm của 8 workload; các ước lượng này không độc lập vì cùng chạy trong 20 khối. Khi lấy mẫu lại theo khối (rút 20 khối có hoàn lại, dùng chung một lần rút cho cả 8 workload, rồi tính lại trung vị), CI95 là [−1,91; 2,84]% và chứa 0 (E18), khớp với việc 0/8 workload có ý nghĩa.")
replace(find("TLS có chi phí nhỏ, cùng hướng."), "(CI95 [2,92; 5,53]%)", "(CI95 theo khối [1,34; 7,31]%)")
p = find("Authentication và các thay đổi của C5 không phân biệt được với 0.")
replace(p, "(CI95 [−2,69; 1,12]%)", "(CI95 theo khối [−1,31; 2,31]%)"); replace(p, "(CI95 [−2,77; 1,15]%)", "(CI95 theo khối [−2,76; 1,37]%)")
replace(find("CI95 bootstrap cấp lớp [0,21; 1,09]%"), "CI95 bootstrap cấp lớp [0,21; 1,09]%", "CI95 bootstrap theo khối [−1,91; 2,84]%")
replace(find("Ghi chú Hình 5.2."), "CI95 không chứa 0 chỉ cho thấy xu hướng cùng chiều giữa các workload, không phải ý nghĩa thống kê ở từng workload",
        "Thanh CI của RCBD trong hình là bootstrap qua 8 workload của script gốc; CI bootstrap theo khối nằm ở Bảng 5.7. CI không chứa 0 chỉ cho thấy xu hướng cùng chiều giữa các workload, không phải ý nghĩa thống kê ở từng workload")
# Bảng 5.7: thêm cột CI theo khối
def tbl_with(*subs):
    return one([tb for tb in body.iter(qn("w:tbl")) if all(s in T(tb) for s in subs)], subs)
tb = tbl_with("Workload tăng", "Δ theo trung bình (độ nhạy)")
grid = tb.find(qn("w:tblGrid")); cols = grid.findall(qn("w:gridCol")); ws = [int(c.get(qn("w:w"))) for c in cols]
tot = sum(ws); nw = ws[:3] + [ws[2]] + ws[3:]; sc = tot / sum(nw); nw = [int(x * sc) for x in nw]; nw[-1] += tot - sum(nw)
newcol = copy.deepcopy(cols[2]); cols[2].addnext(newcol)
for c, x in zip(grid.findall(qn("w:gridCol")), nw): c.set(qn("w:w"), str(x))
for i, tr in enumerate(tb.findall(qn("w:tr"))):
    tcs = tr.findall(qn("w:tc")); c = copy.deepcopy(tcs[2]); tcs[2].addnext(c)
    if i == 0:
        replace(tcs[2].find(qn("w:p")), "CI95 bootstrap (%)", "CI95 qua 8 workload (%)")
        set_text(c.find(qn("w:p")), "CI95 theo khối (%)")
    else:
        key = T(tcs[0]).split()[0]; set_text(c.find(qn("w:p")), BLK[key])
    for tc, x in zip(tr.findall(qn("w:tc")), nw): tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(x))
notep = find("Ghi chú Bảng PL.1.")
n57 = plain_copy(notep, "Ghi chú Bảng 5.7. Cột \"CI95 qua 8 workload\" là đầu ra của script phân tích RCBD (E2), lấy mẫu lại 8 ước lượng workload. Cột \"CI95 theo khối\" lấy mẫu lại 20 khối, dùng chung cho cả 8 workload (E18: benchmark/extension/reanalysis/rcbd-block-bootstrap.json, 10.000 lần lấy mẫu). Ước lượng điểm của hai cách là một.")
tb.addnext(n57); log.append("Bảng 5.7: thêm cột CI theo khối và ghi chú")
t59 = tbl_with("RCBD (p50)", "Cách tổng hợp")
for tc in t59.iter(qn("w:tc")):
    if "[0,21; 1,09]" in T(tc): replace(tc.find(qn("w:p")) if "[0,21; 1,09]" in T(tc.find(qn("w:p"))) else [q for q in tc.findall(qn("w:p")) if "[0,21; 1,09]" in T(q)][0], "[0,21; 1,09]", "[−1,91; 2,84] (theo khối)")
# E18 trong Bảng PL.1 (nguồn gốc) và bảng tệp bằng chứng
def add_row(tbl, after_code, cells):
    tr = one([r for r in tbl.findall(qn("w:tr")) if T(r.findall(qn("w:tc"))[0]).strip() == after_code], after_code)
    nr = copy.deepcopy(tr); tr.addnext(nr)
    for tc, v in zip(nr.findall(qn("w:tc")), cells):
        for q in tc.findall(qn("w:p"))[1:]: tc.remove(q)
        set_text(tc.find(qn("w:p")), v)
src_tbl = tbl_with("E17", "Phân tích lại chi phí RBAC")
row17 = [T(tc) for tc in one([r for r in src_tbl.findall(qn("w:tr")) if T(r.findall(qn("w:tc"))[0]).strip() == "E17"], "r17").findall(qn("w:tc"))]
add_row(src_tbl, "E17", ["E18", "Bootstrap theo khối cho CI cấp lớp của RCBD, trên dữ liệu E2, không đo thêm", "18/12", "—", "5.3"][:len(row17)])
ev_tbl = tbl_with("E17", "rbac-8-workloads.json")
add_row(ev_tbl, "E17", ["E18", "extension/reanalysis/rcbd-block-bootstrap.json"])
log.append("thêm E18 vào hai bảng phụ lục")

# ---------- 6. Nhiễu W8/W9 ----------
replace(find("Workload đồng thời nhiễu hơn."), "(E2, tính lại từ raw/).",
        "(E2, tính lại từ raw/). Nguyên nhân chưa được cách ly. Hai giả thuyết phù hợp với hiện tượng nhưng chưa được kiểm là lập lịch CPU của Docker Desktop trên Windows và giới hạn 2 CPU của container khi chạy 10 client đồng thời. Hình 5.1 vẽ cả khoảng tứ phân vị qua 20 khối để thấy mức phân tán này.")
replace(find("Hình 5.1 biểu diễn cùng số liệu tương đối so với C0."), "Hình 5.1 biểu diễn cùng số liệu tương đối so với C0.",
        "Hình 5.1 biểu diễn p50 của từng cấu hình so với C0 trong cùng khối: cột là trung vị, thanh dọc là khoảng tứ phân vị qua 20 khối.")

# ---------- 7. Văn phong: bỏ số dòng mã, lượt nháp ----------
n = 0
for t in body.iter(qn("w:t")):
    s = t.text or ""; s2 = re.sub(r"(\.m?js):\d+(?:[–-]\d+)?(?:,\d+)*", r"\1", s)
    if s2 != s: t.text = s2; n += 1
log.append(f"bỏ số dòng mã ở {n} chỗ")
p = find("Hai lượt trung gian dùng script bản 1 và bản 2 (E10, E12)")
full = T(p)
if full.strip().startswith("Hai lượt trung gian"): p.getparent().remove(p); log.append("bỏ đoạn lượt trung gian E10, E12")
else: replace(p, full[full.index("Hai lượt trung gian"):full.index("Kết quả chính của mục này là E13.") + len("Kết quả chính của mục này là E13.")], ""); log.append("bỏ câu lượt trung gian")
replace(find("lượt WPM bị hỏng trước đó cũng vậy"), "; lượt WPM bị hỏng trước đó cũng vậy (theo nhật ký thực nghiệm)", "")
replace(find("Ghi phiên bản MongoDB, driver, Node.js, Docker và tên máy đo vào tệp kết quả."), "vào tệp kết quả.",
        "vào tệp kết quả. Một số lượt trong báo cáo chưa ghi tên máy; Bảng PL.1 nêu cách xác định máy của từng lượt.")

# ---------- 8. Bìa: giữ đúng bìa của bản DinhDang ----------
ch = list(body)
topic = one([e for e in ch[:8] if T(e).startswith("ĐỀ TÀI:")], "ĐỀ TÀI")
gap = topic.getnext()                       # v2 thừa một đoạn trống sau ĐỀ TÀI so với bản DinhDang
if gap.tag == qn("w:p") and not T(gap).strip() and gap.find(".//" + qn("w:sectPr")) is None: body.remove(gap); log.append("bìa: bỏ đoạn trống thừa so với DinhDang")
ch = list(body)
cell = one([tc for tc in ch[6].iter(qn("w:tc")) if "Nguyễn Hoàng Dũng" in T(tc)], "tên")
if not list(cell.iter(qn("w:br"))):
    for t in cell.iter(qn("w:t")):
        if "Phạm Quang Huy" in (t.text or "") and "Dũng" in (t.text or ""): raise SystemExit("tên nằm chung một run, cần tách tay")
    log.append("bìa: tên chưa có ngắt dòng, kiểm tra trên PDF")

# ---------- 9. Thay hình ----------
FIG = {"Hình 4.1": "hinh_4_1_do_tre_trung_binh", "Hình 4.2": "hinh_4_2_throughput", "Hình 4.3": "hinh_4_3_do_tre_p95",
       "Hình 4.4": "hinh_4_4_throughput_dong_thoi_w8", "Hình 4.5": "hinh_4_5_chi_phi_csfle", "Hình 5.1": "hinh_5_1_rcbd_tuong_doi",
       "Hình 5.3": "hinh_5_3_ma_tran_tan_cong", "Hình 6.3": "hinh_6_3_tan_cong_tan_suat", "Hình 6.4": "hinh_6_4_replica_qe"}
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CX = 5580000
for inl in body.iter(WP + "inline"):
    key = inl.find(WP + "docPr").get("descr")
    if key not in FIG: continue
    png = ROOT / "hinh_moi" / f"{FIG[key]}.png"; w, h = Image.open(png).size
    rid = inl.find(".//" + A + "blip").get(R + "embed"); part = d.part.related_parts[rid]
    part._blob = png.read_bytes()
    cy = int(CX * h / w); inl.find(WP + "extent").set("cx", str(CX)); inl.find(WP + "extent").set("cy", str(cy))
    ext = inl.find(".//" + A + "xfrm/" + A + "ext"); ext.set("cx", str(CX)); ext.set("cy", str(cy))
    log.append(f"thay {key}")

d.save(OUT)
print("\n".join(log)); print("Đã ghi", OUT)
