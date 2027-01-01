"""Vẽ hình cho đề cương hướng B từ results/accel. Dùng: python docs/proposal_de10/make_figs.py"""
import json, os, glob, sys
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", "results", "accel"); F = os.path.join(H, "fig")
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": .6, "axes.axisbelow": True, "savefig.dpi": 220})
INK, SEC = "#191919", "#666666"; L, O = "#eaf2fc", "#fdeee6"; J = lambda g: [json.load(open(f)) for f in sorted(glob.glob(f"{R}/{g}.json"))]
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.6), sharey=True)
for a, mode, tt in ((ax[0], "tuned", "Bộ sinh chỉnh tay (có giá trị biên)"), (ax[1], "uniform", "Bộ sinh đều (không có giá trị biên)")):
    for k, r in enumerate(J(f"rand_{mode}_*")):
        t = np.sort([v[0] for v in r["first"].values()]) / 50e6; a.step(np.r_[t, r["cycles"] / 50e6], np.r_[np.arange(1, len(t) + 1), len(t)], where="post", color="#00b894", lw=1.3, label="chỉ FPGA, ngẫu nhiên" if k == 0 else None)
    for k, r in enumerate(J(f"hyb_{mode}_steeronly_*")):
        c = np.array(r["curve"]); a.step(c[:, 0] / 50e6 + c[:, 1], c[:, 2], where="post", color="#f47230", lw=1.5, label="FPGA có lái, không bộ giải" if k == 0 else None)
    for k, r in enumerate(J(f"hyb_{mode}_full_*")):
        c = np.array(r["curve"]); a.step(c[:, 0] / 50e6 + c[:, 1], c[:, 2], where="post", color="#257de0", lw=1.8, label="FPGA và bộ giải" if k == 0 else None)
    a.axhline(429, color="#999999", lw=.9, ls="--"); a.set_xscale("log"); a.set_xlim(.05, 100); a.set_ylim(100, 440); a.set_title(tt, fontsize=11.5, color=INK, loc="left"); a.set_xlabel("giây (chu kỳ / 50 MHz + giây giải)")
ax[0].set_ylabel("số bin đã phủ (trên 429)"); ax[1].legend(frameon=False, labelcolor=INK, fontsize=10, loc="upper left", bbox_to_anchor=(0, .96)); fig.tight_layout(); fig.savefig(f"{F}/curve.png"); plt.close(fig)
def box(a, x, y, w, h, t, fc=L, ec="#257de0", fs=10.3): a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=1.2)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=INK)
def arr(a, p, q, t=None, tp=None): 
    a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.2, shrinkA=0, shrinkB=0))
    if t: a.text(*tp, t, fontsize=9.5, color=SEC, ha="center", va="center", backgroundcolor="white")
def canvas(w, h, W=100): f, a = plt.subplots(figsize=(w, h)); a.set_xlim(0, W); a.set_ylim(0, W * h / w); a.axis("off"); f.subplots_adjust(0, 0, 1, 1); return f, a
f, a = canvas(8.2, 4.1); OR = "#f47230"
for x, w, t in ((1, 47, "FPGA trên DE10-Standard"), (52, 47, "Máy tính")): a.add_patch(FancyBboxPatch((x, 1), w, 48, boxstyle="round,pad=0,rounding_size=1.5", fc="#f8f8f8", ec="#999999", lw=1, ls="--")); a.text(x + w / 2, 46, t, ha="center", va="center", fontsize=11, color=INK, weight="bold")
box(a, 4, 32, 41, 10, "1. Chạy ngẫu nhiên ở tốc độ của mạch thật,\nghi (số phiên, chu kỳ) cho mỗi bin mới"); box(a, 4, 17.5, 41, 10, "2. Sinh test lái về các lệnh của bin còn thiếu,\nghi điểm gần trúng đầu tiên"); box(a, 4, 3, 41, 10, "5. Phát đoạn tìm được từ RAM, xác nhận bin,\nrồi chạy ngẫu nhiên tiếp từ đó", O, OR)
box(a, 55, 32, 41, 10, "Chọn bin còn thiếu,\nnạp bảng trọng số lệnh", O, OR); box(a, 55, 17.5, 41, 10, "3. Tái tạo phiên từ số phiên, lấy trạng thái,\ntìm chu kỳ nào cấp dữ liệu cho lệnh cuối", O, OR); box(a, 55, 3, 41, 10, "4. Bộ giải SAT: giữ nguyên phần điều khiển,\nchỉ tìm giá trị dữ liệu", O, OR)
arr(a, (45, 37), (55, 37)); arr(a, (55, 33.5), (45, 26)); arr(a, (45, 22.5), (55, 22.5)); arr(a, (75.5, 17.5), (75.5, 13)); arr(a, (55, 8), (45, 8)); f.savefig(f"{F}/loop.png"); plt.close(f)
T = [("Khảo sát hệ thống, chốt phép so sánh", 1, 3, 0), ("Chạy board, đo Fmax và tốc độ thật", 1, 4, 0), ("So kết quả từng lệnh với mô hình tham chiếu, bắt lỗi", 3, 7, 0), ("Tự rút điểm gần trúng từ coverage plan", 5, 10, 0), ("IP thứ hai: AXI DMA trên FPGA", 7, 11, 0),
     ("Chia chặng cho chuỗi sự kiện dài", 9, 13, 0), ("Bộ giải trên ARM, nhiều lõi song song", 11, 14, 1), ("Đánh giá xác nhận trên seed mới", 13, 16, 0), ("Viết luận văn, bản thảo bài báo, bảo vệ", 14, 20, 0)]
f, a = plt.subplots(figsize=(8.2, 3.7))
for i, (t, s, e, o) in enumerate(T): a.barh(-i, e - s + 1, left=s - 1, height=.55, color="#b6d5f8" if o else "#257de0"); a.text(-.3, -i, t, ha="right", va="center", fontsize=10.5, color=INK)
for x, t in ((4, "M1"), (7, "M2"), (11, "M3"), (16, "M4"), (20, "M5")): a.axvline(x, color="#999999", lw=.9, ls="--"); a.text(x, .85, t, ha="center", fontsize=10, color=INK, backgroundcolor="white")
a.set_yticks([]); a.set_xlim(0, 20.3); a.set_ylim(-len(T) + .4, 1.3); a.set_xticks(range(0, 21, 2)); a.set_xlabel("tuần (nhạt: phần mở rộng, có thể bỏ)"); a.grid(axis="y", visible=False); a.spines["left"].set_visible(False); f.tight_layout(); f.savefig(f"{F}/gantt.png")
