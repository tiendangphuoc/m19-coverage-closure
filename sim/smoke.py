"""Smoke test (make smoke): kiểm nhanh toàn bộ chuỗi công cụ trên Verilator, vài phút.

Với mỗi IP (fifo, cache, uart):
  1. build harness Verilator bản đúng, chạy N test ngẫu nhiên, scoreboard phải không báo lỗi;
  2. build một bản lỗi cấy, chạy cùng bộ test, ghi lại scoreboard có bắt được không (chỉ in, không chấm);
  3. chạy phương pháp đề xuất (Proposed) với ngân sách nhỏ, in coverage đạt được.
In "TB_RESULT: PASS" nếu bước 1 sạch ở cả 3 IP và bước 3 chạy hết không lỗi.
Dùng: python sim/smoke.py [số test=20] [ngân sách chu kỳ=100000] [ip,ip]
"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim, runner

n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
budget = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
ips = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else ["fifo", "cache", "uart"]
ok = True
for ip in ips:
    t0 = time.time()
    dut = importlib.import_module(f"duts.{ip}.dut")
    rng = np.random.default_rng(7)
    tests = [dut.gen(dut.DEFAULT, rng) for _ in range(n)]
    tr = sim.run(sim.build(dut.NAME, dut.TOP), tests, dut.NOUT)
    bad = sum(dut.check(s, t) >= 0 for s, t in zip(tests, tr))
    ok &= bad == 0
    print(f"[{ip}] bản đúng: {n} test, scoreboard lệch {bad}/{n} {'OK' if bad == 0 else 'LỖI'}", flush=True)
    bug = dut.BUGS[0]
    trb = sim.run(sim.build(dut.NAME, dut.TOP, bug), tests, dut.NOUT)
    hit = sum(dut.check(s, t) >= 0 for s, t in zip(tests, trb))
    print(f"[{ip}] lỗi cấy {bug}: scoreboard bắt ở {hit}/{n} test", flush=True)
    r = runner.run(dut, "Proposed", 100, budget, keep_tests=False)
    c = r["curve"]
    print(f"[{ip}] Proposed seed 100, ngân sách {budget}: phủ {int(c[-1, 1])}/{r['reach']} bin reachable "
          f"sau {int(c[-1, 0])} chu kỳ ({time.time() - t0:.0f}s cho IP này)", flush=True)
print("TB_RESULT: PASS" if ok else "TB_RESULT: FAIL")
sys.exit(0 if ok else 1)
