"""Dựng làn tăng tốc (Verilator .so) và mô hình AIG cho bộ giải, từ cùng một RTL. Dùng: eng = Accel()"""
import os, sys, subprocess, ctypes, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R)
from accel import gen
A = os.path.join(R, "accel"); B = os.path.join(R, "build", "accel"); N = len(gen.BINS); NC = len(gen.COV); COV = set(gen.COV); W = (N + 31) // 32; IX = {n: i for i, n in enumerate(gen.BINS)}
def sh(c): 
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(c)[:200] + "\n" + (r.stdout + r.stderr)[-1500:])
    return r.stdout
def build():
    import fcntl; os.makedirs(B, exist_ok=True); lk = open(B + '/lock', 'w'); fcntl.flock(lk, fcntl.LOCK_EX)
    os.makedirs(B, exist_ok=True); sh([sys.executable, A + "/gen.py"]); V = [A + "/hyaccel_lane.v", A + "/pico_mon.v", A + "/pico_core.v"]; ok = B + "/ok"
    dep = V + [A + "/drv.cpp", A + "/sat.cpp"]; key = "".join(open(f).read() for f in dep)
    if os.path.exists(ok) and open(ok).read() == key: return
    sh(["verilator", "--cc", "--build", "-O3", "--x-assign", "fast", "--x-initial", "fast", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-Wno-WIDTH", "-Wno-TIMESCALEMOD", "--noassert", "--top-module", "hyaccel_lane", "-Mdir", B + "/obj", "-CFLAGS", "-O3 -march=native -fPIC"] + V)
    vr = [l.split("=")[1].strip() for l in sh(["verilator", "-V"]).splitlines() if "VERILATOR_ROOT" in l and "=" in l and l.split("=")[1].strip()][0]
    sh(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", B + "/libaccel.so", A + "/drv.cpp", f"-I{B}/obj", f"-I{vr}/include", f"-I{vr}/include/vltstd", B + "/obj/Vhyaccel_lane__ALL.a", vr + "/include/verilated.cpp", vr + "/include/verilated_threads.cpp", "-lpthread"])
    sh(["yosys", "-q", "-p", f"read_verilog -sv {V[2]} {V[1]}; prep -top pico_mon; flatten; memory_map; opt -full; dffunmap; setundef -undriven -zero; setundef -zero; techmap; opt; dffunmap; abc -g AND -fast; opt_clean; write_aiger -map {B}/m.map {B}/m.aig"])
    sh(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", B + "/libsat.so", A + "/sat.cpp", "-lcadical"]); open(ok, "w").write(key)

P = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t))
class Accel:
    def __init__(s):
        build(); s.l = ctypes.CDLL(B + "/libaccel.so"); s.l.mk.restype = ctypes.c_void_p; s.l.go.restype = ctypes.c_int64; s.h = ctypes.c_void_p(s.l.mk())
    def clear(s, bins=None):
        m = np.zeros(W, np.uint32)
        for i in (range(N) if bins is None else [IX[b] for b in bins]): m[i // 32] |= np.uint32(1 << (i % 32))
        s.l.clr(s.h, P(m, ctypes.c_uint32), W)
    def load(s, v): v = np.asarray(v, np.uint64); s.l.ram(s.h, P(v, ctypes.c_uint64), len(v))
    def steer(s, ops):
        """nạp bảng trọng số: một nửa là lw (nạp dữ liệu tự do), phần còn lại chia đều cho các lệnh cần"""
        ops = list(ops) or ["addi"]; t = np.array([gen.SEL.index("lw") if i % 2 else gen.SEL.index(ops[(i // 2) % len(ops)]) for i in range(64)], np.uint8); s.l.tab(s.h, P(t, ctypes.c_uint8))
    def run(s, ep, nep, uniform=0, plen=0, cap=False, caph=False, prov=False):
        """Trả về (chu kỳ, log) với log = [(bin, phiên, chu kỳ trong phiên)]; cap: kèm v (và hit) từng chu kỳ."""
        lg = np.zeros((1024, 26), np.uint64); n = ctypes.c_int(); k = ctypes.c_int(); cv = np.zeros(nep * 1024 if cap else 1, np.uint64); cp = np.zeros(nep * 1024 if prov else 1, np.uint64); ch = np.zeros((nep * 1024, W), np.uint32) if caph else None
        c = s.l.go(s.h, ctypes.c_uint64(ep), ctypes.c_uint32(nep), int(uniform), plen, ctypes.byref(n), P(lg, ctypes.c_uint64), W, P(cv, ctypes.c_uint64) if cap else None, P(ch, ctypes.c_uint32) if caph else None, ctypes.byref(k), P(cp, ctypes.c_uint64) if prov else None)
        out = []
        for q in lg[:n.value]:
            b = np.frombuffer(q[2:].tobytes(), np.uint32); out += [(gen.BINS[i], int(q[0]), int(q[1])) for i in range(N) if (b[i // 32] >> (i % 32)) & 1]
        return (c, out) + ((cv[:k.value],) if cap else ()) + ((ch[:k.value],) if caph else ()) + ((cp[:k.value],) if prov else ())
