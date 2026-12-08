"""Chạy vòng lặp đóng coverage của một phương pháp trên simulator chọn trước (make closure).
Dùng: SIM_BACKEND=verilator|icarus|modelsim|uvm python sim/closure.py <ip> <phương pháp> <seed> <ngân sách>"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner

ip, method, seed, budget = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
dut = importlib.import_module(f"duts.{ip}.dut")
t0 = time.time()
r = runner.run(dut, method, seed, budget, keep_tests=False)
c = r["curve"]
i100 = np.nonzero(c[:, 1] >= r["reach"])[0]
print(f"{ip} {method} seed {seed} [{runner.BACKEND}]: phủ {int(c[-1, 1])}/{r['reach']} bin reachable, "
      + (f"đạt 100% tại chu kỳ {int(c[i100[0], 0])}" if len(i100) else "chưa đạt 100%")
      + f"; {int(c[-1, 0])} chu kỳ, {len(c)} test, {time.time() - t0:.1f}s (mô phỏng {r['t_sim']:.1f}s)")
if r["missing"]:
    print("  bin còn thiếu:", " ".join(r["missing"][:20]) + (" ..." if len(r["missing"]) > 20 else ""))
print("TB_RESULT: PASS" if len(i100) else "TB_RESULT: FAIL chưa đóng hết coverage trong ngân sách")
