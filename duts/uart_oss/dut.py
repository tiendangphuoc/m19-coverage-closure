"""IP4 (mã nguồn mở): UART <-> AXI4-Stream của Alex Forencich (github.com/alexforencich/verilog-uart,
commit 1b867e5, giấy phép MIT, xem duts/uart_oss/LICENSE_UPSTREAM). RTL gốc giữ nguyên trong upstream/.

Thứ tự viết (ghi lại cho trung thực, xem docs/IP_MA_NGUON_MO.md):
  1. Coverage plan (BINS, DEPS, coverage()) viết TRƯỚC khi đọc RTL, chỉ dựa vào README và danh sách cổng.
  2. Sau đó mới đọc RTL để cấy lỗi và viết scoreboard; danh sách bin unreachable được xác định
     sau bằng formal (không sửa BINS).
  3. Tất cả được commit trước khi chạy seed đánh giá 3000-3019; không tinh chỉnh phương pháp cho IP này.
"""
import numpy as np

NAME, TOP, NOUT = "uart_oss", "uart_oss_top", 1
PRE = range(1, 9)          # prescale thực = trường pre + 1 (bit time = 8*prescale chu kỳ)

BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {"BUG_1": "tready không lên ở prescale 3", "BUG_2": "thời gian bit TX sai ở prescale 7",
             "BUG_3": "dữ liệu biên 0xFF khi phát", "BUG_4": "khung liền nhau thứ 4 (sâu)",
             "BUG_5": "không lọc start giả", "BUG_6": "break (dữ liệu 0) không báo frame error",
             "BUG_7": "thiếu overrun ở prescale 8", "BUG_8": "đọc và nhận cùng chu kỳ làm mất byte",
             "BUG_9": "overrun lần 2 giữ byte cũ (sâu)", "BUG_10": "byte tốt đầu tiên sau frame error (sâu)",
             "BUG_11": "tx_busy rơi sớm ở prescale 4", "BUG_12": "m_tdata đổi khi giữ tvalid lâu"}


