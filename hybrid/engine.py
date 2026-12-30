"""Dựng mô hình formal (AIG) và bản mô phỏng có đọc trạng thái cho fm_<ip>; gọi BMC từ một trạng thái cụ thể."""
import os, re, subprocess, ctypes, importlib, sys, fcntl
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from core import sim
from hybrid import monitors
BUILD = os.path.join(ROOT, "build", "hybrid")
# HOLD: trường cấu hình giữ nguyên trong cả đoạn hậu tố (tay lái cấu hình đổi liên tục làm bộ đếm thành ký hiệu, khó giải)
HOLD = {"fifo": 0, "cache": 0, "uart": 0, "uart_oss": 0x7800, "axi_cdma": 0}


def _sh(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, **k)
    if r.returncode: raise RuntimeError(" ".join(map(str, cmd))[:300] + "\n" + r.stdout[-3000:] + r.stderr[-3000:])
    return r


def build(ip):
    d = os.path.join(BUILD, ip); os.makedirs(d, exist_ok=True); done = os.path.join(d, "ok")
    with open(os.path.join(BUILD, ip + ".lock"), "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        so = os.path.join(BUILD, "libbmc.so"); src = os.path.join(ROOT, "hybrid", "bmc.cpp")
        with open(os.path.join(BUILD, "so.lock"), "w") as l2:
            fcntl.flock(l2, fcntl.LOCK_EX)
            if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
                _sh(["g++", "-O2", "-shared", "-fPIC", "-o", so, src, "-lcadical"])
        if os.path.exists(done) and os.path.getmtime(done) > os.path.getmtime(monitors.__file__): return d
        dut = importlib.import_module(f"duts.{ip}.dut"); top = f"fm_{ip}"
        vf = os.path.join(d, top + ".v"); open(vf, "w").write(monitors.verilog(ip, dut.BINS))
        dd = os.path.join(ROOT, "duts", ip); srcs = sorted(os.path.join(dd, f) for f in os.listdir(dd) if f.endswith(".v"))
        # mô hình formal dùng reset đồng bộ: async2sync tách thanh ghi reset bất đồng bộ thành dây không tên, mất ánh xạ
        # latch -> thanh ghi. Từ sau reset (rst_n = 1) hai mô hình có cùng hàm chuyển trạng thái.
        fs = []
        for f in srcs:
            g = os.path.join(d, "syn_" + os.path.basename(f)); fs.append(g)
            open(g, "w").write(re.sub(r"\s+or\s+negedge\s+rst_n", "", open(f).read()))
        _sh(["yosys", "-q", "-p", f"read_verilog -sv {' '.join(fs)} {vf}; prep -top {top}; flatten; memory_map; opt -full; async2sync; "
             "dffunmap; setundef -undriven -zero; techmap; opt; dffunmap; abc -g AND -fast; opt_clean; "
             f"write_aiger -map {d}/m.map {d}/m.aig"])
        # latch i -> (tên thanh ghi, bit)
        lat = {}
        for ln in open(f"{d}/m.map"):
            p = ln.split()
            if p[0] in ("latch", "invlatch"): lat.setdefault(int(p[1]), (p[3], int(p[2]), p[0] == "invlatch"))
        names = sorted({n for n, _, _ in lat.values()})
        cexp = lambda n: "r->" + top + "__DOT__" + re.sub(r"\.", "__DOT__", n)
        rd = "\n".join(f"  o[{i}] = (uint32_t)({cexp(n)});" for i, n in enumerate(names))
        open(f"{d}/state.h", "w").write(f"#define NST {len(names)}\n#define NHIT {len(dut.BINS)}\nstatic void dump(V{top}* d, uint32_t* o) {{ auto* r = d->rootp;\n{rd}\n}}\n")
        cpp = f'''#include "V{top}.h"
#include "V{top}___024root.h"
#include <cstdio>
#include <vector>
#include "state.h"
// vào: n, n word stimulus; ra: trạng thái sau n chu kỳ (NST word) rồi hit tích lũy (NHIT word)
int main() {{ auto* d = new V{top}; uint32_t n; std::vector<uint32_t> in;
  while (fread(&n, 4, 1, stdin) == 1) {{ in.resize(n); if (n && fread(in.data(), 4, n, stdin) != n) return 1;
    std::vector<uint32_t> o(NST), h(NHIT, 0); d->v = 0; d->clk = 0; d->rst_n = 0; d->eval();
    auto acc = [&]() {{ const uint32_t* w = (const uint32_t*)&d->hit; for (int i = 0; i < NHIT; i++) h[i] |= (w[i / 32] >> (i % 32)) & 1; }};
    for (int i = 0; i < 2; i++) {{ d->clk = 1; d->eval(); d->clk = 0; d->eval(); }}
    d->rst_n = 1; d->eval();
    for (uint32_t c = 0; c < n; c++) {{ d->v = in[c]; d->eval(); acc(); d->clk = 1; d->eval(); d->clk = 0; d->eval(); }}
    dump(d, o.data()); d->v = 0; d->eval(); acc();
    fwrite(o.data(), 4, NST, stdout); fwrite(h.data(), 4, NHIT, stdout); fflush(stdout); }} }}
'''
        open(f"{d}/main.cpp", "w").write(cpp)
        _sh(["verilator", "--cc", "--exe", "--build", "-O3", "--public-flat-rw", "-Wno-fatal", "-Wno-lint", "-Wno-style", "--top-module", top,
             "-Mdir", f"{d}/obj", "-CFLAGS", f"-O2 -I{d}", f"{d}/main.cpp", vf] + srcs)
        open(done, "w").write("ok")
    return d


class Engine:
    def __init__(self, ip):
        self.ip = ip; self.d = build(ip); top = f"fm_{ip}"
        self.lib = ctypes.CDLL(os.path.join(BUILD, "libbmc.so"))
        self.lib.aig_load.restype = ctypes.c_void_p
        self.lib.aig_load.argtypes = [ctypes.c_char_p]; self.g = self.lib.aig_load(f"{self.d}/m.aig".encode())
        B = ctypes.POINTER(ctypes.c_uint8)
        self.lib.bmc.argtypes = [ctypes.c_void_p, B, ctypes.c_int, ctypes.c_int, B, B, ctypes.c_int, B, ctypes.POINTER(ctypes.c_int64)]
        inf = (ctypes.c_int * 4)(); self.lib.aig_info.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        self.lib.aig_info(self.g, inf); self.nI, self.nL, self.nO, self.nA = inf
        lat, inp, out = {}, {}, {}
        for ln in open(f"{self.d}/m.map"):
            p = ln.split()
            if p[0] in ("latch", "invlatch"): lat.setdefault(int(p[1]), (p[3], int(p[2]), p[0] == "invlatch"))
            elif p[0] == "input": inp[int(p[1])] = (p[3], int(p[2]))
            elif p[0] == "output" and p[3] == "hit": out[int(p[2])] = int(p[1])
        names = sorted({n for n, _, _ in lat.values()}); ix = {n: i for i, n in enumerate(names)}
        self.nst = len(names)
        self.lw = np.array([ix[lat[i][0]] for i in range(self.nL)]); self.lb = np.array([lat[i][1] for i in range(self.nL)])
        self.li = np.array([lat[i][2] for i in range(self.nL)], dtype=np.uint8)
        self.inp, self.out = inp, out
        self.nb = max(out) + 1
        self.p = subprocess.Popen([f"{self.d}/obj/V{top}"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.nsim = 0

    def replay(self, stim):
        """Mô phỏng lại một tiền tố; trả về (bit trạng thái theo thứ tự latch, vector hit của monitor)."""
        s = np.asarray(stim, np.uint32)
        self.p.stdin.write(np.uint32(len(s)).tobytes() + s.tobytes()); self.p.stdin.flush(); self.nsim += len(s)
        w = np.frombuffer(self.p.stdout.read(4 * (self.nst + self.nb)), np.uint32)
        return (((w[self.lw] >> self.lb) & 1).astype(np.uint8) ^ self.li), w[self.nst:]

    def bmc(self, state, target, K, climit, fill, hold_val=None):
        """fill: K word stimulus nền, dùng cho input không nằm trong công thức. hold_val: giá trị cố định cho các trường HOLD."""
        fix = np.full((K, self.nI), 2, np.uint8); hold = np.zeros(self.nI, np.uint8); hm = HOLD[self.ip]
        for i, (n, b) in self.inp.items():
            if n == "rst_n": fix[:, i] = 1
            elif n != "v": fix[:, i] = 0
            elif (hm >> b) & 1:
                if hold_val is None: hold[i] = 1
                else: fix[:, i] = (int(hold_val) >> b) & 1
        win = np.full((K, self.nI), 2, np.uint8); st = (ctypes.c_int64 * 3)()
        P = lambda a: np.ascontiguousarray(a).ctypes.data_as(ctypes.POINTER(ctypes.c_uint8))
        state = np.ascontiguousarray(state)
        r = self.lib.bmc(self.g, P(state), self.out[target], K, P(fix), P(hold), climit, P(win), st)
        self.last = tuple(st)
        if r <= 0: return r, None
        o = np.array(fill[:r], np.uint32).copy()
        for i, (n, b) in self.inp.items():
            if n != "v": continue
            w = win[:r, i]; m = np.uint32(1 << b); x = w < 2
            o[x] = (o[x] & ~m) | (w[x].astype(np.uint32) * m)
        return r, o
