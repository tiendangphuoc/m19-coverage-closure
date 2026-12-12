"""Vẽ đường coverage (trung vị + khoảng tứ phân vị) và kiểm định thống kê. Dùng: python core/plots.py"""
import json, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
R = os.environ.get("M19_RESULTS") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")   # M19_RESULTS: thư mục kết quả khác (sim/Makefile dùng results/local)
MAIN = [("Proposed", "#257de0"), ("Uniform-v3", "#f47230"), ("CRT-RandKnob", "#7a5af8"), ("DirectFuzz", "#00b894"), ("CRT", "#f2a600")]
IPS = ["fifo", "cache", "uart"]


def curves(d, m, grid, reach):
    """Đường coverage (%) của phương pháp m trên lưới grid; None (kèm cảnh báo) nếu không có run nào."""
    ys = [np.interp(grid, np.array(r["curve"])[:, 0], np.array(r["curve"])[:, 1], left=0) / reach * 100
          for r in d["runs"] if r["method"] == m and r.get("curve")]
    if not ys:
        print(f"CẢNH BÁO: {d.get('_name', '?')}: không có dữ liệu đường coverage cho '{m}', bỏ qua (thiếu trong METHODS?)", file=sys.stderr)
        return None
    return np.array(ys)


def load(ip):
    d = json.load(open(os.path.join(R, f"{ip}.json"))); d["_name"] = f"{ip}.json"
    return d
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
stat_lines = ["# Kiểm định thống kê: thời gian tới 100% coverage reachable",
              "Không đạt trong ngân sách được tính là = ngân sách + 1 (xếp hạng cuối). Mann-Whitney U hai phía; A12 = P(Đề xuất nhanh hơn) (Vargha-Delaney, >0.71 là hiệu ứng lớn).\n",
              "| IP | So với | p-value | A12 |", "|---|---|---|---|"]
