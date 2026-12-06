"""Kiểm tra chéo: cùng stimulus, trace của testbench SV (Icarus/ModelSim) phải trùng khớp từng bit với
Verilator; đồng thời chạy scoreboard + coverage Python trên trace SV.
Dùng: python tb/crosscheck.py [icarus|modelsim] [số test]"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim
simulator = sys.argv[1] if len(sys.argv) > 1 else "icarus"
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
for ip in ["fifo", "cache", "uart"]:
    dut = importlib.import_module(f"duts.{ip}.dut")
    rng = np.random.default_rng(7)
    tests = [dut.gen(dut.DEFAULT, rng) for _ in range(n)]
    sv = sim.run_text(ip, tests, dut.NOUT, simulator)
    vl = sim.run(sim.build(dut.NAME, dut.TOP), tests, dut.NOUT)
    same = all(np.array_equal(a, b) for a, b in zip(sv, vl))
    bad = sum(dut.check(s, t) >= 0 for s, t in zip(tests, sv))
    cov = set().union(*[dut.coverage(s, t) for s, t in zip(tests, sv)])
    print(f"{ip}: trace {simulator} == verilator: {same}; scoreboard lỗi: {bad}/{n}; coverage {len(cov)}/{len(dut.BINS)}")
    # mutant: trace SV của từng lỗi cấy cũng phải trùng Verilator
    ok = 0
    for b in dut.BUGS:
        svb = sim.run_text(ip, tests, dut.NOUT, simulator, bug=b)
        vlb = sim.run(sim.build(dut.NAME, dut.TOP, b), tests, dut.NOUT)
        ok += all(np.array_equal(a, c) for a, c in zip(svb, vlb))
    print(f"   mutant: {ok}/{len(dut.BUGS)} lỗi cấy cho trace trùng Verilator")
