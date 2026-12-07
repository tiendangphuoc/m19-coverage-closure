"""Chạy nhanh: tất cả phương pháp × N seed trên một IP. Dùng: python -m core.exp_smoke fifo 600000 10"""
import sys, os, importlib, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner, bugeval
name, budget, ns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bug = len(sys.argv) > 4
dut = importlib.import_module(f"duts.{name}.dut")
for m in ["CRT", "Uniform", "DirectFuzz", "Proposed", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix"]:
    res = []; bugs = []
    for s in range(100, 100 + ns):  # seed 100+ để tinh chỉnh; seed đánh giá cuối là 1000-1019 (core/exp_full.py)
        r = runner.run(dut, m, s, budget, keep_tests=bug); c = r['curve']
        def t2(f):
            i = (c[:, 1] >= f * r['reach']).nonzero()[0]; return c[i[0], 0] if len(i) else np.inf
        res.append((t2(.95), t2(1.0), c[-1, 1], r['wall']))
        if bug:
            b = bugeval.evaluate(dut, r['tests']); bugs.append(sum(v is not None for v in b.values()))
    a = np.array(res)
    print(f"{m:13s} t95 med {np.median(a[:,0]):>9.0f}  t100 med {np.median(a[:,1]):>9.0f} "
          f"100%: {np.isfinite(a[:,1]).sum()}/{ns}  final {a[:,2].mean():.1f}/{r['reach']}  wall {a[:,3].mean():.1f}s"
          + (f"  bugs {np.mean(bugs):.1f}/{len(dut.BUGS)}" if bug else ""), flush=True)
