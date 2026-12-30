"""IP7 (thử nghiệm mở rộng cho proposal Luận văn): AXI Central DMA của Alex Forencich (verilog-axi 516bd5d, MIT, 798 dòng).
Coverage plan do người làm đồ án viết, chốt trước khi chạy so sánh phương pháp. CHƯA có scoreboard và lỗi cấy: chỉ đo coverage."""
import numpy as np
NAME, TOP, NOUT = "axi_cdma", "axi_cdma_top", 3
BUGS = []; BUG_CLASS = {}
LENB = {"1": (1, 1), "2-4": (2, 4), "5-16": (5, 16), "17-64": (17, 64), "65-128": (65, 128), "129-255": (129, 255), "256": (256, 256)}
BLB = {"1": (0, 0), "2-8": (1, 7), "9-15": (8, 14), "16": (15, 15)}
STRB = [1, 2, 4, 8, 3, 6, 12, 7, 14, 15]
BINS = ([f"al_s{a}_d{b}" for a in range(4) for b in range(4)] + [f"len_{k}" for k in LENB] +
        ["src_4k", "dst_4k", "both_4k", "src_end4k", "dst_end4k", "both_end4k", "both_4k_unal"] +
        [f"arlen_{k}" for k in BLB] + [f"awlen_{k}" for k in BLB] + [f"wstrb_{k:04b}" for k in STRB] +
        ["ar_stall_8", "aw_stall_8", "w_stall_16", "r_stall_8", "r_stall_32"] + [f"bout_{k}" for k in range(1, 5)] +
        [f"dout_{k}" for k in range(1, 4)] +
        ["st_ok", "st_rslv", "st_rdec", "st_wslv", "st_wdec", "st_err_then_ok", "st_err_x2", "st_err_x3"] +
        ["desc_wait", "rw_same", "ar_w_b_same"])
UNREACHABLE = set()
DEPS = {f"al_s{a}_d{b}": ["al_s0_d0"] for a in range(4) for b in range(4) if a or b}
DEPS.update({"both_4k": ["src_4k", "dst_4k"], "both_end4k": ["src_end4k", "dst_end4k"], "both_4k_unal": ["both_4k"], "src_end4k": ["src_4k"],
             "dst_end4k": ["dst_4k"], "r_stall_32": ["r_stall_8"], "r_stall_8": ["w_stall_16"], "bout_1": ["awlen_1"], "dout_1": ["st_ok"],
             "rw_same": ["awlen_2-8"], "ar_w_b_same": ["rw_same", "bout_1"], "st_err_x2": ["st_rslv"], "st_err_x3": ["st_err_x2"],
             "st_err_then_ok": ["st_rslv"]})
for k in (2, 3, 4): DEPS[f"bout_{k}"] = [f"bout_{k-1}"]
for k in (2, 3): DEPS[f"dout_{k}"] = [f"dout_{k-1}"]


def pack(f): return sum(np.asarray(f[k], np.int64) << s for k, s in dict(rq=0, src=1, dst=8, ln=15, tar=23, tr=24, taw=25, tw=26, tb=27, er=28, eb=29, ed=30).items()).astype(np.uint32)


def unpack_out(o):
    a, b, c = (np.asarray(o[:, i], np.int64) for i in range(3)); g = lambda x, s, w=1: (x >> s) & ((1 << w) - 1)
    r = {k: g(a, s) for k, s in dict(dv=0, dr=1, sv=2, arv=7, arr=8, rv=9, rr=10, rl=11, awv=12, awr=13, wv=14, wr=15, wl=16, bv=17, br=18).items()}
    r.update(serr=g(a, 3, 4), arlen=g(a, 19, 4), awlen=g(a, 23, 4), wstrb=g(a, 27, 4), src=g(c, 0, 7), dst=g(c, 7, 7), ln=g(c, 14, 8) + 1)
    return r


def _maxrun(x):
    if not x.any(): return 0
    e = np.flatnonzero(np.diff(np.r_[0, x.astype(int), 0])); return int((e[1::2] - e[::2]).max())


