"""Vẽ lại các hình của báo cáo bằng tiếng Việt, dấu phẩy thập phân, mốc trục tròn.
Chỉ đọc tệp kết quả trong MongoDB/benchmark (không đo thêm). Ghi PNG vào hinh_moi/.
Chạy từ thư mục gốc:  python -X utf8 cong_cu/ve_hinh_bao_cao.py"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "MongoDB/benchmark"
OUT = ROOT / "hinh_moi"; OUT.mkdir(exist_ok=True)
COL = {"C0": "#6b7280", "C1": "#2563eb", "C2": "#0891b2", "C3": "#7c3aed", "C4": "#dc2626", "C5": "#16a34a"}
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e5e5e5", "axes.axisbelow": True,
                     "axes.titlesize": 12, "axes.titleweight": "bold", "legend.frameon": False})
W = 6.3  # inch, vừa bề rộng trang
def vn(x, d=None):
    s = f"{x:,.{d}f}" if d is not None else (f"{x:,.0f}" if float(x).is_integer() else f"{x:,}")
    return s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")
def axfmt(ax, axis="y", d=None):
    f = FuncFormatter(lambda v, _: vn(v, d) if d is not None else vn(round(v, 6)))
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)
def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / f"{name}.png", dpi=200); plt.close(fig); print("ghi", name)

# ---------- Chương 4: benchmark gốc (E1) ----------
rows = list(csv.DictReader(open(B / "summary/benchmark-summary.csv", encoding="utf8")))
def val(cfg, w, c, key): return float(next(r for r in rows if r["config"] == cfg and r["workloadId"] == w and r["concurrency"] == str(c))[key])
CF = ["C0", "C1", "C2", "C3", "C4"]
WL = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W10"]
NAME = {"W1": "W1\nInsert", "W2": "W2\nĐọc _id", "W3": "W3\nĐọc index", "W4": "W4\nUpdate", "W5": "W5\nUpdate\nnhạy cảm",
        "W6": "W6\nDelete", "W7": "W7\nAggregate", "W10": "W10\nRoundtrip\nnhạy cảm"}
def grouped(key, ylabel, name, d=None):
    fig, ax = plt.subplots(figsize=(W, 3.4)); x = np.arange(len(WL)); bw = 0.16
    for i, c in enumerate(CF):
        ax.bar(x + (i - 2) * bw, [val(c, w, 1, key) for w in WL], bw, color=COL[c], label=c)
    ax.set_xticks(x, [NAME[w] for w in WL], fontsize=8.5); ax.set_ylabel(ylabel)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10])); axfmt(ax, d=d)
    ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=9); ax.grid(axis="x", visible=False)
    save(fig, name)
grouped("averageLatencyMs", "Độ trễ trung bình (ms)", "hinh_4_1_do_tre_trung_binh")
grouped("throughputOpsPerSecond", "Throughput (thao tác/giây)", "hinh_4_2_throughput")
grouped("p95LatencyMs", "Độ trễ p95 (ms)", "hinh_4_3_do_tre_p95")

fig, ax = plt.subplots(figsize=(W, 3.2)); cc = [1, 5, 10, 20]
for c in CF: ax.plot(cc, [val(c, "W8", k, "throughputOpsPerSecond") for k in cc], marker="o", color=COL[c], label=c)
ax.set_xticks(cc); ax.set_xlabel("Số client đồng thời"); ax.set_ylabel("Throughput (thao tác/giây)"); ax.set_ylim(0, 2000)
ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10])); axfmt(ax); ax.legend(ncol=5, fontsize=9)
save(fig, "hinh_4_4_throughput_dong_thoi_w8")

fig, ax = plt.subplots(figsize=(W, 3.0)); x = np.arange(2); bw = 0.3
for i, c in enumerate(["C3", "C4"]):
    v = [val(c, w, 1, "averageLatencyMs") for w in ("W5", "W10")]
    bars = ax.bar(x + (i - 0.5) * bw, v, bw, color=COL[c], label=c)
    for b_, y in zip(bars, v): ax.text(b_.get_x() + b_.get_width() / 2, y + 0.06, vn(y, 3), ha="center", fontsize=9)
ax.set_xticks(x, ["W5 Update trường nhạy cảm", "W10 Roundtrip trường nhạy cảm"]); ax.set_ylabel("Độ trễ trung bình (ms)")
ax.set_ylim(0, 6.2); axfmt(ax, d=1); ax.legend(fontsize=9, loc="upper left"); ax.grid(axis="x", visible=False)
save(fig, "hinh_4_5_chi_phi_csfle")

# ---------- Hình 5.1: RCBD (E2), tỷ số trong cùng khối, trung vị và IQR qua 20 khối ----------
R = B / "extension/rcbd"; design = json.load(open(R / "design.json", encoding="utf8"))
keys = [f'{w["workloadId"]}c{w["concurrency"]}' for w in design["workloads"]]
p50 = {}
for f in (R / "raw").glob("*.json"):
    rec = json.load(open(f, encoding="utf8"))
    for w in rec["workloads"]:
        p50.setdefault(rec["config"], {}).setdefault(f'{w["workloadId"]}c{w["concurrency"]}', {})[rec["block"]] = float(np.percentile(w["latenciesMs"], 50))
CF6 = ["C0", "C1", "C2", "C3", "C4", "C5"]
fig, ax = plt.subplots(figsize=(W, 3.6)); x = np.arange(len(keys)); bw = 0.135
for i, c in enumerate(CF6[1:]):
    med, lo, hi = [], [], []
    for k in keys:
        r = [100 * p50[c][k][b] / p50["C0"][k][b] for b in sorted(p50["C0"][k])]
        q1, m, q3 = np.percentile(r, [25, 50, 75]); med.append(m); lo.append(m - q1); hi.append(q3 - m)
    ax.bar(x + (i - 2) * bw, med, bw, color=COL[c], label=c, yerr=[lo, hi], capsize=1.5, error_kw={"elinewidth": 0.7, "ecolor": "#333"})
ax.axhline(100, color="#444", lw=1, ls="--"); ax.set_ylim(50, None)
ax.set_xticks(x, [k.replace("c", " · c=") for k in keys], fontsize=9)
ax.set_ylabel("p50 so với C0 trong cùng khối (%)"); axfmt(ax); ax.legend(ncol=5, fontsize=9, loc="upper left")
ax.grid(axis="x", visible=False)
save(fig, "hinh_5_1_rcbd_tuong_doi")

# ---------- Hình 5.3: ma trận tấn công (E3; C5 sau sửa quyền ở E11 cho cùng kết quả) ----------
am = json.load(open(B / "extension/attack-matrix/attack-matrix.json", encoding="utf8"))
TITLE = {"A1": "Đọc dữ liệu không xác thực", "A2": "Lạm quyền tài khoản ứng dụng (đọc salaries, drop)",
         "A3": "Nhân viên quyền thấp đọc trường nhạy cảm", "A4": "Nghe lén đường truyền (thụ động)",
         "A5": "DBA/root hoặc server bị chiếm đọc dữ liệu", "A6": "Lấy cắp tệp dữ liệu, mở bằng --noauth",
         "A7": "JavaScript injection phía server ($where)", "A8": "Operator injection ($ne), gọi thẳng hàm tra cứu",
         "A9": "Client ghi trường nhạy cảm dạng rõ"}
ids = [a["id"] for a in am["attacks"]]; thr = {a["id"]: a["threat"] for a in am["attacks"]}
fig, ax = plt.subplots(figsize=(W, 4.6)); L, CW = 4.55, 0.92
ax.set_xlim(0, L + 6 * CW + 0.05); ax.set_ylim(len(ids) + 1.0, -0.9); ax.axis("off")
for j, c in enumerate(CF6): ax.text(L + j * CW + CW / 2, -0.45, c, ha="center", fontweight="bold")
for i, a in enumerate(ids):
    ax.text(0, i + 0.10, f"{a} · {thr[a]}", fontweight="bold", fontsize=9)
    ax.text(0, i + 0.50, TITLE[a], fontsize=7.6, color="#444")
    for j, c in enumerate(CF6):
        ok = am["matrix"][c][a]["outcome"] == "BLOCKED"; app = ok and c == "C5" and a == "A8"
        ax.add_patch(plt.Rectangle((L + j * CW + 0.02, i - 0.12), CW - 0.04, 0.82, color="#fde68a" if app else ("#dcfce7" if ok else "#fee2e2")))
        ax.text(L + j * CW + CW / 2, i + 0.29, ("Chặn ở\nứng dụng" if app else "Bị chặn") if ok else "Thành công",
                ha="center", va="center", fontsize=7 if app else 7.6, color="#166534" if ok else "#991b1b")
yt = len(ids) + 0.4
ax.text(0, yt, "Số tấn công bị chặn", fontweight="bold", fontsize=9.5)
for j, c in enumerate(CF6):
    n = sum(am["matrix"][c][a]["outcome"] == "BLOCKED" for a in ids)
    ax.text(L + j * CW + CW / 2, yt, f"{n}/9", ha="center", fontweight="bold", fontsize=9.5)
save(fig, "hinh_5_3_ma_tran_tan_cong")

# ---------- Hình 6.3: phân tích tần suất (E4) ----------
eq = json.load(open(B / "extension/encrypted-query/encrypted-query.json", encoding="utf8"))["leakage"]
fig, ax = plt.subplots(figsize=(W, 3.2)); x = np.arange(2); bw = 0.34; bases = []
for i, (k, lab, colr) in enumerate([("exactAuxiliary", "Dữ liệu phụ trợ chính xác", "#ea580c"), ("independentAuxiliary", "Dữ liệu phụ trợ độc lập", "#2563eb")]):
    v = [eq[m][k]["recoveryRatePercent"] for m in ("D", "R")]
    bars = ax.bar(x + (i - 0.5) * bw, v, bw, color=colr, label=lab)
    for b_, y in zip(bars, v): ax.text(b_.get_x() + b_.get_width() / 2, max(y, 6) + 2, vn(y, 2) + "%", ha="center", fontsize=9)
    base = eq["D"][k]["blindGuessBaselinePercent"]; bases.append(vn(base, 2)); ax.axhline(base, color=colr, ls="--", lw=0.9)
ax.annotate(f"Đoán mù: {bases[0]}% (phụ trợ chính xác), {bases[1]}% (phụ trợ độc lập)", xy=(1.45, 5.5), xytext=(1.6, 30),
            ha="right", fontsize=8.5, arrowprops={"arrowstyle": "->", "color": "#555"})
ax.set_xticks(x, ["D – Deterministic CSFLE\n(20 ciphertext khác nhau)", "R – Randomized CSFLE\n(10.000 ciphertext khác nhau)"])
ax.set_ylabel("Bản ghi bị khôi phục (%)"); ax.set_ylim(0, 112); ax.set_xlim(-0.6, 1.65); axfmt(ax)
ax.legend(fontsize=9, loc="upper right"); ax.grid(axis="x", visible=False)
save(fig, "hinh_6_3_tan_cong_tan_suat")

# ---------- Hình 6.4: replica set và QE (E6), p50, thang log ----------
rq = json.load(open(B / "extension/replica-qe/replica-qe.json", encoding="utf8"))
groups = [("Truy vấn bằng citizenId", rq["equality"], 3), ("Truy vấn khoảng salary", rq["range"], 2), ("Insert một document (w:majority)", rq["insertLatency"], 2)]
fig, ax = plt.subplots(figsize=(W, 3.4)); y = 0; ticks = []
for name, g, d in groups:
    base = g["P"]["p50Ms"]; ticks.append((y + 1, name))
    for k, lab, colr in [("P", "P – plaintext", "#2563eb"), ("D", "D – deterministic", "#ea580c"), ("QE", "QE – Queryable Encryption", "#0d9488")]:
        if k in g:
            v = g[k]["p50Ms"]; ax.barh(y, v, 0.8, color=colr, label=lab if name == groups[0][0] else None)
            ax.text(v * 1.08, y, f"{vn(v, d)} ms" + ("" if k == "P" else f" (×{vn(v / base, 1)})"), va="center", fontsize=8.5)
        else: ax.text(0.12, y, "D: không hỗ trợ truy vấn khoảng", va="center", fontsize=8.5, color="#555")
        y += 1
    y += 0.8
ax.set_xscale("log"); ax.set_xlim(0.1, 200); ax.invert_yaxis()
ax.set_yticks([t for t, _ in ticks], [n for _, n in ticks]); ax.set_xlabel("Độ trễ p50 (ms, thang log)")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: vn(v, 1) if v < 1 else vn(v, 0)))
ax.legend(fontsize=9, ncol=3, loc="lower center", bbox_to_anchor=(0.4, 1.0)); ax.grid(axis="y", visible=False)
save(fig, "hinh_6_4_replica_qe")