# input word : [0]s_req [8:1]s_data [9]m_tready [10]rxd [11]loop (rxd = txd) [14:12]pre
#   s_req/s_data đi vào bộ phát AXI-Stream của wrapper (uart_oss_top.v), bộ này giữ tvalid/tdata tới khi bắt tay.
# output word: [0]txd [1]tx_busy [2]rx_busy [3]s_tready [4]m_tvalid [12:5]m_tdata [13]overrun
#              [14]frame_error [15]rxd thực tế vào IP (sau bộ chọn loopback) [16]s_tvalid [24:17]s_tdata
def pack(sv, sd, mr, rxd, loop, pre):
    return (sv | (sd << 1) | (mr << 9) | (rxd << 10) | (loop << 11) | (pre << 12)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(req=v & 1, data=(v >> 1) & 0xff, mr=(v >> 9) & 1, rxd=(v >> 10) & 1, loop=(v >> 11) & 1,
                pre=((v >> 12) & 7) + 1)


def unpack_out(o):
    o = np.asarray(o[:, 0], dtype=np.int64)
    return dict(txd=o & 1, txb=(o >> 1) & 1, rxb=(o >> 2) & 1, sr=(o >> 3) & 1, mv=(o >> 4) & 1,
                md=(o >> 5) & 0xff, ovr=(o >> 13) & 1, ferr=(o >> 14) & 1, rxe=(o >> 15) & 1,
                sv=(o >> 16) & 1, sd=(o >> 17) & 0xff)


# ---------------- coverage plan (CHỐT trước khi đọc RTL, không sửa sau đó) ----------------
DATA = {"00": 0x00, "ff": 0xff, "55": 0x55, "aa": 0xaa}
BINS = ([f"tx_done_p{p}" for p in PRE] + [f"rx_done_p{p}" for p in PRE] + [f"tx_b2b_p{p}" for p in PRE] +
        [f"rx_ferr_p{p}" for p in PRE] + [f"rx_ovr_p{p}" for p in PRE] +
        [f"tx_data_{k}" for k in DATA] + [f"rx_data_{k}" for k in DATA] +
        ["tx_b2b_x4", "tx_stall_8", "tx_ready_while_busy",
         "rx_ovr_x2", "rx_ferr_then_ok", "rx_ovr_and_ferr", "rx_hold_100", "rx_ready_on_rise",
         "rx_false_start", "rx_break", "rx_busy_while_valid",
         "txrx_busy", "loop_byte", "loop_x3", "cfg_change_idle", "cfg_change_busy"])

# Đồ thị phụ thuộc (tiền điều kiện) do người viết coverage plan khai báo
DEPS = {}
for p in PRE:
    DEPS[f"tx_b2b_p{p}"] = [f"tx_done_p{p}"]
    DEPS[f"rx_ferr_p{p}"] = [f"rx_done_p{p}"]
    DEPS[f"rx_ovr_p{p}"] = [f"rx_done_p{p}", "rx_busy_while_valid"]
for k in DATA:
    DEPS[f"rx_data_{k}"] = ["rx_done_p1"]
DEPS.update({"tx_b2b_x4": ["tx_b2b_p1"], "rx_ovr_x2": ["rx_ovr_p1"], "rx_ferr_then_ok": ["rx_ferr_p1"],
             "rx_ovr_and_ferr": ["rx_ovr_p1", "rx_ferr_p1"], "rx_break": ["rx_ferr_p1"],
             "rx_busy_while_valid": ["rx_done_p1"], "rx_hold_100": ["rx_done_p1"],
             "rx_ready_on_rise": ["rx_done_p1"], "loop_byte": ["tx_done_p1", "rx_done_p1"],
             "loop_x3": ["loop_byte", "tx_b2b_p1"], "txrx_busy": ["tx_done_p1"],
             "cfg_change_busy": ["tx_done_p1"]})

# Bin không thể đạt: xác định SAU bằng formal (formal/uart_oss_unreach.sv), báo cáo riêng
UNREACHABLE = {"rx_ovr_and_ferr"}   # formal/uart_oss_unreach.v: k-induction PASSED trên RTL gốc


def _rise(x):
    return np.nonzero((x[1:] == 1) & (x[:-1] == 0))[0] + 1


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim); hit = set()
    if n == 0: return hit
    pre = I["pre"]
    txb, rxb, mv, sr = O["txb"][:n], O["rxb"][:n], O["mv"][:n], O["sr"][:n]
    ovr, ferr, md, rxe = O["ovr"][:n], O["ferr"][:n], O["md"][:n], O["rxe"][:n]
    # s_tvalid/s_tdata lấy từ trace (tín hiệu AXI thật vào IP), xem ghi chú sửa môi trường ở docs
    sv, sd = O["sv"][:n], O["sd"][:n]; mr, loop = I["mr"], I["loop"]
    # khung TX xong: tx_busy rơi; b2b: tx_busy bận lại trong <= 2 chu kỳ
    tfall = np.nonzero((txb[1:] == 0) & (txb[:-1] == 1))[0] + 1
    for c in tfall: hit.add(f"tx_done_p{pre[c - 1]}")
    b2b = [c for c in tfall if (c + 1 < n and txb[c + 1]) or (c + 2 < n and txb[c + 2])]
    for c in b2b: hit.add(f"tx_b2b_p{pre[c - 1]}")
    # 4 khung b2b liên tiếp (giữa hai lần b2b không có lần tx_busy rơi nào khác)
    fset = list(tfall); run = 0; bs = set(b2b)
    for c in fset:
        run = run + 1 if c in bs else 0
        if run >= 4: hit.add("tx_b2b_x4")
    for c in _rise(mv): hit.add(f"rx_done_p{pre[c - 1]}")
    if mv[0]: hit.add(f"rx_done_p{pre[0]}")
    for c in np.nonzero(ferr)[0]: hit.add(f"rx_ferr_p{pre[max(c - 1, 0)]}")
    for c in np.nonzero(ovr)[0]: hit.add(f"rx_ovr_p{pre[max(c - 1, 0)]}")
    acc = np.nonzero((sv == 1) & (sr == 1))[0]
    dlv = np.nonzero((mv == 1) & (mr == 1))[0]
    for k, v in DATA.items():
        if np.any(sd[acc] == v): hit.add(f"tx_data_{k}")
        if np.any(md[dlv] == v): hit.add(f"rx_data_{k}")
    st = (sv == 1) & (sr == 0); run = 0
    for x in st:
        run = run + 1 if x else 0
        if run >= 8: hit.add("tx_stall_8"); break
    if np.any((sr == 1) & (txb == 1)): hit.add("tx_ready_while_busy")
    # 2 overrun trong khi m_tvalid giữ liên tục 1
    ov = np.nonzero(ovr)[0]
    for a, b in zip(ov[:-1], ov[1:]):
        if np.all(mv[a:b + 1] == 1) and not np.any(dlv[(dlv >= a) & (dlv < b)].size): hit.add("rx_ovr_x2"); break
    # frame error rồi một byte tốt, giữa đó không có lỗi khác
    fe = np.nonzero(ferr)[0]; rises = _rise(mv)
    for a in fe:
        nxt = rises[rises > a]
        if len(nxt) and not np.any((ovr | ferr)[a + 1:nxt[0] + 1]): hit.add("rx_ferr_then_ok"); break
    if np.any((ovr == 1) & (ferr == 1)): hit.add("rx_ovr_and_ferr")
    run = 0
    for v, r in zip(mv, mr):
        run = run + 1 if (v and not r) else 0
        if run >= 100: hit.add("rx_hold_100"); break
    if np.any((mv[1:] == 1) & (mv[:-1] == 0) & (mr[1:] == 1)) or (mv[0] and mr[0]): hit.add("rx_ready_on_rise")
    # rx_busy rơi mà không có byte mới / frame error / overrun trong cửa sổ [-1, +2]
    for c in np.nonzero((rxb[1:] == 0) & (rxb[:-1] == 1))[0] + 1:
        w = slice(max(c - 1, 0), min(c + 3, n))
        newb = np.any((mv[w][1:] == 1) & (mv[w][:-1] == 0)) if mv[w].size > 1 else False
        if not (newb or np.any(ferr[w]) or np.any(ovr[w])): hit.add("rx_false_start"); break
    # break: frame error khi rxd đã thấp liên tục >= 10 bit time
    for c in fe:
        L = 80 * int(pre[max(c - 1, 0)]); a = c - L
        if a >= 0 and np.all(rxe[a:c] == 0): hit.add("rx_break"); break
    if np.any((rxb == 1) & (mv == 1)): hit.add("rx_busy_while_valid")
    if np.any((txb == 1) & (rxb == 1)): hit.add("txrx_busy")
    # loopback: byte nhận được bằng byte đã gửi gần nhất (đang ở chế độ loop)
    lb = 0; last_tx = None; ai = 0
    for c in rises:
        while ai < len(acc) and acc[ai] < c: last_tx = int(sd[acc[ai]]); ai += 1
        if loop[c - 1] and last_tx is not None and int(md[c]) == last_tx:
            hit.add("loop_byte"); lb += 1
            if lb >= 3: hit.add("loop_x3")
        else: lb = 0
    ch = np.nonzero(pre[1:] != pre[:-1])[0] + 1
    for c in ch:
        if txb[c] or rxb[c]: hit.add("cfg_change_busy")
        else: hit.add("cfg_change_idle")
    return hit


