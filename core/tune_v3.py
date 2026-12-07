"""Tinh chỉnh v3 trên seed 100-119 (không dùng seed đánh giá). In số seed đạt 100% và trung vị chu kỳ tới 100%."""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner
from methods import strategies as S
V = {
 "old":      dict(),
 "noDeps":   dict(frontier=False, use_deps=False),
 "d0.5":     dict(frontier=False, depth_w=0.5),
 "d0.2":     dict(frontier=False, depth_w=0.2),
 "d0.5e.3":  dict(frontier=False, depth_w=0.5, eta=0.3),
 "fr_e.3":   dict(eta=0.3),
 "d1":       dict(frontier=False, depth_w=1.0),
 "d0.5noval":dict(frontier=False, depth_w=0.5, use_val=False),
 "d0noval":  dict(use_val=False),
 "d.5m.5":   dict(frontier=False, depth_w=0.5, mix=0.5),
 "d.5m.5nv": dict(frontier=False, depth_w=0.5, mix=0.5, use_val=False),
 "d.5m.5ucb":dict(frontier=False, depth_w=0.5, mix=0.5, selector="ucb"),
 "d.5m.5e.1":dict(frontier=False, depth_w=0.5, mix=0.5, eta=0.1),
 "d.5m1":    dict(frontier=False, depth_w=0.5, mix=1.0),
 "d1m1":     dict(frontier=False, depth_w=1.0, mix=1.0),
 "d.5m1nv":  dict(frontier=False, depth_w=0.5, mix=1.0, use_val=False),
 "d0.5ucb":  dict(frontier=False, depth_w=0.5, selector="ucb"),
}
sel = sys.argv[2].split(",") if len(sys.argv) > 2 else list(V)
ns = int(sys.argv[3]) if len(sys.argv) > 3 else 12
for ip in sys.argv[1].split(","):
    dut = importlib.import_module(f"duts.{ip}.dut")
    for v in sel:
        orig = runner.make
        runner.make = lambda m, d, c, r, v=v: S.Targeted(d, c, r, name=v, **V[v])
        t = []
        for s in range(100, 100 + ns):
            res = runner.run(dut, "x", s, 600000, keep_tests=False); c = res["curve"]
            i = (c[:, 1] >= res["reach"]).nonzero()[0]; t.append(c[i[0], 0] if len(i) else 1e9)
        runner.make = orig
        t = np.array(t)
        print(f"{ip:5s} {v:9s} 100%: {(t<1e9).sum():2d}/{ns}  median {np.median(t)/1e3:7.0f}k  mean(cap) {np.mean(np.minimum(t,6e5))/1e3:5.0f}k", flush=True)