def coverage(stim, trace):
    n = len(stim); O = {k: v[:n] for k, v in unpack_out(trace).items()}; h = set()
    if n == 0: return h
    d = np.flatnonzero(O["dv"] & O["dr"]); s, t, l = O["src"][d], O["dst"][d], O["ln"][d]
    for x in np.unique((s & 3) * 4 + (t & 3)): h.add(f"al_s{x >> 2}_d{x & 3}")
    for k, (a, b) in LENB.items():
        if np.any((l >= a) & (l <= b)): h.add(f"len_{k}")
    es = np.where(s >= 64, s + l, 0); et = np.where(t >= 64, t + l, 0)      # 128 = biên 4 KB
    c = {"src_4k": es > 128, "dst_4k": et > 128, "both_4k": (es > 128) & (et > 128), "src_end4k": es == 128, "dst_end4k": et == 128,
         "both_end4k": (es == 128) & (et == 128), "both_4k_unal": (es > 128) & (et > 128) & ((s & 3) != (t & 3)) & ((s & 3) > 0) & ((t & 3) > 0)}
    h |= {k for k, v in c.items() if v.any()}
    for p in ("ar", "aw"):
        x = O[p + "len"][(O[p + "v"] & O[p + "r"]) == 1]
        for k, (a, b) in BLB.items():
            if np.any((x >= a) & (x <= b)): h.add(f"{p}len_{k}")
    w = (O["wv"] & O["wr"]) == 1
    for x in np.unique(O["wstrb"][w]):
        if x in STRB: h.add(f"wstrb_{x:04b}")
    for nm, v, r, k in (("ar_stall_8", "arv", "arr", 8), ("aw_stall_8", "awv", "awr", 8), ("w_stall_16", "wv", "wr", 16), ("r_stall_8", "rv", "rr", 8),
                        ("r_stall_32", "rv", "rr", 32)):
        if _maxrun((O[v] == 1) & (O[r] == 0)) >= k: h.add(nm)
    b = (O["bv"] & O["br"]) == 1; bo = np.cumsum((w & (O["wl"] == 1)).astype(int) - b.astype(int))
    for k in range(1, 5):
        if np.any(bo == k): h.add(f"bout_{k}")
    do = np.cumsum((O["dv"] & O["dr"]) - O["sv"])                            # descriptor đã nhận nhưng chưa có status
    for k in range(1, 4):
        if np.any(do == k): h.add(f"dout_{k}")
    e = O["serr"][O["sv"] == 1].tolist(); N = {0: "ok", 4: "rslv", 5: "rdec", 6: "wslv", 7: "wdec"}
    h |= {"st_" + N[x] for x in e if x in N}; run = 0
    for i, x in enumerate(e):
        if x == 0 and i and e[i - 1]: h.add("st_err_then_ok")
        run = run + 1 if x else 0
        if run >= 2: h.add("st_err_x2")
        if run >= 3: h.add("st_err_x3")
    if np.any((O["dv"] == 1) & (O["dr"] == 0)): h.add("desc_wait")
    rx = (O["rv"] & O["rr"]) == 1
    if np.any(rx & w): h.add("rw_same")
    if np.any(((O["arv"] & O["arr"]) == 1) & w & b): h.add("ar_w_b_same")
    return h


KNOBS = {"p_desc": [0.01, 0.1, 1.0], "src": ["rand", "low", "high"], "dst": ["rand", "low", "high"], "align": ["rand", "word"],
         "size": ["rand", "short", "mid", "long"], "p_ar": [0.05, 0.5, 1.0], "p_r": [0.1, 0.6, 1.0], "p_aw": [0.05, 0.5, 1.0],
         "p_w": [0.03, 0.5, 1.0], "p_b": [0.01, 0.3, 1.0], "p_err": [0.0, 0.01, 0.3], "len": [500, 2000, 6000]}
DEFAULT = dict(p_desc=0.1, src="rand", dst="rand", align="rand", size="rand", p_ar=0.5, p_r=0.6, p_aw=0.5, p_w=0.5, p_b=0.3, p_err=0.01, len=2000)


def gen(k, rng):
    n = k["len"]; B = lambda p: (rng.random(n) < p).astype(np.int64)
    def ad(m):
        x = rng.integers(0, 128, n); x = x if m == "rand" else (x & 63) if m == "low" else (x | 64)
        return x & ~3 if k["align"] == "word" else x
    lo, hi = {"rand": (0, 256), "short": (0, 16), "mid": (16, 128), "long": (128, 256)}[k["size"]]
    return pack(dict(rq=B(k["p_desc"]), src=ad(k["src"]), dst=ad(k["dst"]), ln=rng.integers(lo, hi, n), tar=B(k["p_ar"]), tr=B(k["p_r"]),
                     taw=B(k["p_aw"]), tw=B(k["p_w"]), tb=B(k["p_b"]), er=B(k["p_err"]), eb=B(k["p_err"]), ed=B(0.5)))


FIELD_MASKS = [0x1, 0xfe, 0x7f00, 0x7f8000, 0x800000, 0x1000000, 0x2000000, 0x4000000, 0x8000000, 0x10000000, 0x20000000, 0x40000000]