# ---------------- scoreboard: mô hình tham chiếu mức giao dịch, viết theo README của IP ----------------
# Đặc tả (README): khung = start 0, DATA_WIDTH bit dữ liệu LSB trước, stop 1; 1 bit = 8*prescale chu kỳ;
# truyền AXI-Stream khi tvalid & tready; overrun: byte mới tới khi byte cũ chưa được đọc -> xung overrun;
# stop bit sai -> xung frame_error, bỏ byte. Các điểm README không nói rõ, ghi rõ cách hiểu (chọn SAU khi đọc RTL):
#   (a) khi overrun, thanh ghi giữ byte MỚI (byte cũ bị bỏ);
#   (b) byte mới tới đúng chu kỳ byte cũ đang được đọc: chấp nhận cả có và không có xung overrun
#       (RTL gốc báo overrun trong trường hợp này, xem docs/IP_MA_NGUON_MO.md);
#   (c) không so thời điểm từng chu kỳ: lấy mẫu giữa bit, sự kiện RX được phép lệch trong cửa sổ [-1, +4] chu kỳ;
#   (d) prescale đổi giữa khung, hoặc tín hiệu rxd đổi sát điểm lấy mẫu: README nói cần tránh -> ngừng
#       kiểm tra hướng đó từ khung này (không tính là lỗi).
W0, W1 = 3, 2          # cửa sổ ổn định quanh điểm lấy mẫu giữa bit: [s-W0, s+W1]


