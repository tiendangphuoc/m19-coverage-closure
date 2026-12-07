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


# input word : [0]s_tvalid [8:1]s_tdata [9]m_tready [10]rxd [11]loop (rxd = txd) [14:12]pre
# output word: [0]txd [1]tx_busy [2]rx_busy [3]s_tready [4]m_tvalid [12:5]m_tdata [13]overrun
#              [14]frame_error [15]rxd thực tế đi vào IP (sau bộ chọn loopback)
def pack(sv, sd, mr, rxd, loop, pre):
    return (sv | (sd << 1) | (mr << 9) | (rxd << 10) | (loop << 11) | (pre << 12)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(sv=v & 1, sd=(v >> 1) & 0xff, mr=(v >> 9) & 1, rxd=(v >> 10) & 1, loop=(v >> 11) & 1,
                pre=((v >> 12) & 7) + 1)


def unpack_out(o):
    o = np.asarray(o[:, 0], dtype=np.int64)
    return dict(txd=o & 1, txb=(o >> 1) & 1, rxb=(o >> 2) & 1, sr=(o >> 3) & 1, mv=(o >> 4) & 1,
                md=(o >> 5) & 0xff, ovr=(o >> 13) & 1, ferr=(o >> 14) & 1, rxe=(o >> 15) & 1)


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
UNREACHABLE = set()


def _rise(x):
    return np.nonzero((x[1:] == 1) & (x[:-1] == 0))[0] + 1


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim); hit = set()
    if n == 0: return hit
    pre = I["pre"]
    txb, rxb, mv, sr = O["txb"][:n], O["rxb"][:n], O["mv"][:n], O["sr"][:n]
    ovr, ferr, md, rxe = O["ovr"][:n], O["ferr"][:n], O["md"][:n], O["rxe"][:n]
    sv, mr, sd, loop = I["sv"], I["mr"], I["sd"], I["loop"]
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
