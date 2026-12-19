"""Đưa kết quả đo bổ sung E19 (18/12/2026) vào bản v3. Số liệu đọc thẳng từ MongoDB/benchmark/extension/e19/*.json.
Chạy:  python -X utf8 cong_cu/them_e19_vao_v3.py <vao.docx> <ra.docx>
Sau đó cập nhật mục lục và xuất PDF bằng cong_cu/cap_nhat_muc_luc.ps1."""
import copy, json, statistics, sys
from pathlib import Path
import docx
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "MongoDB" / "benchmark" / "extension" / "e19"
J = {n: json.loads((E / f"{n}.json").read_text(encoding="utf8")) for n in ["view-guard", "resources", "resources-net", "idle", "noise", "order-e4", "order-e6"]}
SRC, OUT = sys.argv[1:3]
d = docx.Document(SRC); body = d.element.body
log = []

def vn(x, k=2, sign=False):
    s = f"{x:+,.{k}f}" if sign else f"{x:,.{k}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")
def T(e): return "".join(x.text or "" for x in e.iter(qn("w:t")))
def style(e):
    s = e.find(qn("w:pPr") + "/" + qn("w:pStyle")); return s.get(qn("w:val")) if s is not None else ""
def one(c, what):
    assert len(c) == 1, (what, len(c)); return c[0]
def find(sub): return one([p for p in body.iter(qn("w:p")) if sub in T(p)], sub)
def replace(p, old, new):
    ts = list(p.iter(qn("w:t"))); full = "".join(t.text or "" for t in ts)
    k = full.find(old); assert k >= 0 and full.count(old) == 1, (old, full[:150])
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
    t = keep.find(qn("w:t")); t.text = text; t.set(qn("xml:space"), "preserve"); return p
def strip(p):
    for tag in ("w:bookmarkStart", "w:bookmarkEnd", "w:proofErr"):
        for x in list(p.iter(qn(tag))): x.getparent().remove(x)
    for r in p.findall(qn("w:r")):
        if r.find(qn("w:t")) is None: p.remove(r)
    for r in p.findall(qn("w:r")):
        for x in list(r.iter(qn("w:lastRenderedPageBreak"))): r.remove(x)
    return p

proto_body = find("Năm vai trò truy cập hệ thống.")
def para(text, lead=None):
    p = strip(copy.deepcopy(proto_body))
    for r in p.findall(qn("w:r"))[1:]: p.remove(r)
    r = p.find(qn("w:r")); rpr = r.find(qn("w:rPr"))
    if rpr is not None:
        for tag in ("w:b", "w:bCs", "w:i", "w:iCs"):
            for x in rpr.findall(qn(tag)): rpr.remove(x)
    set_text(p, text)
    if lead:
        rb = copy.deepcopy(r); r.addprevious(rb); set_text_run(rb, lead + " ")
        rpr = rb.find(qn("w:rPr"))
        if rpr is None: rpr = rb.makeelement(qn("w:rPr"), {}); rb.insert(0, rpr)
        rpr.insert(0, rpr.makeelement(qn("w:b"), {}))
    return p
def set_text_run(r, text):
    t = r.find(qn("w:t")); t.text = text; t.set(qn("xml:space"), "preserve")
proto_note = find("Ghi chú Bảng 5.7.")
def note(text):
    p = strip(copy.deepcopy(proto_note)); return set_text(p, text)
cap13 = one([p for p in body.iter(qn("w:p")) if style(p) == "Caption" and T(p).startswith("Bảng 5.13.")], "cap 5.13")
tbl13 = cap13.getnext()
def caption(num, title):
    p = strip(copy.deepcopy(cap13)); ts = list(p.iter(qn("w:t")))
    assert T(p).startswith("Bảng 5.13."), T(p)
    ts[1].text = str(num); ts[2].text = f". {title}"; return p