def _tx_check(I, O, n):
    pre, txd, txb = I["pre"], O["txd"], O["txb"]
    sv, sr, sd = O["sv"][:n], O["sr"][:n], O["sd"][:n]
    acc = np.nonzero((sv == 1) & (sr == 1))[0]
    frames = []; c = 0; stop = n; ai = 0
    while c < n:
        if txd[c] == 1: c += 1; continue
        t0 = c; p = int(pre[t0]); end = t0 + 80 * p + 3
        if end >= n or np.any(pre[t0:end] != p): stop = t0; break
        bits = []
        for k in range(10):
            s_ = t0 + 4 * p + 8 * p * k; w = txd[s_ - W0:s_ + W1 + 1]
            if np.any(w != w[0]): return s_
            bits.append(int(w[0]))
        if bits[0] != 0 or bits[9] != 1: return t0
        byte = sum(b << i for i, b in enumerate(bits[1:9]))
        if ai >= len(acc) or not (t0 - 1 <= acc[ai] <= t0) or int(sd[acc[ai]]) != byte: return t0
        ai += 1
        if np.any(txb[t0:t0 + 76 * p + 1] == 0): return t0        # busy phải giữ suốt khung
        frames.append((t0 - 1, t0 + 80 * p + 3))
        c = t0 + 76 * p + 1
    # byte đã bắt tay nhưng không thấy khung (trước điểm dừng kiểm tra)
    if ai < len(acc) and acc[ai] < min(stop, n) - 1 - 80 * 8 - 4: return int(acc[ai])
    # tx_busy chỉ được bật trong khung
    j = 0
    for c in np.nonzero(txb[:min(stop, n)] == 1)[0]:
        while j < len(frames) and frames[j][1] < c: j += 1
        if j >= len(frames) or not (frames[j][0] <= c <= frames[j][1]): return int(c)
    return -1


def _rx_ref(I, O, n):
    """Bộ thu tham chiếu chuẩn trên rxd thực tế. Trả về (sự kiện [(chu kỳ dự kiến, loại, dữ liệu)],
    điểm lấy mẫu cần rx_busy=1, chu kỳ ngừng kiểm tra)."""
    pre, rxe = I["pre"], O["rxe"]
    ev, samp = [], []; c = 0
    while c < n:
        if rxe[c] == 1: c += 1; continue
        t0 = c; p = int(pre[t0]); s0 = t0 + 4 * p
        if s0 + W1 + 1 > n or np.any(pre[t0:min(s0 + 72 * p + W1 + 1, n)] != p): return ev, samp, t0
        w = rxe[s0 - W0:s0 + W1 + 1]
        if np.any(w != w[0]): return ev, samp, t0
        if w[0] == 1: c = s0 + 1; continue            # start giả: bỏ qua
        bits = []
        for k in range(1, 10):
            s_ = s0 + 8 * p * k
            if s_ + W1 + 1 > n: return ev, samp, t0
            w = rxe[s_ - W0:s_ + W1 + 1]
            if np.any(w != w[0]): return ev, samp, t0
            bits.append(int(w[0]))
        samp += [s0 + 8 * p * k for k in range(9)]
        st = s0 + 72 * p
        if bits[8] == 1: ev.append((st, "byte", sum(b << i for i, b in enumerate(bits[:8]))))
        else: ev.append((st, "ferr", 0))
        c = st + 1
    return ev, samp, n


def check(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim)
    e = _tx_check(I, O, n)
    if e >= 0: return e
    mv, mr, md, ovr, ferr, rxb = O["mv"], I["mr"], O["md"], O["ovr"], O["ferr"], O["rxb"]
    ev, samp, stop = _rx_ref(I, O, n)
    lim = min(stop + 2, n)
    # giao thức AXI phía master của IP: tvalid giữ tới khi bắt tay, tdata không đổi trừ khi có byte mới (overrun)
    for c in range(1, lim):
        if mv[c - 1] and not mr[c - 1]:
            if not mv[c]: return c
            if md[c] != md[c - 1] and not ovr[c]: return c
    # sự kiện của IP
    got = []
    for c in range(lim):
        if ferr[c]: got.append((c, "ferr", 0))
        newb = ovr[c] or (mv[c] and (c == 0 or not mv[c - 1] or mr[c - 1]))
        if newb:
            if not mv[c]: return c
            got.append((c, "byte", int(md[c])))
    exp = [x for x in ev if x[0] + 4 < lim]
    k = 0
    for (c, t, d) in got:
        if k >= len(ev): return c                     # sự kiện thừa
        ec, et, ed = ev[k]
        if not (ec - 1 <= c <= ec + 4) or t != et or d != ed: return c
        k += 1
    if k < len(exp): return exp[k][0]                 # thiếu sự kiện
    # overrun: byte mới khi byte trước chưa được đọc
    bytes_ = [c for (c, t, _) in got if t == "byte"]
    for a, b in zip([None] + bytes_[:-1], bytes_):
        if a is None:
            if ovr[b]: return b
            continue
        rd = np.nonzero((mv[a:b] == 1) & (mr[a:b] == 1))[0] + a
        if len(rd) == 0 and not ovr[b]: return b
        if len(rd) and rd[0] <= b - 2 and ovr[b]: return b
    for s_ in samp:
        if s_ < lim and not rxb[s_]: return s_
    return -1


