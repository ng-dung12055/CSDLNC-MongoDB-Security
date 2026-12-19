"""Vẽ Hình 2.2 (mô hình phòng vệ nhiều lớp). Chạy: python hinh_moi/ve_hinh_2_2.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
rows = [
    ("Kiểm đầu vào ở ứng dụng", "kiểm kiểu, từ chối toán tử", "T7", "C5", "#eeeeee"),
    ("Mạng và TLS", "giới hạn cổng (C0), TLS (C3)", "T3, T4", "C0, C3", "white"),
    ("Xác thực", "ai đang kết nối", "T1", "C1", "white"),
    ("Phân quyền (RBAC, view)", "được làm gì, trên dữ liệu nào", "T2, T5", "C2, C5", "white"),
    ("Kiểm soát tại server", "$jsonSchema, tắt JavaScript", "T7, T8", "C5", "#eeeeee"),
    ("Mã hóa cấp trường (CSFLE)", "server chỉ giữ ciphertext", "T5", "C4", "#dfe9f5"),
]
fig, ax = plt.subplots(figsize=(10, 6.1))
ax.set_xlim(0, 100); ax.set_ylim(0, 61); ax.axis("off")
def box(x, y, w, h, fc="white", lw=1.1, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec="black", lw=lw, ls=ls))

ax.text(35, 59, "Yêu cầu từ ứng dụng và người dùng", ha="center", va="center", fontsize=13)
ax.text(70.5, 59, "Mối đe dọa", ha="center", va="center", fontsize=13, weight="bold")
ax.text(81.5, 59, "Thêm ở", ha="center", va="center", fontsize=13, weight="bold")
h, gap, top = 6.0, 1.7, 54.5
for i, (name, desc, t, c, fc) in enumerate(rows):
    y = top - (i + 1) * h - i * gap
    box(5, y, 60, h, fc)
    ax.text(7, y + h / 2, name, ha="left", va="center", fontsize=13, weight="bold")
    ax.text(63.5, y + h / 2, desc, ha="right", va="center", fontsize=11.5)
    ax.text(70.5, y + h / 2, t, ha="center", va="center", fontsize=13)
    ax.text(81.5, y + h / 2, c, ha="center", va="center", fontsize=13)
    ytop = 57.3 if i == 0 else y + h + gap
    ax.annotate("", xy=(35, y + h), xytext=(35, ytop), arrowprops=dict(arrowstyle="->", lw=1.2, shrinkA=0, shrinkB=0))
ylast = top - 6 * h - 5 * gap
box(5, ylast - gap - 7, 60, 7, "#f7f7f7", lw=1.8)
ax.text(35, ylast - gap - 3.5, "Dữ liệu nhạy cảm: citizenId, salary, bankAccount", ha="center", va="center", fontsize=13, weight="bold")
ax.annotate("", xy=(35, ylast - gap), xytext=(35, ylast), arrowprops=dict(arrowstyle="->", lw=1.2, shrinkA=0, shrinkB=0))
yb = ylast - gap - 7
for x, s in ((88, "Ghi log (T6)"), (94, "Quản lý khóa (T9)")):
    box(x, yb, 4.6, 54.5 - yb, "white", ls="--")
    ax.text(x + 2.3, (yb + 54.5) / 2, s, rotation=90, ha="center", va="center", fontsize=13, weight="bold")
out = Path(__file__).resolve().parent
fig.savefig(out / "hinh_2_2_phong_ve_nhieu_lop.png", dpi=220, bbox_inches="tight", facecolor="white")
fig.savefig(out / "hinh_2_2_phong_ve_nhieu_lop.svg", bbox_inches="tight", facecolor="white")
