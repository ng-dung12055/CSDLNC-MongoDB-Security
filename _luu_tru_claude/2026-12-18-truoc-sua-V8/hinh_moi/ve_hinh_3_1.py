"""Vẽ Hình 3.1 (kiến trúc lab C0-C4). Chạy: python hinh_moi/ve_hinh_3_1.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
fig, ax = plt.subplots(figsize=(10, 5.9))
ax.set_xlim(0, 100); ax.set_ylim(0, 59); ax.axis("off")

def box(x, y, w, h, text="", fc="white", ec="black", ls="-", lw=1.1, size=11.5, va="center", weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=ec, ls=ls, lw=lw))
    if text:
        ax.text(x + w / 2, y + h / 2 if va == "center" else y + h - 1.4, text, ha="center", va=va, fontsize=size, weight=weight, linespacing=1.3)

def arrow(p, q, style="<->", ls="-"):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle=style, lw=1.2, ls=ls, shrinkA=0, shrinkB=0))

# Phía client
box(1, 1, 41, 57, "Máy host Windows (phía client)", fc="#f7f7f7", va="top", weight="bold", size=12.5)
box(4, 35.5, 35, 16, "Node.js runner\nbenchmark, kiểm thử SEC,\nma trận tấn công A1–A9\nMongoDB Driver 7.5.0")
box(4, 20, 35, 10.5, "Chỉ ở C4: mongodb-client-encryption\nmã hóa và giải mã 3 trường nhạy cảm", fc="#dfe9f5")
box(4, 4.5, 16, 10.5, "Chỉ ở C4:\nCMK cục bộ\n(tệp 96 byte)", fc="#dfe9f5", size=11)
box(23, 4.5, 16, 10.5, "Kết quả\nJSON, CSV, log", size=11)
arrow((21.5, 35.5), (21.5, 30.5))
arrow((12, 15), (12, 20), "->")
ax.plot([39, 40.6, 40.6], [38, 38, 9.7], color="black", lw=1.2); arrow((40.6, 9.7), (39, 9.7), "->")

# Phía server
box(58, 1, 41, 57, "Container MongoDB 8.0.13 (phía server)", fc="#f7f7f7", va="top", weight="bold", size=12.5)
box(61, 39, 35, 12.5, "mongod standalone\nxác thực (C1+), RBAC (C2+),\nrequireTLS (C3+)")
box(61, 20, 35, 14.5, "secure_hr_db\nemployees, departments, salaries, …\nỞ C4: 3 trường là ciphertext")
box(61, 4.5, 35, 10.5, "Chỉ ở C4: encryption.__keyVault\nDEK đã được bọc bằng CMK", fc="#dfe9f5")
arrow((78.5, 39), (78.5, 34.5))
ax.plot([96, 97.5, 97.5], [43, 43, 9.7], color="black", lw=1.2); arrow((97.5, 9.7), (96, 9.7), "->"); arrow((97.5, 43), (96, 43), "->")

# Kết nối
arrow((39, 45), (61, 45))
ax.text(50, 47.8, "cổng host\n127.0.0.1", ha="center", va="bottom", fontsize=11, linespacing=1.2)
ax.text(50, 43.6, "C0–C2: dạng rõ\nC3–C4: TLS", ha="center", va="top", fontsize=11, linespacing=1.2)

out = Path(__file__).resolve().parent
fig.savefig(out / "hinh_3_1_kien_truc_lab.png", dpi=220, bbox_inches="tight", facecolor="white")
fig.savefig(out / "hinh_3_1_kien_truc_lab.svg", bbox_inches="tight", facecolor="white")