def table(header, rows, widths, align):
    tb = copy.deepcopy(tbl13); trs = tb.findall(qn("w:tr")); h0, b0 = trs[0], trs[1]
    for tr in trs: tb.remove(tr)
    grid = tb.find(qn("w:tblGrid"))
    for g in list(grid): grid.remove(g)
    for w in widths: grid.append(grid.makeelement(qn("w:gridCol"), {qn("w:w"): str(w)}))
    def row(proto, cells, head):
        tr = copy.deepcopy(proto)
        tcs = tr.findall(qn("w:tc")); c0 = tcs[0]
        for tc in tcs: tr.remove(tc)
        for j, (v, w) in enumerate(zip(cells, widths)):
            tc = copy.deepcopy(c0)
            for q in tc.findall(qn("w:p"))[1:]: tc.remove(q)
            for x in list(tc.find(qn("w:tcPr"))):
                if x.tag in (qn("w:gridSpan"), qn("w:vMerge")): tc.find(qn("w:tcPr")).remove(x)
            tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(w))
            p = strip(tc.find(qn("w:p"))); set_text(p, v)
            p.find(qn("w:pPr") + "/" + qn("w:jc")).set(qn("w:val"), "center" if head else align[j])
            tr.append(tc)
        return tr
    tb.append(row(h0, header, True))
    for r in rows: tb.append(row(b0, r, False))
    return tb

# ------------------------------------------------------------ số liệu
vg = J["view-guard"]["summary"]; vpr = vg["viewVsCollectionPercent"]["perRound"]; gpr = vg["guardVsUnguardedPercent"]["perRound"]; p50 = vg["p50MedianMs"]
res = J["resources"]; net = J["resources-net"]; idle = {r["config"]: r["medianIdleCpuMsPerSecond"] for r in J["idle"]["rows"]}
cmp43 = one([c for c in net["comparisons"] if c["comparison"] == "C4/C3"], "C4/C3"); w43 = {x["workload"]: x for x in cmp43["perWorkload"]}
def client_pos(t, b, wid):
    g = lambda c: {r["block"]: one([w for w in r["workloads"] if f"{w['workloadId']}c{w['concurrency']}" == wid], wid)["clientCpuUsPerOp"] for r in res["records"] if r["config"] == c}
    T_, B_ = g(t), g(b); diffs = [T_[k] - B_[k] for k in T_]; return statistics.median(diffs), sum(x > 0 for x in diffs)
cl = {w: client_pos("C4", "C3", w) for w in ["W1c1", "W5c1", "W10c1"]}
nz = J["noise"]["summary"]; slow = J["noise"]["slowestRuns"]
e4 = J["order-e4"]["summary"]; e6 = J["order-e6"]["summary"]
r4 = {k: e4[k]["meanMs"] / e4["P"]["meanMs"] for k in "DHR"}

