"""IP3: UART TX/RX cấu hình được. Mô hình tham chiếu chu kỳ, coverage plan, sinh stimulus."""
import numpy as np

NAME, TOP, NOUT = "uart", "uart", 2
BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {"BUG_1": "điều kiện chấp nhận cấu hình", "BUG_2": "tràn FIFO TX", "BUG_3": "parity lẻ",
             "BUG_4": "stop bit ở baud cao", "BUG_5": "lọc start giả", "BUG_6": "phát hiện break 7 bit",
             "BUG_7": "ưu tiên overrun/đọc", "BUG_8": "xóa cờ lỗi",
             "BUG_9": "stop bit thứ 2 (sâu)", "BUG_10": "back-to-back baud cao (sâu)",
             "BUG_11": "cấu hình trong cửa sổ start (sâu)", "BUG_12": "xóa cờ trùng lỗi mới (sâu)"}
I_, ST, DA, PA, SP = range(5)


def pack(cw, ci, tw, td, rd, rl, clr):
    return (cw | (ci << 1) | (tw << 7) | (td << 8) | (rd << 16) | (rl << 17) | (clr << 18)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(cw=v & 1, ci=(v >> 1) & 0x3f, tw=(v >> 7) & 1, td=(v >> 8) & 0xff, rd=(v >> 16) & 1,
                rl=(v >> 17) & 1, clr=(v >> 18) & 1)


def unpack_out(o):
    a = np.asarray(o[:, 0], dtype=np.int64); b = np.asarray(o[:, 1], dtype=np.int64)
    return dict(txl=a & 1, txf=(a >> 1) & 1, txe=(a >> 2) & 1, rxv=(a >> 3) & 1, rxd=(a >> 4) & 0xff,
                rxf=(a >> 12) & 1, perr=(a >> 13) & 1, ferr=(a >> 14) & 1, brk=(a >> 15) & 1,
                ovr=(a >> 16) & 1, cerr=(a >> 17) & 1, ts=(a >> 18) & 7, rs=(a >> 21) & 7,
                tc=(a >> 24) & 7, rc=(a >> 27) & 7, cfg=b & 0x3f, done=(b >> 6) & 1, last=(b >> 7) & 0xff)


def _par(x): return bin(x).count("1") & 1


class Ref:
    """Mô hình tham chiếu chu kỳ theo đặc tả (độc lập với RTL)."""
    def __init__(self):
        self.cfg = 3; self.txq = []; self.rxq = []
        self.ts = I_; self.tl = 1; self.tcnt = 0; self.tbit = 0; self.tsh = 0; self.tfull = 0
        self.rs = I_; self.rcnt = 0; self.rbit = 0; self.rsh = 0; self.rpok = 1; self.rprev = 1
        self.perr = self.ferr = self.brk = self.ovr = self.cerr = 0

    def outs(self):
        return (self.tl, int(len(self.txq) == 4), int(len(self.txq) == 0), int(len(self.rxq) > 0),
                self.rxq[0] if self.rxq else None, int(len(self.rxq) == 4), self.perr, self.ferr,
                self.brk, self.ovr, self.cerr, self.cfg)

    def step(self, cw, ci, tw, td, rd, rl, clr):
        cfg = self.cfg; D = 2 << (cfg & 3); NB = 7 if cfg >> 5 & 1 else 8
        par = (cfg >> 2) & 3; pen = par in (1, 2); stop2 = (cfg >> 4) & 1
        busy = self.ts != I_ or self.rs != I_ or len(self.txq) > 0
        ncfg = cfg; ncerr = self.cerr
        if cw:
            if not busy: ncfg = ci
            else: ncerr = 1
        txq = list(self.txq); rxq = list(self.rxq)
        txfull0 = len(txq) == 4
        rxfull0 = len(rxq) == 4; rxv0 = len(rxq) > 0
        # TX
        ts, tl, tcnt, tbit, tsh, tfull = self.ts, self.tl, self.tcnt, self.tbit, self.tsh, self.tfull
        popped = False
        if ts == I_:
            tl = 1
            if txq:
                v = txq[0]; popped = True
                tsh = v; tfull = v & (0x7f if NB == 7 else 0xff); ts = ST; tcnt = D - 1; tl = 0
        elif ts == ST:
            if tcnt == 0: ts = DA; tbit = 0; tcnt = D - 1; tl = tsh & 1; tsh >>= 1
            else: tcnt -= 1
        elif ts == DA:
            if tcnt == 0:
                tcnt = D - 1
                if tbit == NB - 1:
                    if pen: ts = PA; tl = _par(tfull) if par == 1 else 1 - _par(tfull)
                    else: ts = SP; tl = 1; tbit = 0
                else: tbit += 1; tl = tsh & 1; tsh >>= 1
            else: tcnt -= 1
        elif ts == PA:
            if tcnt == 0: ts = SP; tl = 1; tcnt = D - 1; tbit = 0
            else: tcnt -= 1
        elif ts == SP:
            if tcnt == 0:
                if stop2 and tbit == 0: tbit = 1; tcnt = D - 1
                else: ts = I_
            else: tcnt -= 1
        if popped: txq = txq[1:]
        if tw and not txfull0: txq.append(td)
        # RX
        rs, rcnt, rbit, rsh, rpok = self.rs, self.rcnt, self.rbit, self.rsh, self.rpok
        perr, ferr, brk, ovr = self.perr, self.ferr, self.brk, self.ovr
        push = None
        if rs == I_:
            if self.rprev and not rl: rs = ST; rcnt = D // 2 - 1
        elif rs == ST:
            if rcnt == 0:
                if rl: rs = I_
                else: rs = DA; rcnt = D - 1; rbit = 0; rsh = 0
            else: rcnt -= 1
        elif rs == DA:
            if rcnt == 0:
                rcnt = D - 1; rsh = (rl << 7) | (rsh >> 1)
                if rbit == NB - 1: rs = PA if pen else SP; rbit = 0
                else: rbit += 1
            else: rcnt -= 1
        elif rs == PA:
            if rcnt == 0:
                exp = _par(rsh) if par == 1 else 1 - _par(rsh)
                rpok = int(rl == exp); rs = SP; rcnt = D - 1
            else: rcnt -= 1
        elif rs == SP:
            if rcnt == 0:
                if stop2 and rbit == 0 and rl: rbit = 1; rcnt = D - 1
                else:
                    rs = I_; al = (rsh >> 1) if NB == 7 else rsh
                    if not rl:
                        ferr = 1
                        if al == 0: brk = 1
                    if pen and not rpok: perr = 1
                    if rxfull0: ovr = 1
                    else: push = al
                    rpok = 1
            else: rcnt -= 1
        if rd and rxv0: rxq = rxq[1:]
        if push is not None: rxq.append(push)
        if clr: perr = ferr = brk = ovr = 0; ncerr = 0
        self.cfg, self.cerr = ncfg, ncerr
        self.txq, self.rxq = txq, rxq
        self.ts, self.tl, self.tcnt, self.tbit, self.tsh, self.tfull = ts, tl, tcnt, tbit, tsh, tfull
        self.rs, self.rcnt, self.rbit, self.rsh, self.rpok, self.rprev = rs, rcnt, rbit, rsh, rpok, rl
        self.perr, self.ferr, self.brk, self.ovr = perr, ferr, brk, ovr


def check(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace)
    r = Ref(); n = len(stim)
    keys = ("txl", "txf", "txe", "rxv", "rxd", "rxf", "perr", "ferr", "brk", "ovr", "cerr", "cfg")
    for c in range(n + 1):
        e = r.outs(); g = tuple(int(O[k][c]) for k in keys)
        for i, (a, b) in enumerate(zip(e, g)):
            if a is not None and a != b: return c
        if c == n: break
        r.step(*(int(I[k][c]) for k in ("cw", "ci", "tw", "td", "rd", "rl", "clr")))
    return -1


# ---------------- coverage plan ----------------
PARN = ["none", "even", "odd"]
BINS = ([f"tx_div{d}_{p}" for d in range(4) for p in PARN] +
        [f"tx_stop{s+1}_bits{8-b}" for s in range(2) for b in range(2)] +
        [f"rx_div{d}_{p}" for d in range(4) for p in PARN] +
        [f"rx_stop{s+1}_bits{8-b}" for s in range(2) for b in range(2)] +
        [f"perr_{p}" for p in ("even", "odd")] + ["ferr", "brk", "brk_bits7", "ovr", "false_start",
         "perr_and_ferr", "ferr_stop2_second"] +
        [f"txcnt_{k}" for k in range(5)] + [f"rxcnt_{k}" for k in range(5)] +
        ["tx_wr_full", "rx_rd_empty", "cfg_err", "cfg_change"] + ["tx_b2b_div%d" % d for d in range(4)] +
        ["txrx_both_busy", "rx_done_rd_full", "clr_while_err", "cfg_err_rx_busy",
         "tx_low_idle", "rx_push_full_no_ovr"])
UNREACHABLE = {"tx_low_idle", "rx_push_full_no_ovr"}
DEPS = {}
for d in range(4):
    for p in PARN:
        DEPS[f"tx_div{d}_{p}"] = ["cfg_change"]; DEPS[f"rx_div{d}_{p}"] = ["cfg_change"]
    DEPS["tx_b2b_div%d" % d] = ["txcnt_2", f"tx_div{d}_none"]
for s in range(2):
    for b in range(2):
        DEPS[f"tx_stop{s+1}_bits{8-b}"] = ["cfg_change"]; DEPS[f"rx_stop{s+1}_bits{8-b}"] = ["cfg_change"]
DEPS.update({"perr_even": ["rx_div0_even"], "perr_odd": ["rx_div0_odd"], "ferr": ["rx_div0_none"],
             "brk": ["ferr"], "brk_bits7": ["brk", "rx_stop1_bits7"], "ovr": ["rxcnt_4"],
             "perr_and_ferr": ["ferr", "perr_even"], "ferr_stop2_second": ["ferr", "rx_stop2_bits8"],
             "tx_wr_full": ["txcnt_4"], "rx_done_rd_full": ["rxcnt_4"], "clr_while_err": ["ferr"],
             "cfg_err_rx_busy": ["cfg_err"], "rx_push_full_no_ovr": ["rxcnt_4"]})
for k in range(1, 5): DEPS[f"txcnt_{k}"] = [f"txcnt_{k-1}"]; DEPS[f"rxcnt_{k}"] = [f"rxcnt_{k-1}"]


def _pn(g):
    p = (g >> 2) & 3
    return PARN[p] if p < 3 else "none"


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim); hit = set()
    ts, rs, cfg = O["ts"], O["rs"], O["cfg"]
    # khung TX hoàn tất: SP -> IDLE ; khung RX: rx_done
    for c in np.nonzero((ts[:-1] == SP) & (ts[1:] == I_))[0]:
        g = int(cfg[c]); hit.add(f"tx_div{g & 3}_{_pn(g)}")
        hit.add(f"tx_stop{(g >> 4 & 1) + 1}_bits{8 - (g >> 5 & 1)}")
    done = np.nonzero(O["done"] == 1)[0]
    for c in done:
        g = int(cfg[c]); hit.add(f"rx_div{g & 3}_{_pn(g)}")
        hit.add(f"rx_stop{(g >> 4 & 1) + 1}_bits{8 - (g >> 5 & 1)}")
    def rise(x): return np.nonzero((x[1:] == 1) & (x[:-1] == 0))[0] + 1
    for c in rise(O["perr"]):
        p = (int(cfg[c - 1]) >> 2) & 3
        if p in (1, 2): hit.add(f"perr_{PARN[p]}")
        if O["ferr"][c] and not O["ferr"][c - 1]: hit.add("perr_and_ferr")
    for c in rise(O["ferr"]):
        hit.add("ferr")
        g = int(cfg[c - 1])
        if (g >> 4) & 1 and O["rs"][c - 1] == SP:
            # stop thứ 2 sai: stop đầu đã đúng (khung kéo dài thêm 1 bit)
            D = 2 << (g & 3); L = 1 + (7 if g >> 5 & 1 else 8) + (1 if (g >> 2 & 3) in (1, 2) else 0) + 2
            if c - 1 >= 0 and np.sum(O["rs"][max(0, c - 1 - D):c] == SP) > D: hit.add("ferr_stop2_second")
    for c in rise(O["brk"]):
        hit.add("brk")
        if (int(cfg[c - 1]) >> 5) & 1: hit.add("brk_bits7")
    if len(rise(O["ovr"])): hit.add("ovr")
    if np.any((rs[:-1] == ST) & (rs[1:] == I_)): hit.add("false_start")
    for k in np.unique(O["tc"]):
        if k <= 4: hit.add(f"txcnt_{k}")
    for k in np.unique(O["rc"]):
        if k <= 4: hit.add(f"rxcnt_{k}")
    if np.any((I["tw"] == 1) & (O["txf"][:n] == 1)): hit.add("tx_wr_full")
    if np.any((I["rd"] == 1) & (O["rxv"][:n] == 0)): hit.add("rx_rd_empty")
    if len(rise(O["cerr"])): hit.add("cfg_err")
    if np.any(cfg[1:] != cfg[:-1]): hit.add("cfg_change")
    if np.any((I["cw"] == 1) & (rs[:n] != I_) & (ts[:n] == I_) & (O["txe"][:n] == 1)): hit.add("cfg_err_rx_busy")
    # back-to-back: SP->IDLE->START liền
    for c in np.nonzero((ts[:-2] == SP) & (ts[1:-1] == I_) & (ts[2:] == ST))[0]:
        hit.add("tx_b2b_div%d" % (int(cfg[c]) & 3))
    if np.any((ts != I_) & (rs != I_)): hit.add("txrx_both_busy")
    if np.any((O["done"][1:n+1] == 1) & (I["rd"] == 1) & (O["rxf"][:n] == 1) & (rs[:n] == SP)): hit.add("rx_done_rd_full")
    err = (O["perr"] | O["ferr"] | O["brk"] | O["ovr"])[:n]
    if np.any(err & (I["clr"] == 1)): hit.add("clr_while_err")
    if np.any((ts == I_) & (O["txl"] == 0) & (np.r_[0, ts[:-1]] == I_)): hit.add("tx_low_idle")
    if np.any((O["done"][1:] == 1) & (O["rc"][:-1] == 4) & (I["rd"] == 0) & (I["clr"] == 0) & (O["ovr"][1:] == 0)):
        hit.add("rx_push_full_no_ovr")
    return hit


