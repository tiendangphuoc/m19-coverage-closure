"""Kiểm định xác nhận 50 seed (5000-5049) theo docs/KIEM_DINH_XAC_NHAN.md (chốt trước khi chạy).
Đọc results/confirm50/<ip>.json, ghi results/confirm50/STATS.md, results/confirm50/stats.json và hình hộp.
Dùng: python core/stats_confirm.py"""
import json, os
import numpy as np
from scipy.stats import mannwhitneyu
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results", "confirm50")
IPS = ["fifo", "cache", "uart", "uart_oss", "fifo_oss", "cache_oss"]
METHODS = ["Proposed", "Uniform-v3", "Abl-noDiff", "Uniform", "CRT-RandKnob", "CRT"]
FAMILIES = {"primary": ["Uniform-v3"], "noDiff": ["Abl-noDiff"], "crt": ["CRT-RandKnob", "CRT"], "uniform_v2": ["Uniform"]}
# Bổ sung SAU khi chấm thử (không thuộc thiết kế chốt trước): so trực tiếp hai cấu hình chỉ khác nhau ở bandit toán tử.
# Abl-noDiff = chọn mục tiêu đều + bandit toán tử; Uniform-v3 = chọn mục tiêu đều + chọn toán tử đều (cùng bộ máy v3).
POSTHOC = {"bandit_posthoc": ("Abl-noDiff", "Uniform-v3")}


def holm(ps):
    """Holm-Bonferroni: trả về p hiệu chỉnh theo đúng thứ tự đầu vào."""
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k])); adj[k] = run
    return adj


def a12(x, y):
    return float((np.sum(x[:, None] < y[None, :]) + 0.5 * np.sum(x[:, None] == y[None, :])) / (len(x) * len(y)))


out = {"ips": {}, "tests": []}
for ip in IPS:
    p = os.path.join(R, f"{ip}.json")
    if not os.path.exists(p): continue
    d = json.load(open(p)); B = d["budget"]; runs = d["runs"]
    deep = [k for k, v in d["bug_class"].items() if "sâu" in v]
    def t(m): return np.array([r["t100"][0] if r["t100"][0] is not None else B + 1 for r in runs if r["method"] == m])
    rows = {}
    for m in METHODS:
        rs = [r for r in runs if r["method"] == m]
        if not rs: continue
        tm = t(m); med = np.median(tm)
        rows[m] = dict(n=len(rs), n100=int(sum(r["t100"][0] is not None for r in rs)),
                       t100=("–" if med > B else f"{med/1000:.0f}k"),
                       miss=round(float(np.mean([r["reach"] - r["final"] for r in rs])), 2),
                       bugs=round(float(np.mean([sum(v is not None for v in r["bugs"].values()) for r in rs])), 2),
                       deep=round(float(np.mean([sum(r["bugs"][k] is not None for k in deep) for r in rs])), 2))
    out["ips"][ip] = dict(budget=B, reach=runs[0]["reach"], rows=rows, seeds=[min(r["seed"] for r in runs), max(r["seed"] for r in runs)])
    x = t("Proposed")
    for fam, ms in FAMILIES.items():
        for m in ms:
            y = t(m)
            if not len(y): continue
            pv = 1.0 if np.array_equal(np.unique(np.r_[x, y]), [B + 1]) else float(mannwhitneyu(x, y, alternative="two-sided").pvalue)
            out["tests"].append(dict(family=fam, ip=ip, vs=m, p=pv, a12=a12(x, y)))
    for fam, (ma, mb) in POSTHOC.items():
        xa, y = t(ma), t(mb)
        pv = 1.0 if np.array_equal(np.unique(np.r_[xa, y]), [B + 1]) else float(mannwhitneyu(xa, y, alternative="two-sided").pvalue)
        out["tests"].append(dict(family=fam, ip=ip, a=ma, vs=mb, p=pv, a12=a12(xa, y)))
for fam in list(FAMILIES) + list(POSTHOC):
    ts = [s for s in out["tests"] if s["family"] == fam]
    if ts:
        for s, q in zip(ts, holm(np.array([s["p"] for s in ts]))): s["p_holm"] = float(q)
json.dump(out, open(os.path.join(R, "stats.json"), "w"), ensure_ascii=False, indent=1)

