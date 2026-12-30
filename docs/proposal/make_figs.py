"""Vẽ hình cho đề cương Luận văn từ results/hybrid/*.json. Dùng: python docs/proposal/make_figs.py"""
import json, os
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", "results", "hybrid"); F = os.path.join(H, "fig")
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": .6, "axes.axisbelow": True, "savefig.dpi": 220})
INK, SEC = "#191919", "#666666"; COL = {"HyCov": "#257de0", "Proposed": "#f47230", "CRT-RandKnob": "#00b894"}
NAME = {"HyCov": "HyCov (luận văn)", "Proposed": "Đề xuất của Đồ án 2", "CRT-RandKnob": "CRT knob ngẫu nhiên"}
IPS = ["fifo", "cache", "uart", "uart_oss", "axi_cdma"]; LAB = {"fifo": "FIFO", "cache": "CACHE", "uart": "UART", "uart_oss": "UART_OSS", "axi_cdma": "AXI_CDMA"}
D = {ip: json.load(open(f"{R}/{ip}.json")) for ip in IPS}
def v(ip, m, k): return [r.get(k, 0) for r in sorted(D[ip]["runs"], key=lambda r: r["seed"]) if r["method"] == m]
# Hình 1: tỉ lệ seed đã đóng coverage theo chu kỳ
fig, ax = plt.subplots(2, 3, figsize=(8.2, 5)); ax = ax.ravel()
for a, ip in zip(ax, IPS):
    B = D[ip]["budget"]
    for m in COL:
        t = np.sort([x for x in v(ip, m, "t100") if x]); n = len(v(ip, m, "t100"))
        a.step(np.r_[0, t, B] / 1e3, np.r_[0, np.arange(1, len(t) + 1), len(t)] / n * 100, where="post", color=COL[m], lw=2, label=NAME[m])
    a.set_title(LAB[ip], fontsize=11.5, color=INK, loc="left"); a.set_ylim(0, 103); a.set_xlim(0, B / 1e3); a.set_xlabel("nghìn chu kỳ mô phỏng"); a.set_yticks([0, 50, 100])
    if ip in ("fifo", "uart_oss"): a.set_ylabel("% seed đạt 100% bin")
ax[5].axis("off"); h, l = ax[0].get_legend_handles_labels(); ax[5].legend(h, l, loc="center", frameon=False, labelcolor=INK, fontsize=11.5)
fig.tight_layout(); fig.savefig(f"{F}/closure.png"); plt.close(fig)
# Hình 2: trung vị thời gian thật theo tốc độ simulator (tính từ số đo: chu kỳ / S + thời gian giải)
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.1), sharey=True); S = np.logspace(3, 6.5, 80)
for a, ip in zip(ax, ["uart_oss", "axi_cdma"]):
    B = D[ip]["budget"]; ends = {}
    for m in ("CRT-RandKnob", "HyCov"):
        c = np.array([x or B for x in v(ip, m, "t100")], float); f = np.array(v(ip, m, "t_formal"), float)
        y = [np.median(c / s + f) for s in S]; a.loglog(S, y, color=COL[m], lw=2, label=NAME[m])
    a.set_title(LAB[ip], fontsize=11.5, color=INK, loc="left"); a.set_xlabel("tốc độ simulator (chu kỳ/giây)"); a.grid(True, which="major")
ax[0].set_ylabel("giây tới 100% (trung vị)"); ax[0].legend(frameon=False, labelcolor=INK, fontsize=10.5)
fig.tight_layout(); fig.savefig(f"{F}/breakeven.png"); plt.close(fig)
# Sơ đồ khối
def box(a, x, y, w, h, t, fc="#ffffff", ec="#257de0", fs=10.5, bold=False):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=1.2)); a.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=INK, weight="bold" if bold else None)
def arr(a, p, q, t=None, tp=None, **k):
    a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.2, shrinkA=0, shrinkB=0, **k))
    if t: a.text(*tp, t, fontsize=9.5, color=SEC, ha="center", va="center", backgroundcolor="white")
