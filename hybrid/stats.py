"""Thống kê theo docs/THU_NGHIEM_LUAN_VAN.md. Đọc results/hybrid/*.json, ghi STATS.md, stats.json. Dùng: python hybrid/stats.py"""
import json, os, sys
import numpy as np
from scipy.stats import mannwhitneyu
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.exp_mechanism import holm, a12
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "hybrid")
IPS = ["fifo", "cache", "uart", "uart_oss", "axi_cdma"]
MS = ["CRT-RandKnob", "Uniform-v3", "Proposed", "HyCov", "HyCov-v3", "HyCov-TS", "HyCov-RandState", "HyCov-Reset"]
D = {ip: json.load(open(f"{R}/{ip}.json")) for ip in IPS}
def V(ip, m, k="t100"):
    B = D[ip]["budget"]; rs = sorted((r for r in D[ip]["runs"] if r["method"] == m), key=lambda r: r["seed"])
    if k == "t100": return np.array([r["t100"] or B + 1 for r in rs], float)
    if k == "w100": return np.array([r["w100"] if r["w100"] is not None else r["wall"] for r in rs], float)
    return np.array([r.get(k, 0) for r in rs], float)
rows = {ip: {m: dict(n=len(V(ip, m)), n100=int((V(ip, m) <= D[ip]["budget"]).sum()), med=float(np.median(V(ip, m))), q=[float(x) for x in np.percentile(V(ip, m), [25, 75])],
        w=float(np.median(V(ip, m, "w100"))), tf=float(np.median(V(ip, m, "t_formal"))), miss=float(np.mean([len(r["missing"]) for r in D[ip]["runs"] if r["method"] == m])))
        for m in MS} for ip in IPS}
tests = []
def fam(name, pairs, k="t100"):
    ts = []
    for ip in IPS:
        for a, b in pairs:
            x, y = V(ip, a, k), V(ip, b, k); ts.append(dict(family=name, ip=ip, a=a, b=b, p=float(mannwhitneyu(x, y, alternative="two-sided").pvalue), a12=a12(x, y)))
    for t, q in zip(ts, holm(np.array([t["p"] for t in ts]))): t["p_holm"] = float(q)
    tests.extend(ts)
fam("primary", [("HyCov", "Proposed"), ("HyCov", "CRT-RandKnob")])
fam("ablation", [("HyCov", "HyCov-RandState"), ("HyCov", "HyCov-Reset")])
fam("ts_cycles", [("HyCov-TS", "HyCov")]); fam("ts_formal", [("HyCov-TS", "HyCov")], "t_formal")
# điểm hòa vốn: tốc độ simulator lớn nhất mà trung vị (chu kỳ/S + thời gian giải) của HyCov còn thấp hơn đối thủ. Seed không đạt lấy bằng ngân sách (có lợi cho đối thủ)
def hv(ip, a, b):
    f = lambda m, s: np.median(np.minimum(V(ip, m), D[ip]["budget"]) / s + V(ip, m, "t_formal"))
    ok = [s for s in np.logspace(2, 8, 1201) if f(a, s) < f(b, s)]; return float(max(ok)) if ok else 0.0
even = {ip: {b: hv(ip, "HyCov", b) for b in ("CRT-RandKnob", "Proposed")} for ip in IPS}
nb = {ip: float(np.median([sum(v == "bmc" for v in r["by"].values()) for r in D[ip]["runs"] if r["method"] == "HyCov"])) for ip in IPS}
q = {ip: {m: {k: int(sum(r["q"][k] for r in D[ip]["runs"] if r["method"] == m)) for k in ("calls", "sat", "unsat", "limit", "confirmed")} for m in MS if m.startswith("Hy")} for ip in IPS}
json.dump(dict(rows=rows, tests=tests, q=q, even=even, nb=nb, budget={ip: D[ip]["budget"] for ip in IPS}, reach={ip: D[ip]["runs"][0]["reach"] for ip in IPS}), open(f"{R}/stats.json", "w"), indent=1)
L = ["# HyCov: thử nghiệm sơ bộ (seed 7000-7029, chốt trước ở docs/THU_NGHIEM_LUAN_VAN.md)", ""]
for ip in IPS:
    L += [f"## {ip} (ngân sách {D[ip]['budget']:,}, {D[ip]['runs'][0]['reach']} bin reachable)", "", "| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |", "|---|---|---|---|---|---|"]
    for m in MS:
        r = rows[ip][m]; f = lambda x: "không đạt" if x > D[ip]["budget"] else f"{x/1000:.0f}k"
        L.append(f"| {m} | {r['n100']}/{r['n']} | {f(r['med'])} | {f(r['q'][0])} – {f(r['q'][1])} | {r['w']:.2f} | {r['tf']:.2f} |")
    L.append("")
L += ["| Họ | IP | A so với B | p | p_Holm | A12 = P(A nhỏ hơn) |", "|---|---|---|---|---|---|"] + [f"| {t['family']} | {t['ip']} | {t['a']} so với {t['b']} | {t['p']:.2g} | {t['p_holm']:.2g} | {t['a12']:.2f} |" for t in tests]
L += ["", "Lời gọi BMC (tổng 30 seed): " + json.dumps(q)]
L += ["", "Điểm hòa vốn (chu kỳ/giây): " + json.dumps(even)]
open(f"{R}/STATS.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
