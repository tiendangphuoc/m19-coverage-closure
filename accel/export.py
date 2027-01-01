"""Ghi expect.txt (kết quả mô phỏng mà board phải trùng) và stim.txt (chuỗi do bộ giải tìm được cho từng bin)"""
from accel.sat import *
if __name__ == "__main__":
    a = Accel(); a.clear(); c, lg = a.run(1 << 32, 2000); Q = A + "/quartus"; open(Q + "/expect.txt", "w").write("".join(f"{e} {t} {b}\n" for b, e, t in lg if b in COV)); print("expect:", sum(b in COV for b, _, _ in lg), "bin", c, "chu kỳ")
    s = Sat(); rng = np.random.default_rng(1); ep = 99 << 32; n = 0; bins = [b for b in gen.COV if b.startswith("x_") and b not in {q[0] for q in lg}]; rng.shuffle(bins); t0 = time.time(); f = open(Q + "/stim.txt", "w")
    for b in bins:
        if n >= 24 or time.time() - t0 > 80: break
        r, x, c, d = attempt(a, s, b, ep, 40); ep += 40
        if x is not None and len(x) <= 500: f.write(b + " " + " ".join(f"{int(q):X}" for q in x) + "\n"); n += 1
    f.close(); print("stim:", n)
