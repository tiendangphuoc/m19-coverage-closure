"""Thí nghiệm cơ chế (thiết kế chốt trước ở docs/KIEM_DINH_CO_CHE.md): seed 6000-6019, 6 IP,
Coupled-Diff / Coupled-Uniform (mix=0, mục tiêu điều khiển việc sinh test) và Proposed / Abl-noDiff (v3, mix=1).
Chỉ đo coverage. Ghi results/mechanism/<ip>.json, STATS.md. Dùng: python core/exp_mechanism.py [số luồng] [ip,...]"""
import sys, os, json, importlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.stats import mannwhitneyu
from core import runner
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "mechanism")
METHODS = ["Coupled-Diff", "Coupled-Uniform", "Proposed", "Abl-noDiff"]
IPS = ["fifo", "cache", "uart", "fifo_oss", "cache_oss", "uart_oss"]
BUDGET = {"uart_oss": 3000000}
SEEDS = range(6000, 6020)
FAM = {"primary": ("Coupled-Diff", "Coupled-Uniform"), "coupled_vs_v3": ("Coupled-Diff", "Proposed"),
       "v3_vs_noDiff": ("Proposed", "Abl-noDiff")}


def job(a):
    ip, m, s, B = a
    dut = importlib.import_module(f"duts.{ip}.dut")
    r = runner.run(dut, m, s, B, keep_tests=False)
    c = r["curve"]; i = (c[:, 1] >= r["reach"]).nonzero()[0]
    return dict(method=m, seed=s, reach=r["reach"], final=int(c[-1, 1]), t100=int(c[i[0], 0]) if len(i) else None,
                missing=r["missing"], wall=r["wall"])


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k])); adj[k] = run
    return adj


def a12(x, y):
    return float((np.sum(x[:, None] < y[None, :]) + 0.5 * np.sum(x[:, None] == y[None, :])) / (len(x) * len(y)))


def stats():
    tests, rows = [], {}
    for ip in IPS:
        p = os.path.join(OUT, f"{ip}.json")
        if not os.path.exists(p): continue
        d = json.load(open(p)); B = d["budget"]
        t = lambda m: np.array([r["t100"] if r["t100"] is not None else B + 1 for r in d["runs"] if r["method"] == m])
        rows[ip] = {m: dict(n100=int((t(m) <= B).sum()), n=len(t(m)), med=float(np.median(t(m)))) for m in METHODS}
        for fam, (a, b) in FAM.items():
            x, y = t(a), t(b)
            pv = 1.0 if np.array_equal(np.unique(np.r_[x, y]), [B + 1]) or np.array_equal(x, y) and len(set(x)) == 1 \
                else float(mannwhitneyu(x, y, alternative="two-sided").pvalue)
            tests.append(dict(family=fam, ip=ip, a=a, b=b, p=pv, a12=a12(x, y), budget=B))
    for fam in FAM:
        ts = [s for s in tests if s["family"] == fam]
        for s, q in zip(ts, holm(np.array([s["p"] for s in ts]))): s["p_holm"] = float(q)
    json.dump(dict(rows=rows, tests=tests), open(os.path.join(OUT, "stats.json"), "w"), indent=1)
    L = ["# Thí nghiệm cơ chế (seed 6000-6019, chốt trước ở docs/KIEM_DINH_CO_CHE.md)", "",
         "| IP | " + " | ".join(METHODS) + " |", "|---|" + "---|" * len(METHODS)]
    for ip, r in rows.items():
        B = BUDGET.get(ip, 600000)
        L.append(f"| {ip.upper()} | " + " | ".join(
            f"{r[m]['n100']}/{r[m]['n']}, {('–' if r[m]['med'] > B else f'{r[m][chr(109)+chr(101)+chr(100)]/1000:.0f}k')}" for m in METHODS) + " |")
    L += ["", "Ô: số seed đạt 100% / 20, trung vị chu kỳ tới 100% (– nếu quá nửa không đạt).", "",
          "| Họ | IP | A so với B | p | p_Holm | A12 = P(A nhanh hơn) |", "|---|---|---|---|---|---|"]
    for s in tests:
        L.append(f"| {s['family']} | {s['ip'].upper()} | {s['a']} so với {s['b']} | {s['p']:.3g} | {s['p_holm']:.3g} | {s['a12']:.2f} |")
    open(os.path.join(OUT, "STATS.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    nj = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    ips = sys.argv[2].split(",") if len(sys.argv) > 2 else IPS
    os.makedirs(OUT, exist_ok=True)
    for ip in ips:
        B = BUDGET.get(ip, 600000)
        with Pool(nj) as p:
            res = p.map(job, [(ip, m, s, B) for m in METHODS for s in SEEDS], chunksize=1)
        json.dump(dict(ip=ip, budget=B, seeds=[SEEDS[0], SEEDS[-1]], runs=res), open(os.path.join(OUT, f"{ip}.json"), "w"))
        print(ip, "xong", len(res), flush=True)
    stats()