# ------------------------------------------------------------ 5.4.4
c6 = one([e for e in body if style(e) == "Heading1" and T(e).startswith("ĐÁNH GIÁ MỞ RỘNG")], "c6")
tk5 = c6.getprevious()
while not (style(tk5) == "Heading2" and T(tk5).strip() == "Tiểu kết chương"): tk5 = tk5.getprevious()
h3 = strip(copy.deepcopy(one([e for e in body if style(e) == "Heading3" and T(e).strip() == "Rủi ro còn lại sau C5"], "h3")))
set_text(h3, "Đo bổ sung: view, kiểm đầu vào, tài nguyên và nhiễu đồng thời (E19)")
env = J["resources"]["environment"]
c5w3 = res["table"]["C5"]["W3c1"]["p50Ms"]
blocks = [h3,
  para(f"Mục này đo bổ sung bốn điểm mà RCBD chưa trả lời: chi phí đọc qua view và chi phí kiểm đầu vào của C5, tài nguyên của H2, và độ nhiễu ở W8, W9. Các phép đo chạy từ 15:37 đến 16:43 UTC ngày 18/12/2026 trên máy Ryzen 5 5500U, là máy của benchmark gốc (Bảng 3.1), với Docker {env['docker']['serverVersion']} trên WSL2 và Node.js {env['node'][1:]}. Image MongoDB, driver, giới hạn container (2 CPU, 4 GiB) và dataset giống RCBD. Máy này chậm hơn máy i7-14700K của RCBD: p50 của W3 ở C5 là {vn(c5w3, 3)} ms, so với 0,486 ms ở Bảng 5.6, và cùng cỡ với p50 2,396 ms của W3 ở C4 trong benchmark gốc. Vì vậy chỉ so sánh tương đối giữa các phương án trong cùng lượt đo. Mỗi phần dùng container dựng mới, thứ tự phương án hoán vị ngẫu nhiên trong mỗi vòng, và tài khoản ứng dụng hoặc tài khoản ít quyền, không dùng root để đo (E19)."),
  caption(14, "Chi phí đọc qua view và kiểm đầu vào ở C5"),
  table(["Phép đo", "Tài khoản", "p50 (ms)", "Chênh lệch so với đối chứng", "Số vòng tăng"],
        [["V0 – đọc employees theo employeeCode, chỉ lấy 7 trường của view (đối chứng)", "app", vn(p50["V0_collection_app"], 3), "—", "—"],
         ["V1 – đọc view employees_directory theo employeeCode", "hr_staff", vn(p50["V1_view_hr_staff"], 3), f"{vn(vg['viewVsCollectionPercent']['median'], 2, True)}% [{vn(min(vpr), 2, True)}; {vn(max(vpr), 2, True)}]", f"{sum(x > 0 for x in vpr)}/20"],
         ["G0 – findOne theo employeeCode và email, không kiểm đầu vào (đối chứng)", "app", vn(p50["G0_unguarded_app"], 3), "—", "—"],
         ["G1 – safeEmployeeLookup: kiểm kiểu, mẫu và khóa toán tử rồi mới truy vấn", "app", vn(p50["G1_safeEmployeeLookup_app"], 3), f"{vn(vg['guardVsUnguardedPercent']['median'], 2, True)}% [{vn(min(gpr), 2, True)}; {vn(max(gpr), 2, True)}]", f"{sum(x > 0 for x in gpr)}/20"]],
        [3700, 1150, 1100, 2020, 1150], ["left", "center", "center", "center", "center"]),
  note(f"Ghi chú Bảng 5.14. Nguồn: extension/e19/view-guard.json [E19]. 20 vòng, mỗi vòng chạy cả bốn phép đo theo thứ tự ngẫu nhiên, mỗi phép đo 1.000 thao tác sau 200 lượt warm-up. p50 là trung vị qua 20 vòng của p50 từng vòng. Chênh lệch là trung vị của tỷ lệ tính trong từng vòng; trong ngoặc là giá trị nhỏ nhất và lớn nhất qua 20 vòng. Theo explain, V0 và V1 đều dùng IXSCAN và chỉ xét 1 key. V0 và V1 dùng hai tài khoản khác nhau, nên chênh lệch gồm cả phần khác biệt tài khoản; phép đo không tách được phần này. Riêng hàm kiểm đầu vào, gọi 200.000 lần mà không truy vấn server, tốn trung vị {vn(vg['guardOnlyMicroseconds']['median'], 3)} µs mỗi lần ({vn(vg['guardOnlyMicroseconds']['min'], 3)}–{vn(vg['guardOnlyMicroseconds']['max'], 3)} µs qua 20 lần lặp)."),
  para(f"Ở C5, hr_staff và auditor chỉ đọc được qua view. Một lần tra cứu như vậy chậm hơn khoảng {vn(vg['viewVsCollectionPercent']['median'], 1)}% (khoảng {vn(p50['V1_view_hr_staff'] - p50['V0_collection_app'], 2)} ms ở p50) so với đọc thẳng collection, và chậm hơn ở cả 20 vòng. Phần chênh này không nằm trong C5/C4 của Bảng 5.7, vì RCBD chỉ đo tài khoản ứng dụng. Ngược lại, kiểm đầu vào ở ứng dụng không phân biệt được với 0: chỉ {sum(x > 0 for x in gpr)}/20 vòng chậm hơn, và riêng phần kiểm chỉ tốn chưa tới 1 µs, so với khoảng 2,4 ms của một lần truy vấn.", "Diễn giải phần view và kiểm đầu vào."),
  caption(15, "CPU và RAM theo cấu hình, đo bằng bộ đếm cgroup"),
  table(["Cấu hình", "RAM đỉnh (MiB)", "CPU nền khi rảnh (ms CPU/s)", "CPU client W1 (µs/thao tác)", "CPU client W5 (µs/thao tác)", "CPU client W10 (µs/thao tác)", "CPU server thuần W10 (µs/thao tác)"],
        [[c, vn(res["table"][c]["memoryPeakMiB"], 1), vn(idle[c], 1), vn(res["table"][c]["W1c1"]["clientCpuUsPerOp"], 1), vn(res["table"][c]["W5c1"]["clientCpuUsPerOp"], 1), vn(res["table"][c]["W10c1"]["clientCpuUsPerOp"], 1), vn(net["table"][c]["W10c1"]["netServerCpuUsPerOp"], 1)] for c in ["C0", "C1", "C2", "C3", "C4", "C5"]],
        [1000, 1250, 1350, 1350, 1350, 1400, 1420], ["center"] * 7),
  note(f"Ghi chú Bảng 5.15. Nguồn: extension/e19/resources.json, resources-net.json, idle.json [E19]. Thiết kế như RCBD nhưng với {res['blocks']} khối. Mỗi khối chạy C0–C5 theo thứ tự ngẫu nhiên trên container mới, với 8 workload của RCBD, bằng tài khoản app. Số trong bảng là trung vị qua {res['blocks']} khối. RAM đỉnh là memory.peak của cgroup tính từ lúc container khởi động, gồm cả lúc nạp dữ liệu. CPU client là CPU của tiến trình Node chạy benchmark; ở C4 và C5, phần này gồm cả mã hóa và giải mã CSFLE. CPU server thuần lấy CPU của cgroup trong lượt đo, trừ đi CPU nền nhân với thời gian lượt đo, rồi chia cho số thao tác. CPU nền đo riêng bằng 6 cửa sổ 10 giây cho mỗi cấu hình và dao động khoảng ±50 ms/s giữa các cửa sổ. Mọi lượt đều có số đọc cgroup trước và sau, khác với docker stats ở mục 4.2."),
  para(f"RAM đỉnh tăng từ {vn(res['table']['C0']['memoryPeakMiB'], 1)} MiB ở C0 lên {vn(res['table']['C1']['memoryPeakMiB'], 1)}–{vn(res['table']['C2']['memoryPeakMiB'], 1)} MiB ở C1, C2 và {vn(res['table']['C3']['memoryPeakMiB'], 1)} MiB ở C3. Ở C4 và C5, RAM đỉnh vẫn là {vn(res['table']['C4']['memoryPeakMiB'], 1)} và {vn(res['table']['C5']['memoryPeakMiB'], 1)} MiB, tức CSFLE và các thay đổi của C5 không làm tăng RAM của server trong phép đo này. Chi phí tài nguyên của CSFLE nằm ở client. So với C3 trong cùng khối, CPU của tiến trình benchmark ở C4 tăng trung vị {vn(cl['W1c1'][0], 1)} µs mỗi thao tác ở W1 ({cl['W1c1'][1]}/10 khối), {vn(cl['W5c1'][0], 1)} µs ở W5 ({cl['W5c1'][1]}/10) và {vn(cl['W10c1'][0], 1)} µs ở W10 ({cl['W10c1'][1]}/10). Ở phía server, CPU nền của mongod khi rảnh đã là {vn(min(idle.values()), 0)}–{vn(max(idle.values()), 0)} ms CPU mỗi giây, cao hơn ở các cấu hình có TLS, và cùng cỡ với chi phí của chính các thao tác. Sau khi trừ CPU nền, chênh lệch giữa các lớp ở server không nhất quán giữa các khối: phần lớn các so sánh chỉ dương ở 3–7/10 khối, và có so sánh ra số âm như C1/C0. Ngoại lệ là C4/C3 ở W1, W2 và W10, dương ở {w43['W1c1']['positiveBlocks']}, {w43['W2c1']['positiveBlocks']} và {w43['W10c1']['positiveBlocks']}/10 khối, với mức tăng {vn(w43['W2c1']['netServerDiffUsPerOp'], 0)}–{vn(max(w43['W1c1']['netServerDiffUsPerOp'], w43['W10c1']['netServerDiffUsPerOp']), 0)} µs mỗi thao tác. Điều này phù hợp với document có ba trường mã hóa lớn hơn khoảng 82,7% (Bảng 6.1). Vế tài nguyên của H2 vì vậy được trả lời một phần: CSFLE tốn CPU ở client và không tốn thêm RAM ở server, còn CPU phía server theo từng lớp chưa đo được đủ chính xác trên Docker Desktop.", "Tài nguyên (H2)."),
  para(f"Phép đo chạy trên C2 với W8, W9 (10 client) và W3 đơn luồng làm đối chứng, qua 20 vòng. Trong mỗi vòng, container được đặt giới hạn 2 hoặc 4 CPU bằng docker update, theo thứ tự ngẫu nhiên. Với 2 CPU, cgroup ghi nhận throttling ở {nz['W8c10@2cpu']['runsThrottled']}/20 lượt W8 và {nz['W9c10@2cpu']['runsThrottled']}/20 lượt W9, tổng thời gian bị hãm là {vn(nz['W8c10@2cpu']['throttledMsTotal'], 0)} ms và {vn(nz['W9c10@2cpu']['throttledMsTotal'], 0)} ms. Với 4 CPU, không lượt nào bị hãm. Độ phân tán của p50 qua các vòng (IQR chia trung vị) là {vn(nz['W8c10@2cpu']['p50IqrOverMedianPercent'], 1)}% so với {vn(nz['W8c10@4cpu']['p50IqrOverMedianPercent'], 1)}% ở W8, và {vn(nz['W9c10@2cpu']['p50IqrOverMedianPercent'], 1)}% so với {vn(nz['W9c10@4cpu']['p50IqrOverMedianPercent'], 1)}% ở W9. Với đối chứng W3, hai con số là {vn(nz['W3c1@2cpu']['p50IqrOverMedianPercent'], 1)}% và {vn(nz['W3c1@4cpu']['p50IqrOverMedianPercent'], 1)}%. Trung vị p50 gần như không đổi: W8 là {vn(nz['W8c10@2cpu']['p50Median'], 3)} và {vn(nz['W8c10@4cpu']['p50Median'], 3)} ms, W9 là {vn(nz['W9c10@2cpu']['p50Median'], 3)} và {vn(nz['W9c10@4cpu']['p50Median'], 3)} ms. Hai lượt W8 chậm nhất (×{vn(slow[0]['relToMedian'], 2)} và ×{vn(slow[1]['relToMedian'], 2)} so với trung vị) chạy với 2 CPU và có throttling. Lượt chậm thứ ba (×{vn(slow[2]['relToMedian'], 2)}) lại chạy với 4 CPU và không bị hãm. Không lượt nào chậm tới ×3 như các điểm nhiễu của RCBD (×3,46 đến ×12,06). Như vậy, giới hạn 2 CPU góp một phần vào độ phân tán khi có 10 client, nhưng không giải thích được các điểm nhiễu lớn của RCBD. Các điểm đó không lặp lại trong 120 lượt trên máy này, và vai trò của việc lập lịch CPU trên Docker Desktop vẫn chưa tách được.", "Nhiễu ở W8, W9.")]
