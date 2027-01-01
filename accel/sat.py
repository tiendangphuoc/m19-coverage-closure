"""Bộ giải gieo từ trạng thái: tái tạo phiên (từ số phiên + chu kỳ), lấy trạng thái trên AIG, hỏi BMC."""
from accel.engine import *
import time
class Sat:
    def __init__(s):
        s.l = ctypes.CDLL(B + "/libsat.so"); s.l.aig_load.restype = ctypes.c_void_p; s.g = ctypes.c_void_p(s.l.aig_load((B + "/m.aig").encode()))
        inf = (ctypes.c_int * 4)(); s.l.aig_info(s.g, inf); s.nI, s.nL, s.nO, _ = inf; s.vb = np.full(s.nI, -1, np.int32); s.rst = -1; s.out = {}
        for ln in open(B + "/m.map"):
            p = ln.split()
            if p[0] == "input" and p[3] == "v": s.vb[int(p[1])] = int(p[2])
            elif p[0] == "input" and p[3] == "rst_n": s.rst = int(p[1])
            elif p[0] == "output" and p[3] == "hit": s.out[int(p[2])] = int(p[1])
    def state(s, v, hits=False):
        v = np.ascontiguousarray(v, np.uint64); st = np.zeros(s.nL, np.uint8); h = np.zeros((len(v), s.nO), np.uint8) if hits else None
        s.l.simst(s.g, P(v, ctypes.c_uint64), len(v), P(s.vb, ctypes.c_int), s.rst, P(st, ctypes.c_uint8), P(h, ctypes.c_uint8) if hits else None)
        return (st, h[:, [s.out[i] for i in range(N)]]) if hits else st
    def bmc(s, st, b, K, lim, fill, free=None, cyc=None):
        """free: mặt nạ bit của v được để tự do; các bit khác giữ đúng giá trị trong fill (None: mọi bit tự do)"""
        fix = np.full((K, s.nI), 2, np.uint8); fix[:, s.vb < 0] = 0; fix[:, s.rst] = 1; 
        if free is not None:
            for i in np.flatnonzero(s.vb >= 0):
                bit = (fill[:K] >> np.uint64(s.vb[i])) & np.uint64(1); ok = np.zeros(K, bool)
                if (free >> int(s.vb[i])) & 1: ok[slice(None) if cyc is None else cyc] = True
                fix[:, i] = np.where(ok, 2, bit)
        hold = np.zeros(s.nI, np.uint8); win = np.full((K, s.nI), 2, np.uint8); i3 = (ctypes.c_int64 * 3)()
        U = ctypes.c_uint8; r = s.l.bmcw(s.g, P(st, U), s.out[IX[b]], K, max(0, K - 3), P(fix, U), int(lim), P(win, U), i3) if free is not None else s.l.bmc(s.g, P(st, U), s.out[IX[b]], K, P(fix, U), P(hold, U), int(lim), P(win, U), i3); s.nc = i3[0]
        if r <= 0: return r, None
        o = np.array(fill[:r], np.uint64)
        for i in np.flatnonzero(s.vb >= 0):
            w = win[:r, i]; m = np.uint64(1) << np.uint64(s.vb[i]); o = np.where(w < 2, (o & ~m) | np.where(w == 1, m, np.uint64(0)), o)
        return r, o
DATA = 0xffffffff | (7 << 53)
def free_cycles(prov, m=2):
    """Chu kỳ có dữ liệu thật sự đi vào m lệnh cuối: nhịp nạp của chính các lệnh đó và nhịp đọc bộ nhớ của lw gần nhất nạp thanh ghi nguồn"""
    src = {}; ld = None; fet = []; ret = []
    for t, x in enumerate(prov.tolist()):
        if (x >> 34) & 1:
            i = x & 0xffffffff; op = i & 127; rd = (i >> 7) & 31; ret.append((dict(src), (i >> 15) & 31, (i >> 20) & 31))
            if op == 3 and ld is not None: src[rd] = ld
            elif op not in (0x63, 0x23): src.pop(rd, None)
        if (x >> 33) & 1: fet.append(t)
        if (x >> 32) & 1: ld = t
    F = set(fet[-m - 2:])
    for S_, a, b in ret[-m:]: F |= {S_[q] for q in (a, b) if q in S_}
    return sorted(F)
def attempt(a, s, b, ep, n=40, uni=0, lim=2000, steer=True, wide=False):
    """Một lượt phối hợp: FPGA tìm điểm gần trúng của b (bộ sinh được lái), bộ giải điền dữ liệu. Trả về (kết quả, stimulus, chu kỳ FPGA, giây bộ giải)"""
    md = uni | (2 if steer else 0)
    if steer: a.steer(gen.near_ops(b))
    a.clear([gen.NEAR[b]]); c, lg = a.run(ep, n, md); w = [x for x in lg if x[0] == gen.NEAR[b]]
    if not w: return None, None, c, 0.0
    _, _, v, pv = a.run(w[0][1], 1, md, cap=True, prov=True); t = w[0][2] + 1; v = v[:t]; t0 = time.time(); F = list(range(max(0, t - 250), t)) if wide else free_cycles(pv[:t]); q = F[0] if F else 0
    r, x = s.bmc(s.state(v[:q]), b, t - q, lim, v[q:], DATA, [f - q for f in F])
    return r, (np.concatenate([v[:q], x]) if r > 0 else None), c, time.time() - t0
