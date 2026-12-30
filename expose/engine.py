"""Miter golden/mutant cho từng IP: N mutant sinh bằng yosys `mutate`, chọn bằng tín hiệu mutsel. Dùng chung bộ giải BMC của hybrid/."""
import os, re, sys, ctypes, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from hybrid.engine import HOLD, _sh
from hybrid import engine as HE
B = os.path.join(ROOT, "build", "expose")
# cổng nối và biểu thức "output quan sát được" (dữ liệu chỉ tính khi valid; bỏ tín hiệu debug)
IP = {
 "cache": ("cache_top", ".req(v[0]),.we(v[1]),.addr(v[9:2]),.wdata(v[17:10]),.mem_ack(v[18]),.flush(v[19]),.inv(v[20]),.mem_rdata(8'd0)",
           dict(ready=1, rdata=8, mem_req=1, mem_we=1, mem_addr=8, mem_wdata=8), "{ready, rdata & {8{ready & ~v[1]}}, mem_req, mem_we & mem_req, mem_addr & {8{mem_req}}, mem_wdata & {8{mem_req & mem_we}}}"),
 "uart_oss": ("uart_oss_top", ".s_req(v[0]),.s_data(v[8:1]),.m_tready(v[9]),.rxd_in(v[10]),.loop(v[11]),.pre(v[14:12])",
           dict(txd=1, tx_busy=1, rx_busy=1, s_tready=1, m_tvalid=1, m_tdata=8, ovr=1, ferr=1), "{txd, tx_busy, rx_busy, s_tready, m_tvalid, m_tdata & {8{m_tvalid}}, ovr, ferr}"),
 "fifo": ("fifo", ".push(v[0]),.pop(v[1]),.flush(v[2]),.clr_err(v[3]),.din(v[11:4]),.cfg_af(v[16:12]),.cfg_ae(v[21:17])",
           dict(dout=8, full=1, empty=1, almost_full=1, almost_empty=1, overflow=1, underflow=1, count=6), "{dout & {8{~empty}}, full, empty, almost_full, almost_empty, overflow, underflow, count}"),
}
def build(ip, N, seed):
    top, conn, outs, obs = IP[ip]; d = f"{B}/{ip}_{N}_{seed}"; os.makedirs(d, exist_ok=True)
    if os.path.exists(d + "/ok"): return d
    dd = f"{ROOT}/duts/{ip}"; fs = []
    for f in sorted(x for x in os.listdir(dd) if x.endswith(".v")):
        fs.append(f"{d}/{f}"); open(fs[-1], "w").write(re.sub(r"\s+or\s+negedge\s+rst_n", "", open(f"{dd}/{f}").read()))
    rd = f"read_verilog -sv {' '.join(fs)}; prep -top {top}; flatten; memory_map; opt -full; "
    m = 3 if ip == "cache" else 1          # cache: chỉ giữ mutant trong module cache, bỏ bộ nhớ chính của testbench
    pre = rd + f"rename {top} gold; write_rtlil {d}/gold.il; rename gold mut; "
    _sh(["yosys", "-q", "-p", pre + f"mutate -list {N * m} -seed {seed} -o {d}/all.txt"])
    L = [x for x in open(f"{d}/all.txt") if x.startswith("mutate") and (ip != "cache" or all(int(k) < 150 for k in re.findall(r"cache\.v:(\d+)", x)))]
    L = [x.replace("mutate ", f"mutate -ctrl mutsel 10 {i + 1} ", 1) for i, x in enumerate(L[:N])]; open(f"{d}/list.txt", "w").writelines(L); open(f"{d}/n", "w").write(str(len(L)))
    _sh(["yosys", "-q", "-p", pre + f"script {d}/list.txt; write_rtlil {d}/mut.il"])
    w = lambda s: "".join(f"wire [{n-1}:0] {o}; " for o, n in outs.items()) + f"{s} u(.clk(clk),.rst_n(rst_n),{'.mutsel(mutsel),' if s == 'mut' else ''}{conn},{','.join(f'.{o}({o})' for o in outs)}); assign o = {obs};"
    n = sum(outs.values())
    open(f"{d}/miter.v", "w").write(f"module wg(input clk, input rst_n, input [31:0] v, output [{n-1}:0] o); {w('gold')} endmodule\nmodule wm(input clk, input rst_n, input [31:0] v, input [9:0] mutsel, output [{n-1}:0] o); {w('mut')} endmodule\n"
        f"module fm(input clk, input rst_n, input [31:0] v, input [9:0] mutsel, output hit); wire [{n-1}:0] a, b; wg g(clk, rst_n, v, a); wm m(clk, rst_n, v, mutsel, b); assign hit = a != b; endmodule\n")
    _sh(["yosys", "-q", "-p", f"read_rtlil {d}/gold.il; read_rtlil {d}/mut.il; read_verilog -sv {d}/miter.v; hierarchy -top fm; proc; flatten; async2sync; dffunmap; setundef -undriven -zero; techmap; "
         f"opt_expr; opt_clean; dffunmap; abc -g AND -fast; opt_clean; write_aiger -map {d}/m.map {d}/m.aig"])
    open(d + "/ok", "w").write("ok"); return d
