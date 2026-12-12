"""Kiểm tra chéo môi trường UVM với luồng Python + Verilator gốc.
Với cùng stimulus (knob ngẫu nhiên), kiểm tra:
  1. trace do monitor UVM ghi == trace của harness Verilator gốc (từng bit);
  2. scoreboard SV (mô hình tham chiếu viết lại bằng SV) báo cùng chu kỳ lỗi như dut.check() Python;
  3. coverage SV (bin theo tên) == dut.coverage() Python, từng test.
  4. phần trăm covergroup SV (log [COV]) == giá trị tính từ bin theo tên (uvm/cg_expect.py), ở bản đúng.
Dùng: python uvm/crosscheck_uvm.py [số test] [ip,ip] [--bugs]
Cần: UVM_HOME, UVM_VERILATOR (Verilator >= 5.054), xem uvm/README.md.
UVM_SIM=modelsim: chạy UVM trên ModelSim/Questa (make uvm-msim-bugs), trace vẫn so với harness Verilator."""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cg_expect

args = [a for a in sys.argv[1:] if not a.startswith("--")]
n = int(args[0]) if args else 30
ips = args[1].split(",") if len(args) > 1 else ["fifo", "cache", "uart"]
with_bugs = "--bugs" in sys.argv
ok_all = True
SIMN = "ModelSim" if sim.UVM_SIM == "modelsim" else "UVM"
print(f"Simulator UVM: {sim.UVM_SIM}", flush=True)
for ip in ips:
    dut = importlib.import_module(f"duts.{ip}.dut")
    rng = np.random.default_rng(11)
    tests = []
    for i in range(n):   # nửa đầu: knob mặc định; nửa sau: knob ngẫu nhiên để phủ rộng hơn
        k = dict(dut.DEFAULT) if i < n // 2 else {a: b[rng.integers(len(b))] for a, b in dut.KNOBS.items()}
        tests.append(dut.gen(k, rng))
    variants = [None] + (dut.BUGS if with_bugs else [])
    for bug in variants:
        t0 = time.time()
        tr, sb, cov, log = sim.run_uvm(ip, tests, dut.NOUT, bug=bug, full=True)
        t_uvm = time.time() - t0
        vl = sim.run(sim.build(dut.NAME, dut.TOP, bug), tests, dut.NOUT)
        same_tr = len(tr) == len(vl) and all(np.array_equal(a, b) for a, b in zip(tr, vl))
        py_sb = [dut.check(s, t) for s, t in zip(tests, vl)]
        py_cov = [dut.coverage(s, t) for s, t in zip(tests, vl)]
        same_sb = sb == py_sb
        diff_cov = [(i, a ^ b) for i, (a, b) in enumerate(zip(cov, py_cov)) if a != b]
        same_cov = len(cov) == len(py_cov) and not diff_cov
        ok_all &= same_tr and same_sb and same_cov
        tot = set().union(*cov) if cov else set()
        print(f"{ip:5s} {bug or 'golden':7s}: trace {SIMN}==Verilator {same_tr}; scoreboard SV==Python {same_sb} "
              f"(lỗi {sum(x >= 0 for x in sb)}/{n}); coverage SV==Python {same_cov} "
              f"({len(tot)}/{len(dut.BINS)} bin); {t_uvm:.1f}s", flush=True)
        if not same_sb:
            print("   SB lệch:", [(i, a, b) for i, (a, b) in enumerate(zip(sb, py_sb)) if a != b][:5])
        if diff_cov:
            print("   COV lệch:", diff_cov[:3])
        if bug is None:
            for l in log.splitlines():
                if "UVM_INFO" in l and ("[COV]" in l or "[SB]" in l): print("   " + l.split("] ", 1)[-1].strip())
            cg_ok, cg_sv, cg_py = cg_expect.compare(ip, log, tot)
            if cg_ok is None:
                print("   % covergroup: không kiểm (không có dòng covergroup trong log, hoặc IP chưa có bảng tính)")
            else:
                print(f"   % covergroup SV == tính từ bin Python: {cg_ok}  (SV {cg_sv}, Python {cg_py})")
                ok_all &= cg_ok
print("TẤT CẢ TRÙNG KHỚP" if ok_all else "CÓ KHÁC BIỆT")
sys.exit(0 if ok_all else 1)