for ax, ip in zip(axs, IPS):
    d = load(ip); B = d["budget"]
    grid = np.linspace(0, B, 121)
    reach = d["runs"][0]["reach"]
    for m, col in MAIN:
        ys = curves(d, m, grid, reach)
        if ys is None: continue
        med = np.median(ys, 0)
        ax.fill_between(grid / 1000, np.percentile(ys, 25, 0), np.percentile(ys, 75, 0), color=col, alpha=0.15, lw=0)
        ax.plot(grid / 1000, med, color=col, lw=2, label=m)
    ax.set_title(f"{ip.upper()} ({reach} bin reachable)", loc="left", fontsize=11)
    ax.set_xlabel("Chu kỳ mô phỏng (nghìn)"); ax.grid(axis="y", color="#e5e5e5", lw=0.8)
    ax.set_ylim(60, 101); ax.set_xlim(0, B / 1000)
    def t100(m):
        return np.array([r["t100"][0] if r["t100"][0] is not None else B + 1 for r in d["runs"] if r["method"] == m])
    p = t100("Proposed")
    if not len(p):
        print(f"CẢNH BÁO: {ip}.json: không có run 'Proposed', bỏ qua kiểm định thống kê", file=sys.stderr)
    for m in [] if not len(p) else [x for x in ["CRT", "CRT-RandKnob", "Uniform", "RFUZZ", "DirectFuzz", "Var-UCB1", "Var-NearMiss", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix", "Proposed-v2", "Uniform-v3"] if any(r["method"] == x for r in d["runs"])]:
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

# Biểu đồ số seed đạt 100% của mọi phương pháp (Hình 5-2 của báo cáo)
ALL = [("CRT", "CRT"), ("CRT-RandKnob", "CRT knob ngẫu nhiên"), ("RFUZZ", "RFUZZ"), ("DirectFuzz", "DirectFuzz"), ("Uniform", "Uniform v2"), ("Uniform-v3", "Uniform v3"), ("Proposed", "Đề xuất"),
       ("Var-UCB1", "UCB1"), ("Var-NearMiss", "near-miss"),
       ("Abl-noDiff", "−độ khó"), ("Abl-noDeps", "−phụ thuộc"), ("Abl-noBandit", "−bandit"), ("Abl-noPrefix", "−tiền tố"), ("Proposed-v2", "bản v2")]
RUNS = {ip: load(ip)["runs"] for ip in IPS}
have = {r["method"] for runs in RUNS.values() for r in runs}
for m, _ in ALL:
    if m not in have: print(f"CẢNH BÁO: không có run nào của '{m}', bỏ khỏi biểu đồ số seed đạt 100%", file=sys.stderr)
ALL = [(m, lab) for m, lab in ALL if m in have]
fig, ax = plt.subplots(figsize=(12.5, 3.8))
for k, (ip, col) in enumerate(zip(IPS, ["#257de0", "#f47230", "#00b894"])):
    runs = RUNS[ip]
    n = [sum(r["t100"][0] is not None for r in runs if r["method"] == m) for m, _ in ALL]
    ax.bar(np.arange(len(ALL)) + (k - 1) * 0.27, n, 0.25, color=col, label=ip.upper())
ax.set_xticks(np.arange(len(ALL))); ax.set_xticklabels([lab for _, lab in ALL], rotation=25, ha="right")
ax.set_yticks(range(0, 21, 5)); ax.set_ylabel("Số seed đạt 100% (trên 20)"); ax.grid(axis="y", color="#e5e5e5", lw=0.8)
ax.set_axisbelow(True); ax.set_ylim(0, 23); ax.legend(frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
FIG = os.path.join(os.path.dirname(R), "docs", "report", "fig")
if os.path.isdir(FIG):
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "seeds100.png"), dpi=160)
    import shutil; shutil.copy(os.path.join(R, "coverage_curves.png"), os.path.join(FIG, "coverage_curves.png"))

# IP mã nguồn mở (seed đánh giá 3000-3019): đường coverage + kiểm định, ghi thêm vào STATS.md
OSS = [ip for ip in ["uart_oss", "fifo_oss", "cache_oss"] if os.path.exists(os.path.join(R, f"{ip}.json"))]
if OSS:
    NAME_OSS = {"uart_oss": "UART mở (alexforencich)", "fifo_oss": "FIFO mở (axis_fifo)", "cache_oss": "Cache mở (Ibex icache)"}
    fig, axs = plt.subplots(1, len(OSS), figsize=(13, 3.8), squeeze=False); axs = axs[0]
    lines = ["\n## IP mã nguồn mở (seed 3000-3019)\n", "| IP | So với | p-value | A12 |", "|---|---|---|---|"]
    for ax, ip in zip(axs, OSS):
        d = load(ip); B = d["budget"]
        reach = d["runs"][0]["reach"]
        # trục x: tới lúc mọi phương pháp chính đã đóng hoặc hết ngân sách (để thấy rõ đoạn đầu)
        xmax = B
        grid = np.linspace(0, xmax, 241)
        for m, col in MAIN:
            ys = curves(d, m, grid, reach)
            if ys is None: continue
            med = np.median(ys, 0)
            ax.fill_between(grid / 1000, np.percentile(ys, 25, 0), np.percentile(ys, 75, 0), color=col, alpha=0.15, lw=0)
            ax.plot(grid / 1000, med, color=col, lw=2, label=m)
        ax.set_title(f"{NAME_OSS[ip]} ({reach} bin)", loc="left", fontsize=11)
        ax.set_xlabel("Chu kỳ mô phỏng (nghìn)"); ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        ax.set_ylim(40, 101); ax.set_xlim(0, xmax / 1000)
        if ip == "fifo_oss": ax.set_xscale("symlog", linthresh=10); ax.set_xlim(0, xmax / 1000)
        def t100(m):
            return np.array([r["t100"][0] if r["t100"][0] is not None else B + 1 for r in d["runs"] if r["method"] == m])
        p = t100("Proposed")
        if not len(p):
            print(f"CẢNH BÁO: {ip}.json: không có run 'Proposed', bỏ qua kiểm định thống kê", file=sys.stderr)
        for m in [] if not len(p) else dict.fromkeys(r["method"] for r in d["runs"]):
            if m == "Proposed": continue
            q = t100(m)
            pv = 1.0 if np.array_equal(np.unique(np.r_[p, q]), [B + 1]) else mannwhitneyu(p, q, alternative="two-sided").pvalue
            a12 = (np.sum(p[:, None] < q[None, :]) + 0.5 * np.sum(p[:, None] == q[None, :])) / (len(p) * len(q))
            lines.append(f"| {ip.upper()} | {m} | {pv:.3g} | {a12:.2f} |")
    axs[0].set_ylabel("Functional coverage (%)"); axs[0].legend(frameon=False, loc="lower right", fontsize=8)
    fig.suptitle("IP mã nguồn mở: đường đóng coverage, trung vị và khoảng tứ phân vị trên 20 seed (3000-3019)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(R, "coverage_curves_oss.png"), dpi=160)
    if os.path.isdir(FIG): fig.savefig(os.path.join(FIG, "coverage_oss.png"), dpi=160)
    open(os.path.join(R, "STATS.md"), "a").write("\n".join(lines) + "\n")
    print("\n".join(lines))
