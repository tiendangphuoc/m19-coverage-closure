"""Pha 2 "phơi lỗi": sau khi HyCov đóng coverage, với từng mutant huấn luyện còn sống, tìm chuỗi input làm output khác bản golden.
Trạng thái gieo: (1) chỗ trong mô phỏng mà mutant đã làm lệch trạng thái bên trong nhưng chưa lộ ra output (lệch ngầm); (2) nếu chưa
từng lệch, trạng thái tại lúc chạm một bin đã phủ bất kỳ. Phương án đối chứng 'reset': luôn từ reset."""
import os, sys, importlib
os.environ.setdefault("HYTAIL", "512")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, time
from hybrid import method
from hybrid.method import LEVELS, TAIL
from expose.engine import Miter
def closure(dut, seed, budget):
    r = method.run(dut, "HyCov", seed, budget, keep=True); ts, k = [], 0
    for t in r["tests"]:
        ts.append(t); k += len(t)
        if r["t100"] and k >= r["t100"]: break
    return ts, r["t100"]
def expose(dut, M, tests, seed, mode="latent", tries=4, tmax=60.0):
    rng = np.random.default_rng([seed, 77]); live = list(range(1, M.N + 1)); lat = {}; stat = dict(calls=0, sat=0, latent=0, reach=0, limit=0, unsat=0)
    def run(t):
        nonlocal live
        f, i, c = M.sim(t, live)
        for k, a, b in zip(live, f, i):
            if a < 0 and b >= 0: lat.setdefault(k, []).append((t, int(b)))
        live = [k for k, a in zip(live, f) if a < 0]
    for t in tests: run(t)
    new = []; t0 = time.time(); start = len(live); cyc = 0
    for a in range(tries):
        for k in list(live):
            if k not in live or time.time() - t0 > tmax: continue
            stim = np.zeros(0, np.uint32); src = "reach"
            if mode != "reset":
                if k in lat and mode == "latent": t, b = lat[k][rng.integers(len(lat[k]))]; stim = t[:b]; src = "latent"
                else: t = tests[rng.integers(len(tests))]; stim = t[:rng.integers(len(t))]
            K, cl = LEVELS[a]; kn = {d: v[rng.integers(len(v))] for d, v in dut.KNOBS.items()}; kn["len"] = max(kn["len"], 64); fill = dut.gen(kn, rng)
            while len(fill) < K + TAIL: fill = np.concatenate([fill, dut.gen(kn, rng)])
            r, w = M.bmc(k, stim, K, cl, fill, stim[-1] if len(stim) else fill[0]); stat["calls"] += 1; cyc += len(stim)
            if r <= 0: stat["unsat" if r == 0 else "limit"] += 1; continue
            stat["sat"] += 1; stat[src] += 1; t = np.concatenate([stim, w, fill[r:r + TAIL]]); new.append(t); cyc += len(t); run(t)
    return new, dict(stat, start=start, left=len(live), sec=round(time.time() - t0, 1), cyc=cyc)
def curve(M, tests):
    """chu kỳ (cộng dồn) mà từng mutant bị lộ lần đầu"""
    live = list(range(1, M.N + 1)); out = {}; c = 0
    for t in tests:
        f, _, _ = M.sim(t, live)
        for k, a in zip(live, f):
            if a >= 0: out[k] = c + int(a)
        live = [k for k, a in zip(live, f) if a < 0]; c += len(t)
        if not live: break
    return out
