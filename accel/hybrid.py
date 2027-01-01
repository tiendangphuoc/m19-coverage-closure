"""Vòng lặp FPGA + bộ giải. python accel/hybrid.py <tuned|uniform> <seed> <phương án> [giây tối đa] [triệu chu kỳ ngẫu nhiên ban đầu]
Phương án: full (đủ) | nosteer (FPGA không được lái về điểm gần trúng) | wide (bộ giải được tự do mọi dữ liệu trong 250 chu kỳ cuối) | steeronly (lái bộ sinh, không có bộ giải) | reset (bộ giải đi từ reset, không dùng FPGA dẫn đường)
Chu kỳ FPGA đếm trên RTL của làn; thời gian FPGA = chu kỳ / 50 MHz là SUY RA, chưa đo trên board. Thời gian bộ giải là thời gian thật trên máy này, một luồng."""
from accel.sat import *
import json
FHZ = 50e6
class Hyb:
    def __init__(s, mode, seed, var):
        s.a = Accel(); s.s = Sat(); s.uni = int(mode == "uniform"); s.mode, s.seed, s.var = mode, seed, var; s.ep = seed << 32; s.rng = np.random.default_rng(seed)
        s.cyc = 0; s.ts = 0.0; s.by = {}; s.fail = {}; s.q = dict(calls=0, sat=0, confirmed=0, unsat=0, limit=0, nonear=0); s.a.clear(); s.loads = 0
    def fpga(s, n, pfx=None):
        if pfx is not None: s.a.load(pfx); s.loads += len(pfx)
        c, lg = s.a.run(s.ep, n, s.uni, 0 if pfx is None else len(pfx)); s.cyc += c; s.ep += n; h = {b for b, _, _ in lg if b in COV}
        for b in h: s.by.setdefault(b, "rand" if pfx is None else "sat")
        return h
    def target(s, b):
        x = None
        if s.var == "steeronly":          # chỉ lái bộ sinh trên FPGA về các lệnh của bin, không có bộ giải
            n = 40 * 4 ** min(4, s.fail.get(b, 0)); s.a.steer(gen.near_ops(b)); s.a.clear(); c, lg = s.a.run(s.ep, n, 2 | s.uni); s.cyc += c; s.ep += n
            for q in {q for q, _, _ in lg if q in COV}: s.by.setdefault(q, "steer")
            s.fail[b] = s.fail.get(b, 0) + 1; return None, 0.0
        if s.var == "reset":
            K = [64, 128, 256][min(2, s.fail.get(b, 0))]; fill = s.rng.integers(0, 1 << 61, K, dtype=np.uint64) & ~np.uint64(7 << 57); t0 = time.time(); r, x = s.s.bmc(s.s.state(np.zeros(0, np.uint64)), b, K, 2000, fill); d = time.time() - t0
        else:
            n = 40 * 4 ** min(3, s.fail.get(b, 0)); r, x, c, d = attempt(s.a, s.s, b, s.ep, n, s.uni, steer=s.var != "nosteer", wide=s.var == "wide"); s.cyc += c; s.ep += n
            if r is None: s.q["nonear"] += 1; s.fail[b] = s.fail.get(b, 0) + 1; return None, 0.0
        s.q["calls"] += 1; s.ts += d
        if x is None: s.q["unsat" if r == 0 else "limit"] += 1; s.fail[b] = s.fail.get(b, 0) + 1; return r, d
        s.q["sat"] += 1; s.a.clear(); s.fpga(20, x); ok = b in s.by; s.q["confirmed"] += ok
        if not ok: s.fail[b] = s.fail.get(b, 0) + 1
        return r, d
if __name__ == "__main__":
    mode, seed, var = sys.argv[1], int(sys.argv[2]), sys.argv[3]; T = float(sys.argv[4]) if len(sys.argv) > 4 else 50; C0 = float(sys.argv[5]) * 1e6 if len(sys.argv) > 5 else 5e6; h = Hyb(mode, seed, var); w0 = time.time()
    while h.cyc < C0: h.fpga(1000)
    n0 = len(h.by); w1 = time.time(); curve = [(h.cyc, 0.0, n0, 0.0)]; log = []
    while len(h.by) < NC and time.time() - w1 < T:
        b = min((b for b in gen.COV if b not in h.by), key=lambda b: (h.fail.get(b, 0), h.rng.random())); r, d = h.target(b); log.append((b, r, round(d, 3))); curve.append((h.cyc, round(h.ts, 3), len(h.by), round(time.time() - w1, 2)))
    c = set(h.by); r = dict(mode=mode, seed=seed, var=var, after_random=n0, covered=len(c), v1=len(c & set(gen.V1)), total=NC, cycles=h.cyc, t_fpga=h.cyc / FHZ, t_sat=h.ts, wall=time.time() - w1, ram_words=h.loads, **h.q, missing=[b for b in gen.COV if b not in c])
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items() if k != "missing"}, r["missing"][:12], flush=True); r.update(by=h.by, curve=curve, log=log); os.makedirs(R + "/results/accel", exist_ok=True); json.dump(r, open(f"{R}/results/accel/hyb_{mode}_{var}_{seed}.json", "w"))
