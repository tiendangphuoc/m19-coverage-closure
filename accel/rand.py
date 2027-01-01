"""Chạy ngẫu nhiên dài trên làn tăng tốc (mô phỏng). python accel/rand.py <tuned|uniform> <seed> <triệu chu kỳ> -> results/accel/rand_*.json"""
from accel.engine import *
import json, time
V1 = set(gen.V1)
def curve(mode, seed, budget, out=None):
    a = Accel(); a.clear(); first = {}; cyc = 0; ep = seed << 32; t0 = time.time(); n = 2000
    while cyc < budget and len(first) < NC:
        # chu kỳ của phiên chạm bin được ước lượng theo đầu lô, làm tròn lên: cyc + n phiên
        c, lg = a.run(ep, n, mode == "uniform"); 
        for b, e, t in lg:
            if b in COV and b not in first: first[b] = (cyc + int(c * (e - ep + 1) / n), e, t)
        cyc += c; ep += n
    r = dict(mode=mode, seed=seed, cycles=cyc, covered=len(first), v1=len(V1 & set(first)), total=NC, missing=[b for b in gen.COV if b not in first], first=first, wall=time.time() - t0); 
    if out: os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(r, open(out, "w"))
    return r
if __name__ == "__main__":
    m, s, b = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) * 1e6; r = curve(m, s, b, f"{R}/results/accel/rand_{m}_{s}.json"); print(m, s, r["cycles"], r["covered"], r["missing"], round(r["wall"]))