# ---------------- sinh stimulus ----------------
KNOBS = {"cfg_mode": ["keep", "once", "often"], "div": ["rand", 0, 1, 2, 3], "par": ["rand", 0, 1, 2],
         "fmt": ["rand", "s1b8", "s2b8", "s1b7", "s2b7"], "p_tx": [0.0, 0.01, 0.05, 0.3],
         "rx_mode": ["idle", "frames", "noisy", "random"], "p_err": [0.0, 0.1, 0.4],
         "p_rd": [0.005, 0.05, 0.5], "p_clr": [0.0, 0.002, 0.02], "len": [500, 2000, 6000]}
DEFAULT = dict(cfg_mode="once", div="rand", par="rand", fmt="rand", p_tx=0.05, rx_mode="frames",
               p_err=0.1, p_rd=0.05, p_clr=0.002, len=2000)
FMT = {"s1b8": (0, 0), "s2b8": (1, 0), "s1b7": (0, 1), "s2b7": (1, 1)}


def _cfg(k, rng):
    d = int(rng.integers(4)) if k["div"] == "rand" else k["div"]
    p = int(rng.integers(3)) if k["par"] == "rand" else k["par"]
    f = list(FMT.values())[rng.integers(4)] if k["fmt"] == "rand" else FMT[k["fmt"]]
    return d | (p << 2) | (f[0] << 4) | (f[1] << 5)