class Miter:
    def __init__(self, ip, N, seed): self._load(ip, build(ip, N, seed))
    def _load(self, ip, d):
        self.ip = ip; self.d = d; self.N = int(open(d + "/n").read()); HE.build(ip)
        self.lib = ctypes.CDLL(f"{HE.BUILD}/libbmc.so"); so = f"{B}/libaigsim.so"; src = f"{ROOT}/expose/aigsim.cpp"
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): _sh(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", so, src])
        self.sl = ctypes.CDLL(so); self.lib.aig_load.restype = ctypes.c_void_p; self.lib.aig_load.argtypes = [ctypes.c_char_p]
        self.g = ctypes.c_void_p(self.lib.aig_load(f"{d}/m.aig".encode())); inf = (ctypes.c_int * 4)(); self.lib.aig_info(self.g, inf); self.nI, self.nL, self.nO, self.nA = inf
        self.vb = np.full(self.nI, -1, np.int32); self.mb = self.vb.copy(); self.rst = -1; lat = {}
        for ln in open(f"{d}/m.map"):
            p = ln.split()
            if p[0] == "input":
                i = int(p[1])
                if p[3] == "v": self.vb[i] = int(p[2])
                elif p[3] == "mutsel": self.mb[i] = int(p[2])
                elif p[3] == "rst_n": self.rst = i
            elif p[0] in ("latch", "invlatch"): lat[(p[3], int(p[2]))] = int(p[1])
        pr = [(i, lat[("m." + k[0][2:], k[1])]) for k, i in lat.items() if k[0].startswith("g.") and ("m." + k[0][2:], k[1]) in lat]
        self.lat = lat; self.pg = np.array([a for a, _ in pr], np.int32); self.pm = np.array([b for _, b in pr], np.int32); self.ncyc = 0
    def _c(self, a): return a.ctypes.data_as(ctypes.c_void_p)
    def sim(self, stim, sel, cut=-1):
        """trả về (first, inf, ninf) theo từng mutant trong sel"""
        s = np.ascontiguousarray(stim, np.uint32); F, I, C = [], [], []
        for k in range(0, len(sel), 64):
            q = np.array(sel[k:k + 64], np.uint32); f, i, c = (np.zeros(64, np.int32) for _ in range(3)); st = np.zeros(self.nL, np.uint8)
            self.sl.aigsim(self.g, self._c(s), len(s), self._c(self.vb), self._c(self.mb), self.rst, self._c(q), len(q), 0, self._c(self.pg), self._c(self.pm), len(self.pg), self._c(f), self._c(i), self._c(c), cut, self._c(st))
            if cut >= 0: return st
            F += f[:len(q)].tolist(); I += i[:len(q)].tolist(); C += c[:len(q)].tolist()
        return np.array(F), np.array(I), np.array(C)
    def bmc(self, k, stim, K, cl, fill, hold_val):
        st = self.sim(stim, [k], cut=len(stim)); fix = np.full((K, self.nI), 2, np.uint8); hold = np.zeros(self.nI, np.uint8)
        for i in range(self.nI):
            if self.mb[i] >= 0: fix[:, i] = (k >> self.mb[i]) & 1
            elif i == self.rst: fix[:, i] = 1
            elif self.vb[i] < 0: fix[:, i] = 0
            elif (HOLD[self.ip] >> self.vb[i]) & 1: fix[:, i] = (int(hold_val) >> self.vb[i]) & 1
        win = np.full((K, self.nI), 2, np.uint8); x = (ctypes.c_int64 * 3)()
        r = self.lib.bmc(self.g, self._c(st), 0, K, self._c(fix), self._c(hold), cl, self._c(win), x)
        if r <= 0: return r, None
        o = np.array(fill[:r], np.uint32).copy()
        for i in range(self.nI):
            if self.vb[i] < 0: continue
            m = np.uint32(1 << self.vb[i]); w = win[:r, i]; y = w < 2; o[y] = (o[y] & ~m) | (w[y].astype(np.uint32) * m)
        return r, o

class Rare(Miter):
    """Mutant kích hoạt hiếm: thay đổi chỉ bật khi hai thanh ghi (hoặc nhóm bit) cùng nhận một cặp giá trị; từng giá trị đã gặp trong
    mô phỏng mẫu nhưng CẶP thì chưa. conds: [(tên, lsb, rộng, giá trị) x2, chỉ số hiệu ứng trong list.txt]"""
    def __init__(self, ip, N, seed, corpus):
        base = Miter(ip, 150, 1); d = f"{B}/{ip}_rare{N}_{seed}"
        if not os.path.exists(d + "/ok"):
            os.makedirs(d, exist_ok=True); rng = np.random.default_rng([seed, 5]); reg = {}
            for (n, b), i in base.lat.items():
                if n.startswith("g.u.") and "[" not in n and "auto$" not in n and not n.startswith("g.u.i") and not n.endswith("mem"): reg.setdefault(n[4:], {})[b] = i
            ix = [i for r in reg.values() for i in r.values()]; pos = {i: j for j, i in enumerate(ix)}; X = []
            killed = set(range(1, base.N + 1)); eff = []
            for t in corpus:
                s = np.ascontiguousarray(t, np.uint32); o = np.zeros((len(s), len(ix)), np.uint8); l = np.array(ix, np.int32)
                base.sl.aigtrace(base.g, base._c(s), len(s), base._c(base.vb), base.rst, base._c(l), len(l), base._c(o)); X.append(o)
                f, _, _ = base.sim(t, list(range(1, base.N + 1))); eff += [k for k, a in enumerate(f, 1) if a >= 0]
            X = np.concatenate(X); eff = sorted(set(eff)); F = []
            for n, r in reg.items():
                bs = sorted(r); w = len(bs)
                for lo in range(0, w, 4):
                    q = bs[lo:lo + 4]
                    if q[-1] - q[0] != len(q) - 1: continue
                    F.append((n, q[0], len(q), sum(X[:, pos[r[b]]].astype(int) << j for j, b in enumerate(q))))
            C = []; tries = 0
            while len(C) < N and tries < 200000:
                tries += 1; a, b = rng.choice(len(F), 2, replace=False); a, b = F[a], F[b]
                if a[0] == b[0]: continue
                va, vb = rng.choice(np.unique(a[3])), rng.choice(np.unique(b[3]))
                if np.any((a[3] == va) & (b[3] == vb)): continue
                C.append((a[0], a[1], a[2], int(va), b[0], b[1], b[2], int(vb), int(rng.choice(eff))))
            top, conn, outs, obs = IP[ip]; regs = sorted({c[0] for c in C} | {c[4] for c in C}); wd = {r: max(reg[r]) + 1 for r in regs}; n = sum(outs.values())
            w = lambda s, x: "".join(f"wire [{m-1}:0] {o}; " for o, m in outs.items()) + f"{s} u(.clk(clk),.rst_n(rst_n),{x}{conn},{','.join(f'.{o}({o})' for o in outs)}); assign o = {obs};"
            sp = ",".join(f".\\{r} (s{i})" for i, r in enumerate(regs)) + ","; pd = ", ".join(f"output [{wd[r]-1}:0] s{i}" for i, r in enumerate(regs)); ix_ = {r: i for i, r in enumerate(regs)}
            cs = "\n".join(f"10'd{k}: e = (s{ix_[c[0]]}[{c[1]}+:{c[2]}] == {c[2]}'d{c[3]} && s{ix_[c[4]]}[{c[5]}+:{c[6]}] == {c[6]}'d{c[7]}) ? 10'd{c[8]} : 10'd0;" for k, c in enumerate(C, 1))
            open(f"{d}/miter.v", "w").write(f"module wg(input clk, input rst_n, input [31:0] v, output [{n-1}:0] o, {pd}); {w('gold', sp)} endmodule\nmodule wm(input clk, input rst_n, input [31:0] v, input [9:0] mutsel, output [{n-1}:0] o); {w('mut', '.mutsel(mutsel),')} endmodule\n"
              f"module fm(input clk, input rst_n, input [31:0] v, input [9:0] mutsel, output hit); wire [{n-1}:0] a, b; " + " ".join(f"wire [{wd[r]-1}:0] s{i};" for i, r in enumerate(regs)) + f" reg [9:0] e; always @* case (mutsel)\n{cs}\ndefault: e = 0; endcase\n wg g(clk, rst_n, v, a, {', '.join(f's{i}' for i in range(len(regs)))}); wm m(clk, rst_n, v, e, b); assign hit = a != b; endmodule\n")
            g0 = f"{B}/{ip}_150_1"
            _sh(["yosys", "-q", "-p", f"read_rtlil {g0}/gold.il; cd gold; expose {' '.join('w:' + r for r in regs)}; cd ..; read_rtlil {g0}/mut.il; read_verilog -sv {d}/miter.v; hierarchy -top fm; proc; flatten; async2sync; dffunmap; setundef -undriven -zero; techmap; "
                 f"opt_expr; opt_clean; dffunmap; abc -g AND -fast; opt_clean; write_aiger -map {d}/m.map {d}/m.aig"])
            open(d + "/n", "w").write(str(len(C))); import json; json.dump(C, open(d + "/conds.json", "w")); open(d + "/ok", "w").write("ok")
        self._load(ip, d)