for e in blocks: tk5.addprevious(e)
log.append(f"thêm 5.4.4 E19: {len(blocks)} phần tử")

# ------------------------------------------------------------ Chương 6
pR = find("R chậm ×153,97 (162,534 ms mỗi lần tra cứu)")
pR.addnext(para(f"Phần tra cứu được chạy lại ngày 18/12/2026 trên máy của mục 5.4.4: 10 lần lặp, thứ tự P, D, H, R hoán vị ngẫu nhiên trong mỗi lần lặp. Tài khoản đo là e19_reader, chỉ có quyền find trên crypto_lab và key vault; root chỉ dùng để dựng collection. Độ trễ trung bình đo được: P {vn(e4['P']['meanMs'], 3)} ms, D {vn(e4['D']['meanMs'], 3)} ms (×{vn(r4['D'], 2)}), H {vn(e4['H']['meanMs'], 3)} ms (×{vn(r4['H'], 2)}), R {vn(e4['R']['meanMs'], 3)} ms (×{vn(r4['R'], 2)}). Tỷ số của D lặp lại đúng ×1,16 của Bảng 6.1. H không còn chậm hơn D như ở Bảng 6.1 (×1,33). Phần chênh giữa H và D trong lần đo gốc có thể đến từ thứ tự đo (H luôn đo sau D), nhưng E19 chạy trên máy khác, nên không tách được thứ tự khỏi khác biệt giữa hai máy. Thời gian của R gần như không đổi (161,5 so với 162,5 ms), vì chi phí của R nằm ở việc giải mã phía client; tỷ số của R nhỏ hơn chỉ vì P trên máy này chậm hơn. Nguồn: extension/e19/order-e4.json [E19].", "Chạy lại theo thứ tự ngẫu nhiên (E19)."))
replace(find("Thứ tự đo cố định P → D → H → R."), "Thứ tự đo cố định P → D → H → R.", "Thứ tự đo cố định P → D → H → R; cuối mục 6.1.2 có kết quả chạy lại theo thứ tự ngẫu nhiên (E19).")
pI = find("Insert đơn lẻ. p50 của QE là 10,98 ms so với 6,70 ms của P.")
replace(pI, "Hàng này đo theo thứ tự cố định nên chỉ là số mô tả.",
  f"Hàng này đo theo thứ tự cố định nên chỉ là số mô tả. E19 chạy lại phần insert và truy vấn bằng trên một replica set mới: 10 lần lặp, thứ tự P, D, QE hoán vị ngẫu nhiên trong mỗi lần lặp, bằng tài khoản app (role qe_application), write concern majority. Kết quả insert: p50 của P, D, QE là {vn(e6['insert']['P']['p50Ms'], 2)}, {vn(e6['insert']['D']['p50Ms'], 2)} và {vn(e6['insert']['QE']['p50Ms'], 2)} ms; p95 là {vn(e6['insert']['P']['p95Ms'], 2)}, {vn(e6['insert']['D']['p95Ms'], 2)} và {vn(e6['insert']['QE']['p95Ms'], 2)} ms. p95 của P không còn cao hơn D như ở Bảng 6.6 (37,87 ms). Con số đó có thể do P luôn được đo đầu tiên; vì E19 chạy trên máy khác, phép đo không tách được nguyên nhân này khỏi khác biệt giữa hai máy. Kết quả truy vấn bằng: p50 của P là {vn(e6['equality']['P']['p50Ms'], 3)} ms, D {vn(e6['equality']['D']['p50Ms'], 3)} ms (×{vn(e6['equality']['D']['p50Ms'] / e6['equality']['P']['p50Ms'], 2)}), QE {vn(e6['equality']['QE']['p50Ms'], 3)} ms (×{vn(e6['equality']['QE']['p50Ms'] / e6['equality']['P']['p50Ms'], 2)}, so với ×2,03 ở Bảng 6.6). Thứ hạng P ≈ D < QE giữ nguyên ở cả insert lẫn truy vấn bằng. Độ trễ tuyệt đối khác Bảng 6.6 vì E19 chạy trên máy Ryzen, còn E6 chạy trên máy i7 (mục 5.4.4). Nguồn: extension/e19/order-e6.json [E19].")
