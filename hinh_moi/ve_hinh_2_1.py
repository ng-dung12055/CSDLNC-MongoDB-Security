"""Vẽ Hình 2.1 (phân loại khái quát các mô hình NoSQL). Chạy: python hinh_moi/ve_hinh_2_1.py

Bản v4 (P1.5): vẽ lại hình cũ (ảnh nhúng sẵn trong docx, không có mã nguồn) bằng Times New Roman,
nhãn tiếng Việt kèm thuật ngữ gốc, bỏ khoảng trắng thừa, ghi tên sản phẩm DynamoDB thay cho Dynamo
(Dynamo là hệ thống nội bộ trong bài báo [2]; DynamoDB là dịch vụ của AWS).
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Times New Roman"
fig, ax = plt.subplots(figsize=(8.6, 3.5))
ax.set_xlim(0, 100); ax.set_ylim(-0.5, 40); ax.axis("off")


def box(cx, cy, w, h, text, fc="white", lw=1.1, size=13, weight="normal"):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.9",
                                fc=fc, ec="black", lw=lw))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=size, weight=weight, linespacing=1.25)


def line(x0, y0, x1, y1, arrow=False):
    if arrow:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=1.1, shrinkA=0, shrinkB=0))
    else:
        ax.plot([x0, x1], [y0, y1], color="black", lw=1.1)


xs = [12.5, 37.5, 62.5, 87.5]
models = ["Khóa–giá trị\n(key–value)", "Tài liệu\n(document)", "Cột rộng\n(wide-column)", "Đồ thị\n(graph)"]
examples = ["Redis,\nAmazon DynamoDB", "MongoDB", "Apache Cassandra,\nGoogle Bigtable", "Neo4j"]

box(50, 35.5, 30, 6, "Cơ sở dữ liệu NoSQL", fc="#f2f2f2", lw=1.4, size=14, weight="bold")
line(50, 32.5, 50, 28.8)
line(xs[0], 28.8, xs[-1], 28.8)
for x, m, e in zip(xs, models, examples):
    line(x, 28.8, x, 25.6, arrow=True)
    box(x, 21.6, 23.4, 8, m, fc="#dfe9f5" if "document" in m else "white", lw=1.4 if "document" in m else 1.1)
    line(x, 17.6, x, 13.4, arrow=True)
    box(x, 9.0, 23.4, 8.8, e, size=12)
ax.text(0.5, 1.6, "Hàng trên: mô hình dữ liệu; hàng dưới: ví dụ hệ quản trị. MongoDB thuộc mô hình tài liệu (tô màu).",
        ha="left", va="center", fontsize=11.5, style="italic")

out = Path(__file__).resolve().parent
fig.savefig(out / "hinh_2_1_phan_loai_nosql.png", dpi=300, bbox_inches="tight", pad_inches=0.04, facecolor="white")
fig.savefig(out / "hinh_2_1_phan_loai_nosql.svg", bbox_inches="tight", pad_inches=0.04, facecolor="white")
