"""THĂM DÒ (không có trong bản chốt trước): HyCov với đuôi test dài hơn sau khi chạm bin (HYTAIL=512 thay vì 32), dừng khi đóng coverage;
và cho chạy tiếp CRT-RandKnob tới số chu kỳ trung vị của Proposed. Dùng: HYTAIL=512 python hybrid/bugs_extra.py <ip> <số seed>"""
import sys, os, json, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from hybrid import method, exp
from core import bugeval, sim
R = os.path.join(sim.ROOT, "results", "hybrid"); ip, n = sys.argv[1], int(sys.argv[2]); dut = importlib.import_module(f"duts.{ip}.dut")
B = exp.BUDGET.get(ip, 600000); T = int(np.median([r["t100"] or B for r in json.load(open(f"{R}/{ip}.json"))["runs"] if r["method"] == "Proposed"])); out = []
for s in range(7000, 7000 + n):
    h = method.run(dut, "HyCov", s, B, keep=True); c = method.run(dut, "CRT-RandKnob", s, B, keep=True); ts, k = [], 0
    for t in h["tests"]:
        ts.append(t); k += len(t)
        if h["t100"] and k >= h["t100"]: break
    m = k
    for t in c["tests"]:
        if k >= T: break
        ts.append(t); k += len(t)
    b = bugeval.evaluate(dut, ts); out.append(dict(seed=s, t100=h["t100"], cycles=k, closed=m, bugs=b))
json.dump(dict(target=T, tail=method.TAIL, runs=out), open(f"{R}/bugs_extra_{ip}_tail{method.TAIL}.json", "w"))
f = lambda lim: np.mean([sum(v is not None and v <= (r["closed"] if lim else 1e12) for v in r["bugs"].values()) for r in out])
print(ip, "đuôi", method.TAIL, "trung vị t100", np.median([r["t100"] or B + 1 for r in out]), "| lỗi lúc đóng coverage", f(True), "| chạy tiếp tới", T, "chu kỳ:", f(False))