replace(find("các phép đo hiệu năng ở mục 6.3.3 và 6.4 dùng tài khoản root"), "dùng tài khoản root (run-replica-qe.mjs).", "dùng tài khoản root (run-replica-qe.mjs). E19 chạy lại phần insert và truy vấn bằng của mục 6.4 bằng tài khoản này (mục 6.4.2).")

# ------------------------------------------------------------ các câu khác
replace(find("Workload đồng thời nhiễu hơn."), "Nguyên nhân chưa được cách ly. Hai giả thuyết phù hợp với hiện tượng nhưng chưa được kiểm là lập lịch CPU của Docker Desktop trên Windows và giới hạn 2 CPU của container khi chạy 10 client đồng thời.",
  "Có hai giả thuyết về nguyên nhân: lập lịch CPU của Docker Desktop trên Windows, và giới hạn 2 CPU của container khi chạy 10 client đồng thời. E19 (mục 5.4.4) kiểm được một phần: giới hạn 2 CPU góp vào độ phân tán nhưng không giải thích hết các điểm nhiễu, còn vai trò của Docker Desktop chưa tách được.")
replace(find("Phần tài nguyên của H2 không được RCBD đo"), "vì RCBD không lấy mẫu CPU và RAM.", "vì RCBD không lấy mẫu CPU và RAM; mục 5.4.4 đo bổ sung bằng bộ đếm cgroup (E19).")
replace(find("Phần tài nguyên của H2 chưa kết luận được, vì 350/800"), "không có mẫu Docker stats hoàn tất trong cửa sổ đo.", "không có mẫu Docker stats hoàn tất trong cửa sổ đo. Mục 5.4.4 đo lại phần này bằng bộ đếm cgroup (E19).")
replace(find("RQ2 – Mỗi lớp tốn bao nhiêu"), "Phần tài nguyên của H2 chưa kết luận được do thiếu mẫu đo.",
  f"Phần tài nguyên của H2 chỉ kết luận được một phần (E19). CSFLE không làm tăng RAM của server, và chi phí CPU của nó nằm chủ yếu ở client: {vn(cl['W1c1'][0], 0)}–{vn(cl['W10c1'][0], 0)} µs mỗi thao tác ở W1, W5, W10. CPU phía server theo từng lớp chưa tách được khỏi CPU nền của mongod. Đọc qua view ở C5 chậm hơn đọc thẳng collection khoảng {vn(vg['viewVsCollectionPercent']['median'], 1)}%, còn kiểm đầu vào không có chi phí đo được.")