def _frame(g, rng, p_err, data):
    D = 2 << (g & 3); nb = 7 if g >> 5 & 1 else 8; p = (g >> 2) & 3; s2 = g >> 4 & 1
    brk = rng.random() < p_err / 3
    if brk: data = 0
    bits = [0] + [(data >> i) & 1 for i in range(nb)]
    if p in (1, 2):
        pb = _par(data & ((1 << nb) - 1)); pb = pb if p == 1 else 1 - pb
        if rng.random() < p_err: pb ^= 1
        bits.append(pb)
    st = [1, 1] if s2 else [1]
    if brk or rng.random() < p_err: st[int(rng.integers(len(st)))] = 0
    bits += st
    return np.repeat(np.array(bits, np.int64), D)


def gen(k, rng):
    n = k["len"]
    cw = np.zeros(n, np.int64); ci = np.zeros(n, np.int64)
    g = _cfg(k, rng)
    if k["cfg_mode"] != "keep":
        cw[0] = 1; ci[0] = g
    if k["cfg_mode"] == "often":
        for c in rng.integers(1, n, size=max(1, n // 300)):
            cw[c] = 1; ci[c] = _cfg(k, rng)
    tw = (rng.random(n) < k["p_tx"]).astype(np.int64); td = rng.integers(0, 256, n)
    rd = (rng.random(n) < k["p_rd"]).astype(np.int64)
    clr = (rng.random(n) < k["p_clr"]).astype(np.int64)
    rl = np.ones(n, np.int64); m = k["rx_mode"]
    cur = g if k["cfg_mode"] != "keep" else 3
    if m in ("frames", "noisy"):
        c = 2
        while c < n:
            if cw[:c].any(): cur = int(ci[np.nonzero(cw[:c])[0][-1]])
            f = _frame(cur, rng, k["p_err"], int(rng.integers(256)))
            rl[c:c + len(f)] = f[:n - c]; c += len(f) + int(rng.integers(0, 3 * (2 << (cur & 3))))
        if m == "noisy":
            gl = rng.random(n) < 0.01
            rl[gl] ^= 1
    elif m == "random":
        L = 2 << int(rng.integers(4))
        rl = np.repeat(rng.integers(0, 2, n // L + 1), L)[:n]
    return pack(cw, ci, tw, td, rd, rl, clr)


FIELD_MASKS = [0x1, 0x7e, 0x80, 0xff00, 0x10000, 0x20000, 0x40000]
