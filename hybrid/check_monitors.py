"""Kiểm monitor Verilog khớp dut.coverage() (Python, Đồ án 2) trên test ngẫu nhiên. Dùng: python hybrid/check_monitors.py [số test]"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim
from hybrid.engine import Engine
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
for ip in (sys.argv[2].split(",") if len(sys.argv) > 2 else ["fifo", "cache", "uart", "uart_oss"]):
    dut = importlib.import_module(f"duts.{ip}.dut"); e = Engine(ip); exe = sim.build(ip, dut.TOP); rng = np.random.default_rng(77)
    bad = {}; seen = set()
    for i in range(N):
        kn = {d: v[rng.integers(len(v))] for d, v in dut.KNOBS.items()}
        t = np.concatenate([dut.gen(kn, rng), np.full(4, 0x20000 if ip == "uart" else 0x400 if ip == "uart_oss" else 0, np.uint32)])
        h = dut.coverage(t, sim.run(exe, [t], dut.NOUT)[0]); _, m = e.replay(t); hm = {dut.BINS[j] for j in np.nonzero(m)[0]}
        seen |= h
        for b in h ^ hm: bad.setdefault(b, []).append((i, b in h))
    print(f"{ip}: {N} test, {len(seen)}/{len(dut.BINS)} bin được chạm, AIG {e.nA} AND, {e.nL} latch, lệch {({k: (len(v), v[0]) for k, v in bad.items()})}", flush=True)