replace(find("Tính hợp lệ nội tại."), "Các phép đo ở Chương 6 (E4, E6) chạy theo thứ tự cố định và bằng tài khoản root, ngoài ngữ cảnh RBAC của SecureHR; vì vậy các chênh lệch nhỏ giữa phương án, như p95 insert của P cao hơn D và QE ở Bảng 6.6, có thể do thứ tự chạy và chưa được giải thích.",
  "Các phép đo gốc ở Chương 6 (E4, E6) chạy theo thứ tự cố định và bằng tài khoản root. E19 chạy lại phần tra cứu của E4, cùng phần insert và truy vấn bằng của E6, theo thứ tự ngẫu nhiên bằng tài khoản ít quyền. Thứ hạng giữa các phương án giữ nguyên. Riêng H không còn chậm hơn D, và p95 insert của P không còn cao hơn D và QE (mục 6.1.2, 6.4.2). Phần lưu trữ, rò rỉ tần suất và quản lý khóa không phụ thuộc thứ tự chạy nên không chạy lại. E19 chạy trên máy Ryzen của benchmark gốc, không phải máy i7 của E4 và E6, nên hai thay đổi này có thể do thứ tự chạy hoặc do khác máy.")
replace(find("Tính hợp lệ cấu trúc."), "chi phí đọc qua view employees_directory của hr_staff, auditor và chi phí kiểm đầu vào ở ứng dụng chưa được đo. Vế tài nguyên của H2 chưa kiểm được: script lấy mẫu docker stats theo chu kỳ 500 ms nên 350/800 lượt của benchmark gốc không có mẫu hợp lệ, và RCBD không đo CPU, RAM.",
  "chi phí đọc qua view employees_directory và chi phí kiểm đầu vào được đo riêng ở E19 (mục 5.4.4). Vế tài nguyên của H2 chỉ được trả lời một phần. docker stats thiếu mẫu ở 350/800 lượt của benchmark gốc. E19 đo bằng bộ đếm cgroup và cho thấy RAM của server không tăng theo CSFLE, nhưng CPU phía server theo từng lớp không tách được khỏi CPU nền của mongod trên Docker Desktop.")
