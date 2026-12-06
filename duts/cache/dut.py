"""IP2: cache controller 2-way write-back. Scoreboard, coverage plan, sinh stimulus."""
import numpy as np

NAME, TOP, NOUT = "cache", "cache_top", 3
BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {"BUG_1": "dirty sai way", "BUG_2": "địa chỉ write-back", "BUG_3": "flush bỏ sót line",
             "BUG_4": "handshake bộ nhớ (ack)", "BUG_5": "invalidate", "BUG_6": "valid khi so tag",
             "BUG_7": "dữ liệu flush sai way", "BUG_8": "so sánh tag thiếu bit",
             "BUG_9": "watchdog ack (sâu)", "BUG_10": "flush khi mọi line dirty (sâu)",
             "BUG_11": "dirty sau write-back", "BUG_12": "forwarding sau refill (sâu)"}
IDLE, WB, REFILL, FLUSH, FWB = range(5)
SN = ["IDLE", "WB", "REFILL", "FLUSH", "FWB"]
INIT = (np.arange(256) * 7 + 3) & 0xff


def pack(req, we, addr, wdata, ack, flush, inv):
    return (req | (we << 1) | (addr << 2) | (wdata << 10) | (ack << 18) | (flush << 19) | (inv << 20)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(req=v & 1, we=(v >> 1) & 1, addr=(v >> 2) & 0xff, wdata=(v >> 10) & 0xff,
                ack=(v >> 18) & 1, flush=(v >> 19) & 1, inv=(v >> 20) & 1)


def unpack_out(o):
    a = np.asarray(o[:, 0], dtype=np.int64); b = np.asarray(o[:, 1], dtype=np.int64)
    c = np.asarray(o[:, 2], dtype=np.int64)
    return dict(ready=a & 1, rdata=(a >> 1) & 0xff, st=(a >> 9) & 7, mreq=(a >> 12) & 1,
                mwe=(a >> 13) & 1, maddr=(a >> 14) & 0xff, mwdata=(a >> 22) & 0xff,
                valid=b & 0xffff, dirty=(b >> 16) & 0xffff, lru=c & 0xff, hway=(c >> 8) & 1,
                vway=(c >> 9) & 1)


def check(stim, trace):
    """Scoreboard: arch = giá trị kiến trúc (lần ghi CPU gần nhất), backing = bộ nhớ quan sát
    trên bus. Read phải trả arch; inv => arch = backing; flush xong => backing == arch."""
    I = unpack_in(stim); O = unpack_out(trace)
    arch = INIT.copy(); back = INIT.copy()
    n = len(stim)
    for c in range(n):
        st = O["st"][c]
        if O["ready"][c] and st != IDLE:
            return c
        if O["mreq"][c] and O["mwe"][c] and I["ack"][c]:
            back[O["maddr"][c]] = O["mwdata"][c]
        if st == IDLE and not I["flush"][c] and I["inv"][c]:
            arch = back.copy(); continue
        if O["ready"][c] and I["req"][c]:
            a = I["addr"][c]
            if I["we"][c]: arch[a] = I["wdata"][c]
            elif O["rdata"][c] != arch[a]: return c
        if st in (FLUSH, FWB) and O["st"][c + 1] == IDLE:
            if not np.array_equal(arch, back): return c
    return -1


def _bk(x, edges, names):
    for e, nm in zip(edges, names):
        if x <= e: return nm
    return names[-1]


GAPB = ["0", "1", "2-3", "4-7", "8+"]
DB = ["0", "1-3", "4-7", "8-15", "16"]
IB = ["0", "1-3", "4+"]
TRANS = [(IDLE, WB), (IDLE, REFILL), (WB, REFILL), (REFILL, IDLE), (IDLE, FLUSH), (FLUSH, FWB),
         (FWB, FLUSH), (FLUSH, IDLE), (FWB, IDLE)]
BINS = ([f"st_{s}" for s in SN] + [f"tr_{SN[a]}_{SN[b]}" for a, b in TRANS] +
        [f"{o}_{h}_w{w}" for o in ("rd", "wr") for h in ("hit", "miss") for w in (0, 1)] +
        [f"miss_{o}_{v}" for o in ("rd", "wr") for v in ("inv", "clean", "dirty")] +
        [f"evict_dirty_set{k}" for k in range(8)] +
        [f"wb_gap_{g}" for g in GAPB] + [f"rf_gap_{g}" for g in GAPB] +
        [f"flush_dirty_{d}" for d in DB] + [f"inv_dirty_{d}" for d in IB] +
        [f"req_busy_{s}" for s in SN[1:]] +
        ["inv_while_req", "flush_and_inv", "all_valid", "all_dirty", "thrash3", "hit_after_refill",
         "ready_not_idle", "memwrite_in_refill"])
UNREACHABLE = {"ready_not_idle", "memwrite_in_refill"}
DEPS = {"st_WB": ["miss_rd_dirty"], "st_REFILL": ["rd_miss_w0"], "st_FLUSH": [], "st_FWB": ["st_FLUSH"]}
for a, b in TRANS: DEPS[f"tr_{SN[a]}_{SN[b]}"] = [f"st_{SN[a]}"] if a != IDLE else [f"st_{SN[b]}"]
DEPS.update({"rd_hit_w1": ["rd_miss_w1"], "wr_hit_w1": ["rd_miss_w1"], "rd_miss_w1": ["rd_miss_w0"],
             "wr_miss_w1": ["wr_miss_w0"], "miss_rd_clean": ["all_valid"], "miss_wr_clean": ["all_valid"],
             "miss_rd_dirty": ["wr_hit_w0"], "miss_wr_dirty": ["wr_hit_w0"], "all_valid": ["rd_miss_w1"],
             "all_dirty": ["all_valid"], "thrash3": ["miss_rd_clean"], "hit_after_refill": ["tr_REFILL_IDLE"],
             "inv_while_req": [], "flush_and_inv": [], "ready_not_idle": ["st_WB"], "memwrite_in_refill": ["st_REFILL"]})
for k in range(8): DEPS[f"evict_dirty_set{k}"] = ["miss_rd_dirty"]
for p in ("wb", "rf"):
    for i, g in enumerate(GAPB[1:], 1): DEPS[f"{p}_gap_{g}"] = [f"{p}_gap_{GAPB[i-1]}"]
DEPS["wb_gap_0"] = ["st_WB"]; DEPS["rf_gap_0"] = ["st_REFILL"]
for i, d in enumerate(DB[1:], 1): DEPS[f"flush_dirty_{d}"] = [f"flush_dirty_{DB[i-1]}"]
DEPS["flush_dirty_16"] = ["all_dirty", "flush_dirty_8-15"]
for i, d in enumerate(IB[1:], 1): DEPS[f"inv_dirty_{d}"] = [f"inv_dirty_{IB[i-1]}"]
for s in SN[1:]: DEPS[f"req_busy_{s}"] = [f"st_{s}"]


def _pc(x): return bin(int(x)).count("1")


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace)
    n = len(stim); st = O["st"]; hit = set()
    for s in np.unique(st): hit.add(f"st_{SN[s]}")
    for a, b in set(zip(st[:-1].tolist(), st[1:].tolist())):
        if a != b and (a, b) in TRANS: hit.add(f"tr_{SN[a]}_{SN[b]}")
    idle = st[:n] == IDLE
    acc = idle & (I["req"] == 1) & (I["flush"] == 0) & (I["inv"] == 0)
    rdy = O["ready"][:n] == 1
    if np.any(rdy & (st[:n] != IDLE)): hit.add("ready_not_idle")
    if np.any((st[:n] == REFILL) & (O["mwe"][:n] == 1)): hit.add("memwrite_in_refill")
    misses = []
    for c in np.nonzero(acc)[0]:
        o = "wr" if I["we"][c] else "rd"
        a = int(I["addr"][c]); idx = (a >> 2) & 7
        if rdy[c]:
            hit.add(f"{o}_hit_w{O['hway'][c]}")
        else:
            w = int(O["vway"][c]); l = idx * 2 + w
            hit.add(f"{o}_miss_w{w}")
            v = (O["valid"][c] >> l) & 1; d = (O["dirty"][c] >> l) & 1
            kind = "inv" if not v else ("dirty" if d else "clean")
            hit.add(f"miss_{o}_{kind}")
            if kind == "dirty": hit.add(f"evict_dirty_set{idx}")
            if not misses or misses[-1][0] != c - 1 or True:
                misses.append((c, idx, a >> 5))
        if (c > 0 and st[c - 1] == REFILL and rdy[c] and
                (O["maddr"][c - 1] >> 2) == (a >> 2)): hit.add("hit_after_refill")
    # thrash: 3 miss liên tiếp (khác chu kỳ) cùng set, 3 tag khác nhau
    ms = []
    for c, i, t in misses:
        if not ms or ms[-1][0] != c: ms.append((c, i, t))
    for j in range(2, len(ms)):
        a, b, d = ms[j - 2], ms[j - 1], ms[j]
        if a[1] == b[1] == d[1] and len({a[2], b[2], d[2]}) == 3: hit.add("thrash3"); break
    # khoảng chờ ack
    for S, p in ((WB, "wb"), (REFILL, "rf")):
        run = 0
        for c in range(n):
            if st[c] == S:
                if I["ack"][c]: hit.add(f"{p}_gap_{_bk(run, [0,1,3,7], GAPB)}"); run = 0
                else: run += 1
            else: run = 0
    for c in np.nonzero(idle & (I["flush"] == 1))[0]:
        hit.add(f"flush_dirty_{_bk(_pc(O['valid'][c] & O['dirty'][c]), [0,3,7,15], DB)}")
        if I["inv"][c]: hit.add("flush_and_inv")
    for c in np.nonzero(idle & (I["flush"] == 0) & (I["inv"] == 1))[0]:
        hit.add(f"inv_dirty_{_bk(_pc(O['valid'][c] & O['dirty'][c]), [0,3], IB)}")
        if I["req"][c]: hit.add("inv_while_req")
    busy_req = (I["req"] == 1) & (st[:n] != IDLE)
    for s in np.unique(st[:n][busy_req]): hit.add(f"req_busy_{SN[s]}")
    if np.any(O["valid"] == 0xffff): hit.add("all_valid")
    if np.any((O["valid"] & O["dirty"]) == 0xffff): hit.add("all_dirty")
    return hit