# ---------------- sinh stimulus có ràng buộc (knob) ----------------
KNOBS = {"pre": ["rand", 0, 1, 2, 3, 4, 5, 6, 7], "pre_chg": ["none", "gap", "any"],
         "p_tx": [0.0, 0.005, 0.05, 1.0], "tx_mode": ["random", "periodic"], "data": ["rand", "special"],
         "rx_mode": ["idle", "frames", "b2b", "loop"], "p_err": [0.0, 0.05, 0.3],
         "p_ready": [0.0, 0.01, 0.2, 1.0], "len": [500, 2000, 6000]}
DEFAULT = dict(pre="rand", pre_chg="none", p_tx=0.005, tx_mode="random", data="rand", rx_mode="frames", p_err=0.05,
               p_ready=0.2, len=2000)
SPECIAL = list(DATA.values())


def _byte(k, rng):
    return int(SPECIAL[rng.integers(4)]) if k["data"] == "special" and rng.random() < 0.7 else int(rng.integers(256))


def gen(k, rng):
    n = k["len"]
    p0 = int(rng.integers(8)) if k["pre"] == "rand" else int(k["pre"])
    pre = np.full(n, p0, np.int64)
    if k["pre_chg"] == "any":
        for c in sorted(rng.integers(1, n, size=max(1, n // 700))): pre[c:] = int(rng.integers(8))
    req = (rng.random(n) < k["p_tx"]).astype(np.int64)
    if k["tx_mode"] == "periodic" and k["p_tx"] > 0:   # lưu lượng tuần hoàn: chu kỳ ~ 1 khung + lệch nhỏ
        T = 80 * (p0 + 1) + int(rng.integers(-2, 7)); req[:] = 0; req[int(rng.integers(0, 10))::T] = 1
    data = np.array([_byte(k, rng) for _ in range(n)], np.int64)
    mr = (rng.random(n) < k["p_ready"]).astype(np.int64)
    rxd = np.ones(n, np.int64); loop = np.zeros(n, np.int64)
    m = k["rx_mode"]
    if m == "loop":
        loop[:] = 1
    elif m in ("frames", "b2b"):
        c = int(rng.integers(0, 20))
        while c < n:
            p = int(pre[c]) + 1; B = 8 * p; r = rng.random()
            if r < k["p_err"] / 2:                       # xung start giả ngắn hơn nửa bit
                L = int(rng.integers(1, max(2, 4 * p - 4))); rxd[c:c + L] = 0; c += L + int(rng.integers(B, 3 * B))
                continue
            if r < k["p_err"] * 2 / 3:                   # break: giữ thấp 12-25 bit
                L = int(rng.integers(12, 26)) * B; rxd[c:c + L] = 0; c += L + int(rng.integers(B, 3 * B))
                continue
            b = _byte(k, rng)
            bits = [0] + [(b >> i) & 1 for i in range(8)] + [0 if rng.random() < k["p_err"] else 1]
            f = np.repeat(np.array(bits, np.int64), B); rxd[c:c + len(f)] = f[:n - c]; c += len(f)
            gap = int(rng.integers(0, 3)) if m == "b2b" else int(rng.integers(B, 6 * B))
            if bits[-1] == 0: gap = max(gap, B)          # sau stop sai: trả line về 1 ít nhất 1 bit
            c += gap
            if k["pre_chg"] == "gap" and rng.random() < 0.15 and c < n: pre[c:] = int(rng.integers(8))
    return pack(req, data, mr, rxd, loop, pre)


FIELD_MASKS = [0x1, 0x1fe, 0x200, 0x400, 0x800, 0x7000]
