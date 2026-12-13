"""Phần Python của flow testbench SV (make tb): sinh stimulus và chấm trace.

  python sim/tb_io.py gen   <ip> <số test> <seed> <stim.txt>
  python sim/tb_io.py wave  <ip> <seed> <stim.txt>        1 test ngắn cho make wave (knob chọn để thấy trạng thái góc)
  python sim/tb_io.py check <ip> <stim.txt> <trace.txt> [--verilator] [--bug BUG_n]

check chạy scoreboard (mô hình tham chiếu) và coverage plan của duts/<ip>/dut.py trên trace do
simulator SV (ModelSim/Questa/Icarus) ghi ra, rồi in một dòng "TB_RESULT: PASS" hoặc "TB_RESULT: FAIL".
--verilator: so thêm trace với harness Verilator gốc trên cùng stimulus (phải trùng từng bit).
"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import sim


def read_stim_txt(path):
    w = [l.strip() for l in open(path) if l.strip()]
    nt, i, tests = int(w[0]), 1, []
    for _ in range(nt):
        nc = int(w[i]); i += 1
        tests.append(np.array([int(x, 16) for x in w[i:i + nc]], dtype=np.uint32)); i += nc
    return tests


def gen(ip, n, seed, out):
    dut = importlib.import_module(f"duts.{ip}.dut")
    rng = np.random.default_rng(seed)
    tests = []
    for i in range(n):   # nửa đầu: knob mặc định; nửa sau: knob ngẫu nhiên để phủ rộng hơn
        k = dict(dut.DEFAULT) if i < n // 2 else {a: b[rng.integers(len(b))] for a, b in dut.KNOBS.items()}
        tests.append(dut.gen(k, rng))
    sim.write_stim_txt(out, tests)
    print(f"{ip}: {n} test, {sum(len(t) for t in tests)} chu kỳ -> {out}")


# Knob của test waveform: FIFO nạp nhanh hơn xả theo pha (thấy full, almost_full, overflow); UART phát/thu khung ở baud
# nhanh nhất; cache truy cập vùng nhỏ, bộ nhớ chậm (thấy miss, ghi về line dirty, refill).
WAVE_KNOBS = {
    "fifo": dict(p_push=0.9, p_pop=0.3, p_flush=0.0, p_clr=0.01, cfg="high", burst=1, len=400),
    "uart": dict(cfg_mode="once", div=0, par=1, fmt="s1b8", p_tx=0.05, rx_mode="frames", p_err=0.1, p_rd=0.05,
                 p_clr=0.0, len=500),
}


def wave(ip, seed, out):
    dut = importlib.import_module(f"duts.{ip}.dut")
    rng = np.random.default_rng(seed)
    k = dict(dut.DEFAULT); k.update(WAVE_KNOBS.get(ip, {}))
    t = dut.gen(k, rng)
    sim.write_stim_txt(out, [t])
    print(f"{ip}: 1 test waveform, {len(t)} chu kỳ, knob {k} -> {out}")


def check(ip, stim, trace, verilator=False, bug=None):
    dut = importlib.import_module(f"duts.{ip}.dut")
    tests = read_stim_txt(stim)
    tr = sim.read_trace_txt(trace, dut.NOUT)
    ok = len(tr) == len(tests) and all(len(t) == len(s) + 1 for s, t in zip(tests, tr))
    if not ok:
        print(f"TB_RESULT: FAIL trace có {len(tr)} test, stimulus có {len(tests)} test (simulator dừng giữa chừng?)")
        return 1
    errs = [(i, c) for i, c in enumerate(dut.check(s, t) for s, t in zip(tests, tr)) if c >= 0]
    cov = set().union(*[dut.coverage(s, t) for s, t in zip(tests, tr)]) & set(dut.BINS)
    reach = set(dut.BINS) - dut.UNREACHABLE
    print(f"{ip}{' ' + bug if bug else ''}: {len(tests)} test, {sum(map(len, tests))} chu kỳ; "
          f"coverage {len(cov & reach)}/{len(reach)} bin reachable ({len(dut.BINS)} bin, "
          f"{len(dut.UNREACHABLE)} unreachable)")
    for i, c in errs[:5]:
        print(f"  ERROR test {i}: scoreboard lệch ở chu kỳ {c}")
    same = None
    if verilator:
        vl = sim.run(sim.build(dut.NAME, dut.TOP, bug), tests, dut.NOUT)
        same = all(np.array_equal(a, b) for a, b in zip(tr, vl))
        print(f"  trace == Verilator: {same}")
    if errs or same is False:
        why = f"{len(errs)}/{len(tests)} test lệch scoreboard" if errs else "trace khác Verilator"
        print(f"TB_RESULT: FAIL {why}" + (" (đúng kỳ vọng nếu lỗi cấy được kích hoạt)" if bug and errs else ""))
        return 1
    print("TB_RESULT: PASS" + (f" (lỗi cấy {bug} không bị kích hoạt bởi bộ test này)" if bug else ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "gen" and len(a) == 5:
        gen(a[1], int(a[2]), int(a[3]), a[4])
    elif a and a[0] == "wave" and len(a) == 4:
        wave(a[1], int(a[2]), a[3])
    elif a and a[0] == "check" and len(a) >= 4:
        bug = a[a.index("--bug") + 1] if "--bug" in a and a[a.index("--bug") + 1] else None
        sys.exit(check(a[1], a[2], a[3], "--verilator" in a, bug))
    else:
        print(__doc__); sys.exit(2)
