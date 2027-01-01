"""Kiểm hai mô hình (RTL làn tăng tốc và AIG của bộ giải) cho cùng coverage từng chu kỳ; kiểm nhật ký tái tạo được. python accel/check.py [số phiên] [phiên đầu]"""
from accel.sat import *
if __name__ == "__main__":
    n = int(sys.argv[1]); e0 = int(sys.argv[2]); a = Accel(); s = Sat(); bad = cyc = 0
    for e in range(e0, e0 + n):
        a.clear(); c, lg, v, h = a.run(e, 1, e % 5 == 0, cap=True, caph=True); hw = np.stack([(h[:, i // 32] >> (i % 32)) & 1 for i in range(N)], 1); _, sw = s.state(v, True)
        ok = np.array_equal(hw, sw) and {(IX[b], t) for b, _, t in lg} == {(i, int(np.flatnonzero(hw[:, i])[0])) for i in range(N) if hw[:, i].any()}; bad += not ok; cyc += len(v)
        if not ok and bad < 4: d = np.argwhere(hw != sw); print("lệch ở phiên", e, d[:3], [gen.BINS[i] for i in set(d[:20, 1])], "nhật ký khác" if not len(d) else "")
    print(f"{n} phiên, {cyc} chu kỳ: {n - bad}/{n} trùng khớp từng chu kỳ giữa RTL FPGA và mô hình bộ giải")
