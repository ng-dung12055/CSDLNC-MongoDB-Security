"""Vẽ Hình 2.2 (mô hình phòng vệ nhiều lớp). Chạy: python hinh_moi/ve_hinh_2_2.py

Bản v4 (P1.5): đặt CSFLE ở phía client, trước TLS (driver mã hóa trước khi gửi);
bỏ "giới hạn cổng (C0)" và chú thích rằng ràng buộc cổng loopback có ở mọi cấu hình C0–C5;
chia ba vùng phía client / đường truyền / phía server; xuất PNG 300 dpi.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
# (tên lớp, mô tả, mối đe dọa, thêm ở cấu hình, màu nền, vùng)
rows = [
    ("Kiểm đầu vào ở ứng dụng", "kiểm kiểu, từ chối toán tử", "T7", "C5", "#eeeeee", "client"),
    ("Mã hóa cấp trường (CSFLE)", "driver mã hóa trước khi gửi", "T5", "C4", "#dfe9f5", "client"),
    ("Mạng và TLS", "TLS; cổng chỉ mở trên 127.0.0.1*", "T3, T4", "C3", "white", "net"),
    ("Xác thực", "ai đang kết nối", "T1", "C1", "white", "server"),
    ("Phân quyền (RBAC, view)", "được làm gì, trên dữ liệu nào", "T2, T5", "C2, C5", "white", "server"),
    ("Kiểm soát tại server", "$jsonSchema, tắt JavaScript", "T7, T8", "C5", "#eeeeee", "server"),
]
fig, ax = plt.subplots(figsize=(10, 6.6))
ax.set_xlim(0, 100); ax.set_ylim(-4, 62); ax.axis("off")


def box(x, y, w, h, fc="white", lw=1.1, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec="black", lw=lw, ls=ls))


X0, W = 9, 57
CX = X0 + W / 2
ax.text(CX, 59, "Yêu cầu từ ứng dụng và người dùng", ha="center", va="center", fontsize=13)
ax.text(72, 59, "Mối đe dọa", ha="center", va="center", fontsize=13, weight="bold")
ax.text(83, 59, "Thêm ở", ha="center", va="center", fontsize=13, weight="bold")
h, gap, top = 6.0, 1.7, 54.5
ys = {}
for i, (name, desc, t, c, fc, zone) in enumerate(rows):
    y = top - (i + 1) * h - i * gap
    ys.setdefault(zone, []).append(y)
    box(X0, y, W, h, fc)
    ax.text(X0 + 2, y + h / 2, name, ha="left", va="center", fontsize=13, weight="bold")
    ax.text(X0 + W - 1.5, y + h / 2, desc, ha="right", va="center", fontsize=11.5)
    ax.text(72, y + h / 2, t, ha="center", va="center", fontsize=13)
    ax.text(83, y + h / 2, c, ha="center", va="center", fontsize=13)
    ytop = 57.3 if i == 0 else y + h + gap
    ax.annotate("", xy=(CX, y + h), xytext=(CX, ytop), arrowprops=dict(arrowstyle="->", lw=1.2, shrinkA=0, shrinkB=0))
ylast = top - len(rows) * h - (len(rows) - 1) * gap
yd = ylast - gap - 7
box(X0, yd, W, 7, "#f7f7f7", lw=1.8)
ax.text(CX, yd + 3.5, "Dữ liệu nhạy cảm: citizenId, salary, bankAccount", ha="center", va="center", fontsize=13, weight="bold")
ax.annotate("", xy=(CX, ylast - gap), xytext=(CX, ylast), arrowprops=dict(arrowstyle="->", lw=1.2, shrinkA=0, shrinkB=0))
ys["server"].append(yd)

# Ngoặc vùng bên trái
labels = {"client": "Phía client", "net": "Mạng", "server": "Phía server"}
for zone, yy in ys.items():
    y_lo = min(yy)
    y_hi = max(yy) + (h if zone != "server" or max(yy) != yd else 7)
    if zone == "server":
        y_hi = max(y for y in yy if y != yd) + h
        y_lo = yd
    ax.plot([6.6, 5.6, 5.6, 6.6], [y_hi, y_hi, y_lo, y_lo], color="black", lw=1.1)
    ax.text(3.4, (y_lo + y_hi) / 2, labels[zone], rotation=90, ha="center", va="center", fontsize=12, weight="bold")

# Hai lớp xuyên suốt
yb = yd
for x, s in ((89, "Ghi log (T6)"), (95, "Quản lý khóa (T9)")):
    box(x, yb, 4.6, top - yb, "white", ls="--")
    ax.text(x + 2.3, (yb + top) / 2, s, rotation=90, ha="center", va="center", fontsize=13, weight="bold")

ax.text(X0, -1.8, "* Cổng MongoDB chỉ được publish trên 127.0.0.1 ở mọi cấu hình C0–C5; lớp này chỉ thêm TLS ở C3.",
        ha="left", va="center", fontsize=11.5, style="italic")

out = Path(__file__).resolve().parent
fig.savefig(out / "hinh_2_2_phong_ve_nhieu_lop.png", dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white")
fig.savefig(out / "hinh_2_2_phong_ve_nhieu_lop.svg", bbox_inches="tight", pad_inches=0.04, facecolor="white")
