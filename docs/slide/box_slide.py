# Biểu đồ hộp vòng xác nhận 50 seed, bản cho slide (chữ to, khung rộng).
# Dùng: python box_slide.py <thư mục results/confirm50> <ảnh ra>
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R, OUT = sys.argv[1], sys.argv[2]
METHODS = ["Proposed", "Uniform-v3", "Abl-noDiff", "Uniform", "CRT-RandKnob", "CRT"]
LAB = {"Proposed": "Đề xuất", "Uniform-v3": "Uniform v3", "Abl-noDiff": "Bỏ độ khó", "Uniform": "Uniform v2",
       "CRT-RandKnob": "CRT knob ng.n.", "CRT": "CRT"}
COL = {"Proposed": "#257de0", "Uniform-v3": "#f47230", "Abl-noDiff": "#00b894", "Uniform": "#c9a227", "CRT-RandKnob": "#7a5af8", "CRT": "#9aa0a6"}
IPS = ["fifo", "cache", "uart", "uart_oss", "fifo_oss", "cache_oss"]
plt.rcParams.update({"font.size": 13})
fig, axs = plt.subplots(2, 3, figsize=(12, 5.2), squeeze=False)
for k, (ax, ip) in enumerate(zip(axs.flat, IPS)):
    d = json.load(open(os.path.join(R, f"{ip}.json"))); B = d["budget"]
    ms = [m for m in METHODS if any(r["method"] == m for r in d["runs"])]
    data = [[(r["t100"][0] if r["t100"][0] is not None else B * 1.05) / 1000 for r in d["runs"] if r["method"] == m] for m in ms]
    bp = ax.boxplot(data, orientation="horizontal", widths=0.65, patch_artist=True, showfliers=True,
                    flierprops=dict(markersize=4), medianprops=dict(color="#15232B", lw=2))
    for patch, m in zip(bp["boxes"], ms): patch.set_facecolor(COL[m]); patch.set_alpha(0.7)
    ax.axvline(B / 1000, color="#555", lw=1, ls="--")
    ax.set_yticks(range(1, len(ms) + 1))
    ax.set_yticklabels([LAB[m] for m in ms] if k % 3 == 0 else [])
    ax.invert_yaxis()
    ax.set_title(f"{ip.upper()} (ngân sách {B//1000}k)", loc="left", fontsize=14, fontweight="bold")
    if k >= 3: ax.set_xlabel("Chu kỳ tới 100% (nghìn)")
    ax.grid(axis="x", color="#e5e5e5", lw=0.8)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(w_pad=1.2, h_pad=0.8)
fig.savefig(OUT, dpi=200)
