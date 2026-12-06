"""Vẽ đường coverage (trung vị + khoảng tứ phân vị) và kiểm định thống kê. Dùng: python core/plots.py"""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
MAIN = [("Proposed", "#257de0"), ("Uniform", "#f47230"), ("DirectFuzz", "#00b894"), ("CRT", "#f2a600"), ("RFUZZ", "#ee7fac")]
IPS = ["fifo", "cache", "uart"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
stat_lines = ["# Kiểm định thống kê: thời gian tới 100% coverage reachable",
              "Không đạt trong ngân sách được tính là = ngân sách + 1 (xếp hạng cuối). Mann-Whitney U hai phía; A12 = P(Đề xuất nhanh hơn) (Vargha-Delaney, >0.71 là hiệu ứng lớn).\n",
              "| IP | So với | p-value | A12 |", "|---|---|---|---|"]
for ax, ip in zip(axs, IPS):
    d = json.load(open(os.path.join(R, f"{ip}.json"))); B = d["budget"]
    grid = np.linspace(0, B, 121)
    reach = d["runs"][0]["reach"]
    for m, col in MAIN:
        ys = []
        for r in d["runs"]:
            if r["method"] != m: continue
            c = np.array(r["curve"]); y = np.interp(grid, c[:, 0], c[:, 1], left=0); ys.append(y / reach * 100)
        ys = np.array(ys); med = np.median(ys, 0)
        ax.fill_between(grid / 1000, np.percentile(ys, 25, 0), np.percentile(ys, 75, 0), color=col, alpha=0.15, lw=0)
        ax.plot(grid / 1000, med, color=col, lw=2, label=m)
    ax.set_title(f"{ip.upper()} ({reach} bin reachable)", loc="left", fontsize=11)
    ax.set_xlabel("Chu kỳ mô phỏng (nghìn)"); ax.grid(axis="y", color="#e5e5e5", lw=0.8)
    ax.set_ylim(60, 101); ax.set_xlim(0, B / 1000)
    def t100(m):
        return np.array([r["t100"][0] if r["t100"][0] is not None else B + 1 for r in d["runs"] if r["method"] == m])
    p = t100("Proposed")
    for m in ["CRT", "Uniform", "RFUZZ", "DirectFuzz", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix"]:
        q = t100(m)
        if np.array_equal(np.unique(np.r_[p, q]), [B + 1]): pv = 1.0
        else: pv = mannwhitneyu(p, q, alternative="two-sided").pvalue
        a12 = (np.sum(p[:, None] < q[None, :]) + 0.5 * np.sum(p[:, None] == q[None, :])) / (len(p) * len(q))
        stat_lines.append(f"| {ip.upper()} | {m} | {pv:.3g} | {a12:.2f} |")
axs[0].set_ylabel("Functional coverage (%)")
axs[0].legend(frameon=False, loc="lower right", fontsize=8)
fig.suptitle("Đường đóng coverage: trung vị và khoảng tứ phân vị trên các seed", x=0.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(R, "coverage_curves.png"), dpi=160)
open(os.path.join(R, "STATS.md"), "w").write("\n".join(stat_lines) + "\n")
print("\n".join(stat_lines))
