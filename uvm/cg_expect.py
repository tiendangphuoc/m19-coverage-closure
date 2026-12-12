"""Tính trước phần trăm covergroup SystemVerilog (uvm/<ip>_cov.svh) từ danh sách bin theo tên của Python,
để kiểm tự động con số covergroup in trong log UVM (dòng [COV] "covergroup ...: a%, b%, c%, d%").

Định nghĩa dùng (IEEE 1800, option.per_instance = 1, mọi weight = 1): coverage của một covergroup là trung bình
cộng coverage của các coverpoint và cross trong nó; coverage của một coverpoint/cross = số bin đã trúng / số bin
(không tính ignore_bins). Mỗi bin của covergroup ứng với một hoặc nhiều bin theo tên trong coverage plan
(cùng giá trị lấy mẫu), nên đếm được từ tập bin theo tên đã phủ. Chỉ có cho fifo, cache, uart
(cross depth x commit của fifo_oss không suy ra được từ bin theo tên)."""
import re


def _item(hits, names):
    """names: list các nhóm; một bin của coverpoint trúng nếu có ít nhất một tên trong nhóm đã phủ."""
    groups = [g if isinstance(g, (list, tuple, set)) else [g] for g in names]
    return 100.0 * sum(any(n in hits for n in g) for g in groups) / len(groups)


def _pat(hits, rx):
    r = re.compile(rx)
    return [n for n in hits if r.fullmatch(n)]


def _cg(hits, items):
    return sum(_item(hits, it) for it in items) / len(items)


def fifo(h):
    ops = ["idle", "push", "pop", "pushpop", "flush"]; rg = ["empty", "low", "high", "full"]
    cnt = [[f"cnt_{k}"] for k in range(33)]
    op = [[f"op_{o}@{r}" for r in rg] for o in ops]
    reg = [[f"op_{o}@{r}" for o in ops] for r in rg]
    x = [[f"op_{o}@{r}"] for o in ops for r in rg]
    af = [[f"af_cfg_{k}"] for k in range(32)]
    afr = [[f"af_rise_cfg_{k}"] for k in range(32)]
    ae = [[f"ae_cfg_{k}"] for k in range(1, 32)]
    ev = ["af_rise", "af_fall", "ae_rise", "ae_fall", "ovf_set", "udf_set", "clr_while_err", "flush_while_err",
          "af_and_ae", "drain_full_to_empty", "pushpop_full_x8", "wrap_3x", "ovf_and_udf"]
    return [_cg(h, [cnt]), _cg(h, [op, reg, x]), _cg(h, [af, afr, ae]), _cg(h, [[[e]] for e in ev])]


def cache(h):
    sn = ["IDLE", "WB", "REFILL", "FLUSH", "FWB"]
    st = [[f"st_{s}"] for s in sn]
    tr = [[f"tr_{a}_{b}"] for a, b in [("IDLE", "WB"), ("IDLE", "REFILL"), ("WB", "REFILL"), ("REFILL", "IDLE"),
                                        ("IDLE", "FLUSH"), ("FLUSH", "FWB"), ("FWB", "FLUSH"), ("FLUSH", "IDLE"),
                                        ("FWB", "IDLE")]]
    acc = lambda we, hm, w: f"{'wr' if we else 'rd'}_{hm}_w{w}"
    we = [[acc(e, m, w) for m in ("hit", "miss") for w in (0, 1)] for e in (0, 1)]
    hit = [[acc(e, m, w) for e in (0, 1) for w in (0, 1)] for m in ("miss", "hit")]
    way = [[acc(e, m, w) for e in (0, 1) for m in ("hit", "miss")] for w in (0, 1)]
    x_acc = [[acc(e, m, w)] for e in (0, 1) for m in ("hit", "miss") for w in (0, 1)]
    kinds = ["inv", "clean", "dirty"]
    kind = [[f"miss_{o}_{k}" for o in ("rd", "wr")] for k in kinds]
    x_miss = [[f"miss_{o}_{k}"] for o in ("rd", "wr") for k in kinds]
    ev = [[f"evict_dirty_set{k}"] for k in range(8)]
    gap = ["0", "1", "2-3", "4-7", "8+"]
    wb = [[f"wb_gap_{g}"] for g in gap]; rf = [[f"rf_gap_{g}"] for g in gap]
    fl = [[f"flush_dirty_{d}"] for d in ["0", "1-3", "4-7", "8-15", "16"]]
    inv = [[f"inv_dirty_{d}"] for d in ["0", "1-3", "4+"]]
    busy = [[f"req_busy_{s}"] for s in sn[1:]]
    evt = ["inv_while_req", "flush_and_inv", "all_valid", "all_dirty", "thrash3", "hit_after_refill"]
    return [_cg(h, [st, tr]), _cg(h, [we, hit, way, x_acc, kind, x_miss, ev]), _cg(h, [wb, rf, fl, inv, busy]),
            _cg(h, [[[e]] for e in evt])]


