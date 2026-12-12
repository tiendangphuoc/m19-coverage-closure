"""Chạy vòng lặp đóng coverage (thuật toán chọn mục tiêu + bandit trong Python) với môi trường UVM
làm simulator: mỗi batch stimulus được áp qua m19_file_seq, coverage lấy từ coverage collector SV.
So sánh với cùng seed chạy trên luồng Verilator gốc (coverage tính bằng Python).
Dùng: python uvm/run_closure_uvm.py <ip> <phương pháp> <seed> <ngân sách chu kỳ>
UVM_SIM=modelsim: môi trường UVM chạy trên ModelSim/Questa (make uvm-msim-closure)."""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner, sim

ip, method, seed, budget = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
dut = importlib.import_module(f"duts.{ip}.dut")
res = {}
for be in ("uvm", "verilator"):
    runner.BACKEND = be
    t0 = time.time()
    r = runner.run(dut, method, seed, budget, keep_tests=False)
    c = r["curve"]
    i100 = np.nonzero(c[:, 1] >= r["reach"])[0]
    res[be] = r
    lab = ("uvm-" + sim.UVM_SIM) if be == "uvm" else be
    print(f"{ip} {method} seed {seed} [{lab:14s}] phủ {c[-1, 1]}/{r['reach']} bin reachable, "
          f"{'đạt 100% tại ' + str(int(c[i100[0], 0])) + ' chu kỳ' if len(i100) else 'chưa đạt 100%'}, "
          f"{int(c[-1, 0])} chu kỳ, {len(c)} test, {time.time() - t0:.1f}s (mô phỏng {r['t_sim']:.1f}s)", flush=True)
a, b = res["uvm"]["curve"][:, :2], res["verilator"]["curve"][:, :2]
same = a.shape == b.shape and np.array_equal(a, b)
print(f"Đường coverage UVM ({sim.UVM_SIM}) == Verilator gốc (cùng seed): {same}")
print("UVM_RESULT: PASS" if same else "UVM_RESULT: FAIL đường coverage khác luồng gốc")
sys.exit(0 if same else 1)