L = ["# Kiểm định xác nhận 50 seed (5000–5049)", "",
     "Thiết kế chốt trước trong docs/KIEM_DINH_XAC_NHAN.md. Thời gian tới 100% bin reachable; không đạt = ngân sách + 1.",
     "Mann–Whitney U hai phía; A12 = P(Đề xuất nhanh hơn); p_Holm hiệu chỉnh trong từng họ so sánh.", ""]
for ip, v in out["ips"].items():
    L += [f"## {ip.upper()} (ngân sách {v['budget']:,}, {v['reach']} bin reachable)", "",
          "| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |", "|---|---|---|---|---|---|"]
    for m, r in v["rows"].items():
        L.append(f"| {m} | {r['n100']}/{r['n']} | {r['t100']} | {r['miss']} | {r['bugs']} | {r['deep']} |")
    L.append("")
L += ["## Kiểm định", "", "| Họ | IP | Đề xuất so với | p | p_Holm | A12 |", "|---|---|---|---|---|---|"]
for s in out["tests"]:
    if "a" in s: continue
    L.append(f"| {s['family']} | {s['ip'].upper()} | {s['vs']} | {s['p']:.3g} | {s['p_holm']:.3g} | {s['a12']:.2f} |")
L += ["", "## Bổ sung sau khi chấm thử (không chốt trước): Bỏ độ khó so với Uniform v3 (chỉ khác bandit toán tử)", "",
      "A12 = P(Bỏ độ khó nhanh hơn); Holm trên 6 IP.", "",
      "| IP | p | p_Holm | A12 |", "|---|---|---|---|"]
for s in out["tests"]:
    if "a" in s: L.append(f"| {s['ip'].upper()} | {s['p']:.3g} | {s['p_holm']:.3g} | {s['a12']:.2f} |")
open(os.path.join(R, "STATS.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))

# Hình hộp: thời gian tới 100% (chuẩn hóa theo ngân sách) của từng phương pháp, 50 seed
LAB = {"Proposed": "Đề xuất", "Uniform-v3": "Uniform v3", "Abl-noDiff": "Bỏ độ khó", "Uniform": "Uniform v2",
       "CRT-RandKnob": "CRT knob ngẫu nhiên", "CRT": "CRT"}
COL = {"Proposed": "#257de0", "Uniform-v3": "#f47230", "Abl-noDiff": "#00b894", "Uniform": "#c9a227", "CRT-RandKnob": "#7a5af8", "CRT": "#9aa0a6"}
ips = list(out["ips"]); fig, axs = plt.subplots(2, 3, figsize=(13, 6.6), squeeze=False)
plt.rcParams.update({"font.size": 9})
for ax, ip in zip(axs.flat, ips):
    d = json.load(open(os.path.join(R, f"{ip}.json"))); B = d["budget"]
    ms = [m for m in METHODS if any(r["method"] == m for r in d["runs"])]
    data = [[(r["t100"][0] if r["t100"][0] is not None else B * 1.05) / 1000 for r in d["runs"] if r["method"] == m] for m in ms]
    bp = ax.boxplot(data, orientation="horizontal", widths=0.6, patch_artist=True, showfliers=True, flierprops=dict(markersize=3))
    for patch, m in zip(bp["boxes"], ms): patch.set_facecolor(COL[m]); patch.set_alpha(0.55)
    ax.axvline(B / 1000, color="#555", lw=0.8, ls="--")
    ax.set_yticks(range(1, len(ms) + 1)); ax.set_yticklabels([LAB[m] for m in ms]); ax.invert_yaxis()
    ax.set_title(f"{ip.upper()} (ngân sách {B//1000}k)", loc="left", fontsize=10)
    ax.set_xlabel("Chu kỳ tới 100% (nghìn)")
    ax.grid(axis="x", color="#e5e5e5", lw=0.8)
fig.text(0.01, 0.005, "Vạch đứt: ngân sách chu kỳ. Điểm nằm bên phải vạch đứt: lần chạy không đạt 100% trong ngân sách.", fontsize=9)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(R, "confirm50_box.png"), dpi=160)
FIG = os.path.join(ROOT, "docs", "report", "fig")
if os.path.isdir(FIG): fig.savefig(os.path.join(FIG, "confirm50_box.png"), dpi=160)