def uart(h):
    par = ["none", "even", "odd"]
    fr = lambda d, v, p: f"{d}_div{v}_{p}"
    fm = lambda d, s, b: f"{d}_stop{s}_bits{b}"
    dirs = ["tx", "rx"]
    cp_div = [[fr(d, v, p) for d in dirs for p in par] for v in range(4)]
    cp_par = [[fr(d, v, p) for d in dirs for v in range(4)] for p in par]
    cp_s2 = [[fm(d, s, b) for d in dirs for b in (8, 7)] for s in (1, 2)]
    cp_b7 = [[fm(d, s, b) for d in dirs for s in (1, 2)] for b in (8, 7)]
    x_dp = [[fr(d, v, p)] for d in dirs for v in range(4) for p in par]
    x_fmt = [[fm(d, s, b)] for d in dirs for s in (1, 2) for b in (8, 7)]
    tc = [[f"txcnt_{k}"] for k in range(5)]; rc = [[f"rxcnt_{k}"] for k in range(5)]
    b2b = [[f"tx_b2b_div{v}"] for v in range(4)]
    ev = ["perr_even", "perr_odd", "ferr", "brk", "brk_bits7", "ovr", "false_start", "perr_and_ferr",
          "ferr_stop2_second", "tx_wr_full", "rx_rd_empty", "cfg_err", "cfg_change", "txrx_both_busy",
          "rx_done_rd_full", "clr_while_err", "cfg_err_rx_busy"]
    # cp_dir: is_rx = 0 khi có khung TX, 1 khi có khung RX (mọi bin tên tx_div*/tx_stop* là khung TX)
    cp_dir = [[n for n in h if re.fullmatch(rf"{d}_(div|stop).*", n)] or [None] for d in dirs]
    return [_cg(h, [cp_dir, cp_div, cp_par, cp_s2, cp_b7, x_dp, x_fmt]), _cg(h, [tc, rc]), _cg(h, [b2b]),
            _cg(h, [[[e]] for e in ev])]


EXPECT = {"fifo": fifo, "cache": cache, "uart": uart}


def parse_log(log):
    """Lấy các số phần trăm trong dòng [COV] covergroup của log UVM (Verilator hoặc ModelSim)."""
    for l in log.splitlines():
        if "[COV]" in l and "covergroup" in l and "%" in l:
            return [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)%", l.split("covergroup", 1)[1])]
    return None


def compare(ip, log, hits, tol=0.051):
    """Trả về (ok, sv, py): ok=None nếu IP không có bảng tính hoặc log không có dòng covergroup (vd. nocg)."""
    sv = parse_log(log)
    if ip not in EXPECT or sv is None:
        return None, sv, None
    py = [round(x, 1) for x in EXPECT[ip](set(hits))]
    ok = len(sv) == len(py) and all(abs(a - b) <= tol for a, b in zip(sv, py))
    return ok, sv, py
