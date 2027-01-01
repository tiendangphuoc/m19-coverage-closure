"""Coverage theo CẶP có thứ tự, tự sinh từ coverage plan: bin i rồi bin j trong vòng W chu kỳ. Cặp chưa gặp được giao cho BMC,
gieo ngay tại trạng thái vừa chạm i, mục tiêu j. Không cần viết thêm bin, không dùng thông tin về lỗi cấy."""
import os, sys, importlib, ctypes, time
os.environ.setdefault("HYTAIL", "512")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from hybrid import method
from hybrid.engine import Engine
from expose.engine import Miter
W = 64
class Hits:
    def __init__(self, ip, bins):
        self.e = e = Engine(ip); so = ctypes.CDLL(os.path.join(os.path.dirname(__file__), "..", "build", "expose", "libaigsim.so")); self.f = so.aighits
        self.vb = np.full(e.nI, -1, np.int32); self.rst = -1
        for i, (n, b) in e.inp.items():
            if n == "v": self.vb[i] = b
            elif n == "rst_n": self.rst = i
        self.oi = np.array([e.out[i] for i in range(len(bins))], np.int32); self.n = len(bins)
    def __call__(self, t):
        s = np.ascontiguousarray(t, np.uint32); o = np.zeros((len(s), self.n), np.uint8); c = lambda a: a.ctypes.data_as(ctypes.c_void_p)
        self.f(ctypes.c_void_p(self.e.g), c(s), len(s), c(self.vb), self.rst, c(self.oi), self.n, c(o)); return o
def seen(H):
    c = np.cumsum(H.astype(np.int32), 0); d = c.copy(); d[W:] -= c[:-W]; return ((d > 0).astype(np.float32).T @ H.astype(np.float32)) > 0
def directed(dut, tests, seed, limit, tail=512, K=64, start="pair"):
    """thêm test cho các cặp chưa gặp tới khi tổng số chu kỳ thêm >= limit"""
    hh = Hits(dut.NAME, dut.BINS); rng = np.random.default_rng([seed, 9]); P = np.zeros((hh.n, hh.n), bool); pool = [[] for _ in range(hh.n)]; new = []; cyc = 0
    def add(t):
        H = hh(t); P[:] |= seen(H)
        for i in np.flatnonzero(H.any(0)):
            if len(pool[i]) < 30: q = np.flatnonzero(H[:, i]); pool[i].append((t, int(q[rng.integers(min(len(q), 3))])))
    for t in tests: add(t)
    ok = [i for i in range(hh.n) if dut.BINS[i] not in dut.UNREACHABLE and pool[i]]; fail = np.zeros_like(P, int); st = dict(p0=int(P.sum()), calls=0, sat=0); t0 = time.time()
    while cyc < limit:
        U = [(i, j) for i in ok for j in ok if i != j and not P[i, j] and fail[i, j] < 2]
        if not U: break
        m = min(fail[i, j] for i, j in U); U = [u for u in U if fail[u] == m]; i, j = U[rng.integers(len(U))]
        t, c = min((pool[i][rng.integers(len(pool[i]))] for _ in range(3)), key=lambda x: x[1]); stim = t[:c + 1]
        kn = {d: v[rng.integers(len(v))] for d, v in dut.KNOBS.items()}; kn["len"] = max(kn["len"], 64); fill = dut.gen(kn, rng)
        while len(fill) < K + tail: fill = np.concatenate([fill, dut.gen(kn, rng)])
        s, _ = hh.e.replay(stim); r, w = hh.e.bmc(s, j, K, 2000, fill, stim[-1]); st["calls"] += 1; cyc += len(stim)
        if r <= 0: fail[i, j] += 1; continue
        st["sat"] += 1; x = np.concatenate([stim, w, fill[r:r + tail]]); new.append(x); cyc += len(x); add(x)
        if not P[i, j]: fail[i, j] += 1
    st.update(p1=int(P.sum()), cyc=cyc, sec=round(time.time() - t0, 1)); return new, st