KNOBS = {"p_req": [0.3, 0.6, 0.9], "hold": [1, 4, 16], "p_we": [0.1, 0.3, 0.6, 0.9],
         "addr": ["uniform", "local", "conflict", "seq"], "p_ack": [0.15, 0.4, 0.8, 1.0],
         "p_flush": [0.0, 0.003, 0.02], "p_inv": [0.0, 0.003, 0.02], "len": [200, 800, 2000]}
DEFAULT = dict(p_req=0.6, hold=4, p_we=0.3, addr="uniform", p_ack=0.8, p_flush=0.003, p_inv=0.003, len=800)


def gen(k, rng):
    n = k["len"]
    req = np.zeros(n, np.int64); we = np.zeros(n, np.int64); addr = np.zeros(n, np.int64)
    wd = np.zeros(n, np.int64)
    c = 0; base = int(rng.integers(256)); cidx = int(rng.integers(8)); seq = int(rng.integers(256))
    while c < n:
        if rng.random() < k["p_req"]:
            m = k["addr"]
            if m == "uniform": a = int(rng.integers(256))
            elif m == "local":
                if rng.random() < 0.05: base = int(rng.integers(256))
                a = (base + int(rng.integers(16))) & 0xff
            elif m == "conflict":
                if rng.random() < 0.05: cidx = int(rng.integers(8))
                a = (int(rng.integers(8)) << 5) | (cidx << 2) | int(rng.integers(4))
            else:
                a = seq; seq = (seq + 1) & 0xff
            L = k["hold"]
            req[c:c + L] = 1; addr[c:c + L] = a; we[c:c + L] = int(rng.random() < k["p_we"])
            wd[c:c + L] = int(rng.integers(256)); c += L
        else:
            c += 1
    ack = (rng.random(n) < k["p_ack"]).astype(np.int64)
    fl = (rng.random(n) < k["p_flush"]).astype(np.int64)
    iv = (rng.random(n) < k["p_inv"]).astype(np.int64)
    return pack(req, we, addr, wd, ack, fl, iv)


FIELD_MASKS = [0x1, 0x2, 0x3fc, 0x3fc00, 0x40000, 0x80000, 0x100000]
