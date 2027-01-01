"""Gom results/accel/*.json thành summary.json và SUMMARY.md"""
from accel.engine import R, gen
import json, glob, os, numpy as np
D = R + "/results/accel"; J = lambda g: [json.load(open(f)) for f in sorted(glob.glob(f"{D}/{g}.json"))]; V1 = set(gen.V1); S = {"hyb": [], "rand": []}
for r in J("rand_*"): S["rand"].append(dict(mode=r["mode"], seed=r["seed"], cycles=r["cycles"], covered=r["covered"], v1=r["v1"]))
for m in ("tuned", "uniform"):
    L = J(f"rand_{m}_*")
    if L: u = set().union(*[set(r["first"]) for r in L]); S["union_" + m] = dict(cycles=sum(r["cycles"] for r in L), covered=len(u), v1=len(u & V1), n=len(L), missing=sorted(set(gen.COV) - u))
for r in J("hyb_*"): S["hyb"].append({k: r[k] for k in ("mode", "seed", "var", "after_random", "covered", "v1", "cycles", "t_fpga", "t_sat", "wall", "calls", "sat", "confirmed", "unsat", "limit", "nonear")} | dict(missing_branch=sum("beq" in b.split("__")[-1] or "blt" in b for b in r["missing"]), missing=r["missing"], med_call=float(np.median([x[2] for x in r["log"] if x[1] is not None])) if any(x[1] is not None for x in r["log"]) else None))
# so từng phần tại cùng 150 giây chạy thật, seed 1 và 2
S["abl"] = {}
for v in ("full", "wide", "nosteer", "reset"):
    S["abl"][v] = []
    for r in J(f"hyb_tuned_{v}_[12]"):
        n = sum(c[3] <= 150 for c in r["curve"]); lg = [x for x in r["log"][:n - 1] if x[1] is not None]; S["abl"][v].append(dict(seed=r["seed"], covered=r["curve"][n - 1][2], calls=len(lg), sat=sum(x[1] > 0 for x in lg), med_call=float(np.median([x[2] for x in lg])) if lg else 0))
json.dump(S, open(D + "/summary.json", "w"), indent=1, ensure_ascii=False)
L = ["# Kết quả FPGA kết hợp bộ giải (RTL chạy bằng Verilator, thời gian FPGA suy từ 50 MHz)", "", "| Cách | Bộ sinh | Seed | Bin (trên 429) | Kế hoạch gốc (trên 173) | Triệu chu kỳ | Giây FPGA suy ra | Giây giải | Gọi | Tìm được | Xác nhận |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in S["rand"]: L.append(f"| ngẫu nhiên | {r['mode']} | {r['seed']} | {r['covered']} | {r['v1']} | {r['cycles']/1e6:.0f} | {r['cycles']/5e7:.2f} | | | | |")
for r in S["hyb"]: L.append(f"| {r['var']} | {r['mode']} | {r['seed']} | {r['covered']} | {r['v1']} | {r['cycles']/1e6:.1f} | {r['t_fpga']:.2f} | {r['t_sat']:.1f} | {r['calls']} | {r['sat']} | {r['confirmed']} |")
for m in ("tuned", "uniform"):
    if "union_" + m in S: u = S["union_" + m]; L.append(f"\nGộp {u['n']} lần chạy ngẫu nhiên {m}: {u['covered']}/429 bin, {u['v1']}/173 bin gốc, {u['cycles']/1e9:.2f} tỉ chu kỳ.")
open(D + "/SUMMARY.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