def canvas(w, h, W=100): f, a = plt.subplots(figsize=(w, h)); a.set_xlim(0, W); a.set_ylim(0, W * h / w); a.axis("off"); f.subplots_adjust(0, 0, 1, 1); return f, a
f, a = canvas(8.2, 4.5); L, O = "#eaf2fc", "#fdeee6"
box(a, 1, 40, 25, 11, "Bộ sinh ngẫu nhiên\n(CRT knob ngẫu nhiên)", L); box(a, 37, 40, 25, 11, "Mô phỏng RTL gốc\n(Verilator)", L); box(a, 73, 40, 26, 11, "Đo coverage,\nkho test đã chạy", L)
arr(a, (26, 45.5), (37, 45.5)); arr(a, (62, 45.5), (73, 45.5))
arr(a, (86, 51), (13.5, 51), "còn tăng coverage: chạy tiếp", (50, 53.7), connectionstyle="bar,fraction=0") if False else None
a.plot([80, 80, 13.5], [51, 53.2, 53.2], color="#555555", lw=1.2); arr(a, (13.5, 53.2), (13.5, 51)); a.text(47, 53.2, "bin mới còn xuất hiện: tiếp tục mô phỏng", fontsize=9.5, color=SEC, ha="center", va="center", backgroundcolor="white")
box(a, 73, 21, 26, 11, "Chọn bin còn thiếu và\ntrạng thái gieo (đồ thị\nphụ thuộc, δ, K)", O, "#f47230"); arr(a, (86, 40), (86, 32), "10.000 chu kỳ\nkhông có bin mới", (86, 36))
box(a, 37, 21, 25, 11, "Chạy lại tiền tố test,\nđọc trạng thái RTL", O, "#f47230"); arr(a, (73, 26.5), (62, 26.5))
box(a, 1, 21, 25, 11, "BMC từ trạng thái đó\n(AIG + bộ giải SAT)", O, "#f47230"); arr(a, (37, 26.5), (26, 26.5))
arr(a, (13.5, 32), (13.5, 40)) if False else None
box(a, 37, 3.5, 25, 10.5, "Test mới = tiền tố +\nchuỗi input tìm được", O, "#f47230"); a.plot([13.5, 13.5], [21, 8.75], color="#555555", lw=1.2); arr(a, (13.5, 8.75), (37, 8.75)); a.text(17.5, 14.5, "tìm thấy", fontsize=9.5, color=SEC, ha="left", va="center")
a.plot([49.5, 49.5], [14, 17.5], color="#555555", lw=1.2); a.plot([49.5, 31.5, 31.5], [17.5, 17.5, 43], color="#555555", lw=1.2); arr(a, (31.5, 43), (37, 43)); a.text(31.5, 36, "mô phỏng lại\nđể xác nhận", fontsize=9.5, color=SEC, ha="center", va="center", backgroundcolor="white")
a.plot([62, 86], [8.75, 8.75], color="none"); a.text(82, 8.75, "Không tìm thấy: đổi độ sâu K, lùi điểm gieo δ,\ntạm nghỉ bin đó rồi thử lại sau", fontsize=9.5, color=SEC, ha="center", va="center")
f.savefig(f"{F}/hycov.png"); plt.close(f)
f, a = canvas(8.2, 3.9)
a.add_patch(FancyBboxPatch((30, 2), 69, 43.5, boxstyle="round,pad=0,rounding_size=1.5", fc="#f7f7f7", ec="#999999", lw=1, ls="--")); a.text(64.5, 42.6, "FPGA (Cyclone V trên DE10)", ha="center", fontsize=10.5, color=INK, weight="bold")
box(a, 1, 26, 20, 14, "Phần mềm (ARM\ntrên board hoặc PC)\nchọn seed, knob", L); box(a, 1, 6, 20, 14, "Mô phỏng lại đúng\nseed đó, lấy trạng\nthái, chạy BMC", O, "#f47230"); arr(a, (11, 26), (11, 20), "bin thiếu", (11, 23))
box(a, 34, 26, 17, 13, "Thanh ghi\nđiều khiển", L); arr(a, (21, 35), (34, 35), "cấu hình", (25.5, 37.4)); arr(a, (34, 29.5), (21, 29.5), "bản đồ bin", (25.5, 31.7))
box(a, 34, 6, 17, 13, "Bộ nhớ test\n(phát lại chuỗi\ncủa BMC)", O, "#f47230"); arr(a, (21, 13), (34, 13), "test mới", (25.5, 15.2))
box(a, 56, 26, 16, 13, "Bộ sinh ngẫu\nnhiên LFSR", L); arr(a, (51, 32.5), (56, 32.5)); box(a, 56, 6, 16, 13, "IP cần kiểm\n(DUT)", L); arr(a, (64, 26), (64, 19)); arr(a, (51, 12.5), (56, 12.5))
box(a, 79, 6, 17, 13, "Khối đo\ncoverage", L); arr(a, (72, 12.5), (79, 12.5)); box(a, 79, 26, 17, 13, "Bit nhớ cho\ntừng bin", L); arr(a, (87.5, 19), (87.5, 26)); a.plot([87.5, 87.5, 42.5], [39, 40.8, 40.8], color="#555555", lw=1.2); arr(a, (42.5, 40.8), (42.5, 39))
f.savefig(f"{F}/fpga.png"); plt.close(f)
# Gantt 20 tuần
T = [("Khảo sát hệ thống, chốt câu hỏi và phép so sánh", 1, 3, 0), ("Hoàn thiện lõi HyCov, đưa IP qua sv2v", 2, 5, 0), ("AXI DMA: scoreboard, lỗi cấy, lỗi thật", 4, 8, 0), ("Bộ điều phối học được (bandit)", 6, 10, 0),
     ("Mục tiêu trung gian cho chuỗi dài (UART, icache)", 8, 12, 0), ("Lõi RISC-V nhỏ", 10, 14, 1), ("FPGA DE10: tổng hợp, chạy board, đo tốc độ", 9, 14, 0), ("Đánh giá xác nhận trên seed mới", 13, 16, 0), ("Viết luận văn, bản thảo bài báo, bảo vệ", 14, 20, 0)]
f, a = plt.subplots(figsize=(8.2, 3.7))
for i, (t, s, e, o) in enumerate(T): a.barh(-i, e - s + 1, left=s - 1, height=.55, color="#b6d5f8" if o else "#257de0"); a.text(-.3, -i, t, ha="right", va="center", fontsize=10.5, color=INK)
for x, t in ((5, "M1"), (10, "M2"), (14, "M3"), (16, "M4"), (20, "M5")): a.axvline(x, color="#999999", lw=.9, ls="--"); a.text(x, .85, t, ha="center", fontsize=10, color=INK, backgroundcolor="white")
a.set_yticks([]); a.set_xlim(0, 20.3); a.set_ylim(-len(T) + .4, 1.3); a.set_xticks(range(0, 21, 2)); a.set_xlabel("tuần (nhạt: phần mở rộng, có thể bỏ)"); a.grid(axis="y", visible=False); a.spines["left"].set_visible(False)
f.tight_layout(); f.savefig(f"{F}/gantt.png"); plt.close(f)
