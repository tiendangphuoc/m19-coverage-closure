"""Mô phỏng khung FPGA bằng Verilator: hit tích lũy trên thanh ghi phải trùng dut.coverage() tính từ đúng stimulus đó trên DUT gốc,
cả ở chế độ sinh ngẫu nhiên lẫn chế độ phát từ RAM. Dùng: python fpga/check_fpga.py [số test]"""
import os, sys, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R)
from core import sim
from hybrid import engine
from duts.axi_cdma import dut
B = os.path.join(R, "build", "fpga"); os.makedirs(B, exist_ok=True); d = engine.build("axi_cdma"); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
open(B + "/m.cpp", "w").write('''#include "Vhycov_fpga_axi_cdma.h"
#include <cstdio>
#include <vector>
int main() { auto* t = new Vhycov_fpga_axi_cdma; uint32_t a[9], n; auto ck = [&]() { t->clk = 1; t->eval(); t->clk = 0; t->eval(); };
  auto w = [&](int ad, uint32_t v) { t->wr = 1; t->adr = ad; t->wdata = v; t->eval(); ck(); t->wr = 0; }; t->clk = 0; t->rst_n = 0; t->eval(); ck(); ck(); t->rst_n = 1;
  while (fread(a, 4, 9, stdin) == 9) { n = a[8]; std::vector<uint32_t> r(n), v; if (n && fread(r.data(), 4, n, stdin) != n) return 1;
    w(9, 0); w(7, 0); for (auto x : r) w(8, x); for (int i = 1; i <= 6; i++) w(i, a[i]); w(0, a[0]);
    do { t->eval(); if (t->dbg_run) v.push_back(t->dbg_v); ck(); t->adr = 0; t->eval(); } while (t->rdata);
    uint32_t h[4] = {(uint32_t)v.size()}; for (int i = 0; i < 3; i++) { t->adr = 8 + i; t->eval(); h[i + 1] = t->rdata; }
    fwrite(h, 4, 4, stdout); fwrite(v.data(), 4, v.size(), stdout); fflush(stdout); } }''')
D = os.path.join(R, "duts/axi_cdma"); src = [R + "/fpga/hycov_fpga_axi_cdma.v", d + "/fm_axi_cdma.v", D + "/axi_cdma.v", D + "/axi_cdma_top.v"]
r = subprocess.run(["verilator", "--cc", "--exe", "--build", "-O3", "-Wno-fatal", "-Wno-lint", "-Wno-style", "--top-module", "hycov_fpga_axi_cdma", "-Mdir", B + "/obj",
                    B + "/m.cpp"] + src, capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-3000:])
p = subprocess.Popen([B + "/obj/Vhycov_fpga_axi_cdma"], stdin=subprocess.PIPE, stdout=subprocess.PIPE); exe = sim.build("axi_cdma", dut.TOP)
rng = np.random.default_rng(5); bad = 0; tot = {"rand": set(), "ram": set()}; ramok = 0; cyc = 0
P = lambda q: min(255, int(round(q * 256)))
for i in range(N):
    ram = i % 4 == 3; k = {a: v[rng.integers(len(v))] for a, v in dut.KNOBS.items()}
    if ram: st = dut.gen(k, rng)[:2000]; a = [3, 1, len(st), 0, 0, 0, 0, 0, len(st)]
    else:
        st = np.zeros(0, np.uint32); th = [P(k[x]) for x in ("p_desc", "p_ar", "p_r", "p_aw", "p_w", "p_b", "p_err")] + [P(k["p_err"] / 2)]
        m, o = {"rand": (255, 0), "short": (15, 0), "mid": (127, 16), "long": (127, 128)}[k["size"]]
        md = (k["src"] == "rand") | ((k["src"] == "high") << 1) | ((k["dst"] == "rand") << 2) | ((k["dst"] == "high") << 3) | ((k["align"] == "word") << 4) | (m << 5) | (o << 13)
        T = sum(x << (8 * j) for j, x in enumerate(th)); a = [1, int(rng.integers(1, 1 << 32)), k["len"], T & 0xffffffff, T >> 32, 0, md, 0, 0]
    p.stdin.write(np.array(a, np.uint32).tobytes() + st.astype(np.uint32).tobytes()); p.stdin.flush()
    h = np.frombuffer(p.stdout.read(16), np.uint32); v = np.frombuffer(p.stdout.read(4 * int(h[0])), np.uint32); cyc += len(v)
    if ram: ramok += np.array_equal(v, st)
    hw = {b for j, b in enumerate(dut.BINS) if (int(h[1 + j // 32]) >> (j % 32)) & 1}; sw = dut.coverage(v, sim.run(exe, [v], dut.NOUT)[0]) & set(dut.BINS)
    bad += hw != sw; tot["ram" if ram else "rand"] |= hw
    if hw != sw and bad < 4: print(i, ram, hw ^ sw)
print(f"{N} test, {cyc} chu kỳ: {N - bad}/{N} trùng coverage phần mềm; RAM phát đúng {ramok}/{N // 4}; bộ sinh trên mạch phủ {len(tot['rand'])}/{len(dut.BINS)} bin")
