"""Chấm kết quả UVM chạy trên ModelSim/Questa (uvm/run_uvm.do) bằng luồng Python.

  python uvm/check_uvm_out.py <ip> <thư mục out> [--verilator] [--bug BUG_n] [--log <log mô phỏng>]

Thư mục out chứa stim.txt (Python sinh), trace.txt, sb.txt, cov.txt (UVM ghi). Kiểm 3 điều, giống crosscheck_uvm.py:
  1. scoreboard SV (sb.txt) báo cùng chu kỳ lỗi với dut.check() của Python trên cùng trace;
  2. bin theo tên của coverage SV (cov.txt) trùng dut.coverage() của Python, từng test;
  3. (--verilator) trace của ModelSim trùng từng bit với Verilator trên cùng stimulus.
  4. (--log) phần trăm covergroup SV in trong log == giá trị tính từ bin theo tên (uvm/cg_expect.py).
In một dòng "UVM_RESULT: PASS" hoặc "UVM_RESULT: FAIL ..." ở cuối."""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cg_expect


def read_stim_txt(path):
    w = [l.strip() for l in open(path) if l.strip()]
    nt, i, tests = int(w[0]), 1, []
    for _ in range(nt):
        nc = int(w[i]); i += 1
        tests.append(np.array([int(x, 16) for x in w[i:i + nc]], dtype=np.uint32)); i += nc
    return tests


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bug = sys.argv[sys.argv.index("--bug") + 1] if "--bug" in sys.argv else None
    logf = sys.argv[sys.argv.index("--log") + 1] if "--log" in sys.argv else None
    for x in (bug, logf):
        if x in args: args.remove(x)
    ip, out = args[0], args[1]
    dut = importlib.import_module(f"duts.{ip}.dut")
    p = lambda f: os.path.join(out, f)
    for f in ("stim.txt", "trace.txt", "sb.txt", "cov.txt"):
        if not os.path.exists(p(f)):
            print(f"UVM_RESULT: FAIL thiếu {p(f)} (ModelSim chưa chạy xong? xem sim/log/)"); return 1
    tests = read_stim_txt(p("stim.txt"))
    tr = sim.read_trace_txt(p("trace.txt"), dut.NOUT)
    sb = [int(l.split()[1]) for l in open(p("sb.txt")) if l.strip()]
    cov = [set(l.split()[1:]) for l in open(p("cov.txt")) if l.strip()]
    n = len(tests)
    if not (len(tr) == len(sb) == len(cov) == n) or any(len(t) != len(s) + 1 for s, t in zip(tests, tr)):
        print(f"UVM_RESULT: FAIL số test không khớp: stim {n}, trace {len(tr)}, sb {len(sb)}, cov {len(cov)}")
        return 1
    py_sb = [dut.check(s, t) for s, t in zip(tests, tr)]
    py_cov = [dut.coverage(s, t) for s, t in zip(tests, tr)]
    same_sb = sb == py_sb
    diff_cov = [(i, sorted(a ^ b)) for i, (a, b) in enumerate(zip(cov, py_cov)) if a != b]
    tot = set().union(*cov) & set(dut.BINS)
    reach = set(dut.BINS) - dut.UNREACHABLE
    print(f"{ip}{' ' + bug if bug else ''}: {n} test, {sum(map(len, tests))} chu kỳ")
    print(f"  1. scoreboard SV == Python: {same_sb}  (SV báo {sum(x >= 0 for x in sb)}/{n} test lệch mô hình)")
    print(f"  2. coverage SV == Python:   {not diff_cov}  ({len(tot & reach)}/{len(reach)} bin reachable)")
    if not same_sb:
        print("     lệch (test, SV, Python):", [(i, a, b) for i, (a, b) in enumerate(zip(sb, py_sb)) if a != b][:5])
    if diff_cov:
        print("     lệch (test, bin chỉ có ở một bên):", diff_cov[:3])
    same_tr = None
    if "--verilator" in sys.argv:
        vl = sim.run(sim.build(dut.NAME, dut.TOP, bug), tests, dut.NOUT)
        same_tr = all(np.array_equal(a, b) for a, b in zip(tr, vl))
        print(f"  3. trace ModelSim == Verilator: {same_tr}")
    cg_ok = None
    if logf:
        log = open(logf, errors="replace").read() if os.path.exists(logf) else ""
        cg_ok, cg_sv, cg_py = cg_expect.compare(ip, log, set().union(*cov))
        if cg_ok is None:
            print("  4. % covergroup: không kiểm (log không có dòng covergroup, ví dụ chạy nocg)")
        else:
            print(f"  4. % covergroup SV == tính từ bin Python: {cg_ok}  (SV {cg_sv}, Python {cg_py})")
    ok = same_sb and not diff_cov and same_tr is not False and cg_ok is not False
    if ok:
        note = f" (scoreboard bắt lỗi cấy ở {sum(x >= 0 for x in sb)} test)" if bug and any(x >= 0 for x in sb) else ""
        print("UVM_RESULT: PASS" + note)
    else:
        print("UVM_RESULT: FAIL UVM trên ModelSim khác luồng Python, gửi lại sim/log/ để xem")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
