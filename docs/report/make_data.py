"""Gom số liệu cho báo cáo từ results/*.json -> docs/report/data.json"""
import json, os, numpy as np
from scipy.stats import mannwhitneyu
R = "results"; out = {}
M = ["CRT", "CRT-RandKnob", "RFUZZ", "DirectFuzz", "Uniform", "Proposed", "Var-UCB1", "Var-NearMiss", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix", "Proposed-v2", "Uniform-v3"]
OSS = ["uart_oss", "fifo_oss", "cache_oss"]   # IP mã nguồn mở, seed đánh giá 3000-3019
for ip in ["fifo", "cache", "uart"] + OSS:
    if not os.path.exists(f"{R}/{ip}.json"): continue
    d = json.load(open(f"{R}/{ip}.json")); runs = d["runs"]; B = d["budget"]
    Mip = [m for m in M if any(r["method"] == m for r in runs)]
    deep = [k for k, v in d["bug_class"].items() if "sâu" in v]
    rows = []
    for m in Mip:
        rs = [r for r in runs if r["method"] == m]
        def med(k):
            v = [r[k][0] if r[k][0] is not None else np.inf for r in rs]; x = np.median(v)
            return "–" if not np.isfinite(x) else f"{x/1000:.0f}k"
        rows.append(dict(m=m, n100=sum(r["t100"][0] is not None for r in rs), n=len(rs), t95=med("t95"), t100=med("t100"),
                         miss=round(float(np.mean([r["reach"] - r["final"] for r in rs])), 1),
                         bugs=round(float(np.mean([sum(v is not None for v in r["bugs"].values()) for r in rs])), 1),
                         deep=round(float(np.mean([sum(r["bugs"][k] is not None for k in deep) for r in rs])), 1)))
    det = {}
    for m in ["CRT", "CRT-RandKnob", "RFUZZ", "DirectFuzz", "Uniform", "Uniform-v3", "Proposed"]:
        rs = [r for r in runs if r["method"] == m]
        det[m] = {b: sum(r["bugs"][b] is not None for r in rs) for b in d["bug_class"]}
    def t100(m): return np.array([r["t100"][0] if r["t100"][0] is not None else B + 1 for r in runs if r["method"] == m])
    p = t100("Proposed"); st = []
    for m in Mip:
        if m == "Proposed": continue
        q = t100(m)
        pv = 1.0 if np.array_equal(np.unique(np.r_[p, q]), [B + 1]) else mannwhitneyu(p, q, alternative="two-sided").pvalue
        a12 = (np.sum(p[:, None] < q[None, :]) + 0.5 * np.sum(p[:, None] == q[None, :])) / (len(p) * len(q))
        st.append(dict(m=m, p=float(pv), a12=float(a12)))
    # so sánh phụ: biến thể chọn mục tiêu đều trên cùng bộ máy v3 (Abl-noDiff) và bản v2 so với baseline Uniform
    def vs(m1, m2):
        x, y = t100(m1), t100(m2)
        return dict(p=float(mannwhitneyu(x, y, alternative="two-sided").pvalue),
                    a12=float((np.sum(x[:, None] < y[None, :]) + 0.5 * np.sum(x[:, None] == y[None, :])) / (len(x) * len(y))))
    extra = {"noDiff_vs_Uniform": vs("Abl-noDiff", "Uniform"), "noDiff_vs_Uniformv3": vs("Abl-noDiff", "Uniform-v3")}
    if "Proposed-v2" in Mip: extra["v2_vs_Uniform"] = vs("Proposed-v2", "Uniform")
    wall = {m: round(float(np.mean([r["wall"] for r in runs if r["method"] == m])), 2) for m in Mip}
    tsim = {m: round(float(np.mean([r["t_sim"] for r in runs if r["method"] == m])), 2) for m in Mip}
    # chi phí theo chu kỳ mô phỏng (µs/chu kỳ): các lần chạy dừng sớm khi đóng coverage nên không so trực tiếp wall-time
    def per_cycle(m, key):
        rs = [r for r in runs if r["method"] == m]
        return round(1e6 * sum(key(r) for r in rs) / sum(r["curve"][-1][0] for r in rs), 2)
    us_total = {m: per_cycle(m, lambda r: r["wall"]) for m in Mip}
    us_sim = {m: per_cycle(m, lambda r: r["t_sim"]) for m in Mip}
    # hiệu chỉnh Holm cho 3 so sánh chính (Đề xuất so với Uniform trên 3 IP) được tính ở cuối
    out[ip] = dict(extra=extra, us_total=us_total, us_sim=us_sim, bins=d["bins"], unreach=d["unreachable"], reach=runs[0]["reach"], rows=rows, det=det, stats=st,
                   bug_class=d["bug_class"], deep=deep, wall=wall, tsim=tsim, budget=B,
                   seeds=sorted({r["seed"] for r in runs}))
# Holm cho so sánh Đề xuất - Uniform v3 (baseline chính) trên 6 IP
pv3 = sorted((next(x["p"] for x in out[ip]["stats"] if x["m"] == "Uniform-v3"), ip) for ip in out)
adj = 0.0
for i, (pv, ip) in enumerate(pv3):
    adj = max(adj, min(1.0, (len(pv3) - i) * pv)); out[ip]["holm_uniform_v3"] = adj
# kiểm định xác nhận 50 seed (results/confirm50, sinh bởi core/stats_confirm.py)
if os.path.exists(f"{R}/confirm50/stats.json"): out["confirm"] = json.load(open(f"{R}/confirm50/stats.json"))
# phân tích bổ sung sau khi chấm thử: bin đuôi (results/tail) và thí nghiệm cơ chế (results/mechanism)
if os.path.exists(f"{R}/tail/tail.json"): out["tail"] = json.load(open(f"{R}/tail/tail.json"))
if os.path.exists(f"{R}/mechanism/stats.json"): out["mech"] = json.load(open(f"{R}/mechanism/stats.json"))
# Holm cho các so sánh chính Đề xuất - Uniform, tính riêng cho nhóm 3 IP tự viết và nhóm IP mã nguồn mở
for grp in (["fifo", "cache", "uart"], OSS):
    pu = sorted((next(x["p"] for x in out[ip]["stats"] if x["m"] == "Uniform"), ip) for ip in grp if ip in out)
    adj = 0.0
    for i, (pv, ip) in enumerate(pu):
        adj = max(adj, min(1.0, (len(pu) - i) * pv)); out[ip]["holm_uniform"] = adj
json.dump(out, open("docs/report/data.json", "w"), ensure_ascii=False, indent=1)
for ip in [k for k in out if k not in ("confirm", "tail", "mech")]: print(ip, out[ip]["wall"]["Proposed"], out[ip]["tsim"]["Proposed"], out[ip]["wall"]["Uniform"], out[ip]["det"]["Proposed"])
