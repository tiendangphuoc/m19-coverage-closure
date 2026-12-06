"""Đánh giá lỗi cấy giữ lại: chạy toàn bộ test đã sinh (theo thứ tự) trên từng mutant.
Phát hiện = scoreboard (mô hình tham chiếu) báo sai. Để nhanh, chỉ gọi scoreboard cho test có
output khác bản golden (golden đã qua scoreboard nên test giống golden chắc chắn không lỗi)."""
import numpy as np
from core import sim


def evaluate(dut, tests, chunk=500, golden=None):
    gexe = sim.build(dut.NAME, dut.TOP)
    if golden is None:
        golden = []
        for i in range(0, len(tests), chunk):
            golden += sim.run(gexe, tests[i:i + chunk], dut.NOUT)
    out = {}
    for bug in dut.BUGS:
        exe = sim.build(dut.NAME, dut.TOP, bug)
        cyc = 0; found = None
        for i in range(0, len(tests), chunk):
            part = tests[i:i + chunk]
            tr = sim.run(exe, part, dut.NOUT)
            for j, (s, t) in enumerate(zip(part, tr)):
                cyc += len(s)
                if not np.array_equal(t, golden[i + j]) and dut.check(s, t) >= 0:
                    found = cyc; break
            if found: break
        out[bug] = found
    return out