p = find("Đo tài nguyên bằng bộ đếm cgroup đọc trước và sau mỗi lượt")
set_text(p, f"Đo lại CPU phía server trên máy Linux không qua Docker Desktop, hoặc với nhiều khối hơn. Trên Docker Desktop, CPU nền của mongod khi rảnh ({vn(min(idle.values()) / 1000, 2)}–{vn(max(idle.values()) / 1000, 2)} lõi) cùng cỡ với chi phí của mỗi thao tác, nên che mất chênh lệch giữa các lớp (E19).")

# ------------------------------------------------------------ phụ lục
def tbl_with(*subs): return one([tb for tb in body.iter(qn("w:tbl")) if all(s in T(tb) for s in subs)], subs)
def add_row(tbl, after_code, cells):
    tr = one([r for r in tbl.findall(qn("w:tr")) if T(r.findall(qn("w:tc"))[0]).strip() == after_code], after_code)
    nr = copy.deepcopy(tr); tr.addnext(nr)
    for tc, v in zip(nr.findall(qn("w:tc")), cells):
        for q in tc.findall(qn("w:p"))[1:]: tc.remove(q)
        set_text(strip(tc.find(qn("w:p"))), v)
add_row(tbl_with("E18", "Bootstrap theo khối"), "E18", ["E19", "Đo bổ sung: chi phí view và kiểm đầu vào (C5), CPU và RAM bằng cgroup (10 khối RCBD), nhiễu W8/W9 với 2 và 4 CPU, chạy lại E4 và E6 theo thứ tự ngẫu nhiên bằng tài khoản ít quyền", "18/12, 15:37–16:43", "Ryzen 5 5500U", "5.4.4, 6.1.2, 6.4.2"])
add_row(tbl_with("E18", "rcbd-block-bootstrap.json"), "E18", ["E19", "extension/e19/ (view-guard, resources, resources-net, idle, noise, order-e4, order-e6 .json; script scripts/extra/run-e19.mjs, e19-resources-net.mjs)"])
log.append("thêm E19 vào hai bảng phụ lục")

# ------------------------------------------------------------ Bảng 5.7: nới cột để "Workload tăng" và "+12,86%" không ngắt dòng
t57 = tbl_with("Workload tăng", "CI95 theo khối (%)")
W57 = [1550, 1050, 1400, 1400, 1200, 1350, 1170]
assert sum(W57) == sum(int(g.get(qn("w:w"))) for g in t57.find(qn("w:tblGrid"))), "tổng độ rộng Bảng 5.7"
for g, w in zip(t57.find(qn("w:tblGrid")), W57): g.set(qn("w:w"), str(w))
for tr in t57.findall(qn("w:tr")):
    for tc, w in zip(tr.findall(qn("w:tc")), W57): tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(w))
log.append("Bảng 5.7: chỉnh độ rộng cột")

d.save(OUT)
print("\n".join(log)); print("Đã ghi", OUT)
