"""Vẽ lại Hình 5.2 (chi phí trung vị theo lớp: benchmark gốc và RCBD) cho bản v4.
- Benchmark gốc (E1-TK): benchmark/summary/statistical-tests.json, layerSummary (trung vị qua 16 tổ hợp,
  CI bootstrap qua 16 tổ hợp của script gốc).
- RCBD (E2, E18): benchmark/extension/reanalysis/rcbd-block-bootstrap.json (trung vị qua 8 workload,
  CI95 bootstrap theo khối, 10.000 lần rút 20 khối).
Không có tiêu đề trong ảnh (tên hình nằm ở chú thích của báo cáo). Chỉ đọc tệp kết quả, không đo thêm.
Chạy từ thư mục gốc:  python -X utf8 cong_cu/ve_hinh_5_2.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "MongoDB/benchmark"
OUT = ROOT / "hinh_moi"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False})

def vn(x, d=2):
    s = f"{x:+.{d}f}".replace(".", ",")
    return s.replace("-", "\u2212")

orig = {r["comparison"]: r for r in json.load(open(B / "summary/statistical-tests.json", encoding="utf8"))["layerSummary"]}
rcbd = {r["comparison"]: r for r in json.load(open(B / "extension/reanalysis/rcbd-block-bootstrap.json", encoding="utf8"))["rows"]}
LAYERS = [("C1/C0", "Xác thực"), ("C2/C1", "Phân quyền tối thiểu (RBAC)"), ("C3/C2", "TLS"),
          ("C4/C3", "CSFLE tường minh"), ("C5/C4", "Các thay đổi của C5")]
BLUE, ORANGE = "#1f5fbf", "#d9640f"

fig, ax = plt.subplots(figsize=(6.3, 3.9))
for i, (cmp_, name) in enumerate(LAYERS):
    y = len(LAYERS) - 1 - i
    if cmp_ in orig:
        r = orig[cmp_]; lo, hi = map(float, r["medianLatencyChangeBootstrapCi95"].strip("[]").split(";"))
        m = r["medianLatencyChangePercent"]
        ax.plot([lo, hi], [y + 0.15] * 2, color=BLUE, lw=2, solid_capstyle="round")
        ax.plot(m, y + 0.15, "o", color=BLUE, ms=6)
        ax.text(hi + 0.4, y + 0.15, vn(m), va="center", fontsize=9.5, color=BLUE)
    r = rcbd[cmp_]; lo, hi = r["blockBootstrapCi95"]; m = r["medianLatencyChangePercent"]
    ax.plot([lo, hi], [y - 0.15] * 2, color=ORANGE, lw=2, solid_capstyle="round")
    ax.plot(m, y - 0.15, "s", color=ORANGE, ms=6)
    ax.text(hi + 0.4, y - 0.15, vn(m), va="center", fontsize=9.5, color=ORANGE)
ax.axvline(0, color="#444", lw=1)
ax.set_yticks(range(len(LAYERS)), [f"{n}\n({c})" for c, n in reversed(LAYERS)], fontsize=10)
ax.set_xlim(-6, 18); ax.xaxis.set_major_locator(MultipleLocator(2))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}".replace("-", "\u2212")))
ax.grid(axis="x", color="#e5e5e5"); ax.set_axisbelow(True)
ax.set_xlabel("Thay đổi độ trễ khi thêm lớp (%)")
ax.plot([], [], "o-", color=BLUE, label="Benchmark gốc (E1): độ trễ trung bình, trung vị qua 16 tổ hợp; CI95 bootstrap qua 16 tổ hợp")
ax.plot([], [], "s-", color=ORANGE, label="RCBD (E2): p50, trung vị qua 8 workload; CI95 bootstrap theo khối (E18)")
ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), fontsize=8.8, ncol=1, handlelength=2.2)
fig.tight_layout()
fig.savefig(OUT / "hinh_5_2_chi_phi_theo_lop.png", dpi=300)
print("ghi hinh_5_2_chi_phi_theo_lop.png")
