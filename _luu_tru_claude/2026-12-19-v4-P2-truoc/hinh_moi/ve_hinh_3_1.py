"""Vẽ Hình 3.1 (kiến trúc lab C0-C4, các thành phần mã hóa dùng chung cho C5). Chạy: python hinh_moi/ve_hinh_3_1.py

Bản v4 (P1.5): thêm hai mạng Docker theo MongoDB/docker/c*/compose.yml
(secure-lab: bridge, internal: true; host-lab: bridge, cổng publish 127.0.0.1:27017),
thêm đường driver đọc DEK đã bọc từ encryption.__keyVault về client, "Chỉ ở C4" -> "Ở C4–C5";
xuất PNG 300 dpi.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
fig, ax = plt.subplots(figsize=(10, 6.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis("off")


def box(x, y, w, h, text="", fc="white", ec="black", ls="-", lw=1.1, size=11.5, va="center", weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=ec, ls=ls, lw=lw))
    if text:
        ax.text(x + w / 2, y + h / 2 if va == "center" else y + h - 1.3, text, ha="center", va=va,
                fontsize=size, weight=weight, linespacing=1.3)


def arrow(p, q, style="<->", ls="-", lw=1.2):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle=style, lw=lw, ls=ls, shrinkA=0, shrinkB=0))


BLUE = "#dfe9f5"
# Phía client
box(1, 1, 33, 62, "Máy host Windows\n(phía client)", fc="#f7f7f7", va="top", weight="bold", size=12.5)
box(4, 39, 28.5, 15, "Node.js runner\nbenchmark, kiểm thử SEC,\nma trận tấn công A1–A9\nMongoDB Driver 7.5.0")
box(4, 21, 28.5, 13.5, "Ở C4–C5:\nmongodb-client-encryption\nmã hóa, giải mã 3 trường;\ngiải bọc DEK bằng CMK", fc=BLUE)
box(19, 4, 13.5, 11.5, "Ở C4–C5:\nCMK cục bộ\n(tệp 96 byte)", fc=BLUE, size=11)
box(4, 4, 13.5, 11.5, "Kết quả\nJSON, CSV, log", size=11)
arrow((18.25, 39), (18.25, 34.5))
arrow((25.75, 15.5), (25.75, 21), "->")
ax.plot([4, 2.4, 2.4], [41, 41, 9.75], color="black", lw=1.2)
arrow((2.4, 9.75), (4, 9.75), "->")

# Docker Desktop và container
box(37, 1, 62, 62, "Docker Desktop (WSL2)", fc="#fcfcfc", ls="--", va="top", weight="bold", size=12.5)
box(57, 2.5, 40.5, 55, "Container MongoDB 8.0.13\n(phía server; 2 CPU, 4 GiB)", fc="#f7f7f7", va="top", weight="bold", size=12)
box(59.5, 34, 36, 12, "mongod standalone\nxác thực (C1+), RBAC (C2+),\nrequireTLS (C3+)")
box(59.5, 18.5, 36, 12.5, "secure_hr_db\nemployees, departments, salaries, …\nỞ C4–C5: 3 trường là ciphertext")
box(59.5, 4, 36, 11.5, "Ở C4–C5: encryption.__keyVault\nDEK đã được bọc bằng CMK", fc=BLUE)
arrow((77.5, 34), (77.5, 31))
ax.plot([95.5, 97, 97], [40, 40, 9.75], color="black", lw=1.2)
arrow((97, 9.75), (95.5, 9.75), "->"); arrow((97, 40), (95.5, 40), "->")

# Hai mạng Docker
box(38.3, 37, 17.2, 14, "host-lab (bridge)\ncổng 127.0.0.1:27017\nC0–C2: dạng rõ\nC3–C5: TLS", size=10)
box(38.3, 19.5, 17.2, 11, "secure-lab\n(bridge, internal:\nkhông ra ngoài)", size=10, ls="--")
arrow((32.5, 46.5), (38.3, 46.5))
arrow((55.5, 43.5), (59.5, 43.5))
ax.plot([55.5, 57.0], [25, 25], color="black", lw=1.0, ls="--")

# Đường lấy DEK: driver đọc DEK đã bọc từ key vault qua cùng kết nối, client giải bọc bằng CMK
ax.plot([59.5, 35.5, 35.5], [7.0, 7.0, 27.5], color="#1f4e79", lw=1.3, ls=(0, (4, 2)))
arrow((35.5, 27.5), (32.5, 27.5), "->", ls=(0, (4, 2)))
ax.text(47, 8.2, "driver đọc DEK đã bọc\n(find trên key vault,\nqua kết nối host-lab)", ha="center", va="bottom",
        fontsize=10.5, color="#1f4e79", linespacing=1.2)

out = Path(__file__).resolve().parent
fig.savefig(out / "hinh_3_1_kien_truc_lab.png", dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white")
fig.savefig(out / "hinh_3_1_kien_truc_lab.svg", bbox_inches="tight", pad_inches=0.04, facecolor="white")
