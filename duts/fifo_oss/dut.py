"""IP5 (mã nguồn mở): axis_fifo của Alex Forencich (github.com/alexforencich/verilog-axis, commit 48ff7a7,
giấy phép MIT, xem duts/fifo_oss/LICENSE_UPSTREAM), cấu hình FIFO khung (FRAME_FIFO=1), DEPTH=16, 8 bit,
tlast + tuser (đánh dấu khung lỗi), bỏ khung quá dài và khung lỗi, có pause. RTL gốc giữ nguyên trong upstream/.

Thứ tự viết (ghi lại cho trung thực, xem docs/IP_MA_NGUON_MO.md):
  1. Coverage plan (BINS, DEPS, coverage()) viết TRƯỚC khi đọc thân RTL, chỉ dựa vào README, chú thích tham số
     và danh sách cổng.
  2. Sau đó mới đọc RTL để cấy lỗi và viết scoreboard; bin unreachable xác định sau bằng formal (không sửa BINS).
  3. Tất cả được commit trước khi chạy seed đánh giá 3000-3019.
"""
import numpy as np

NAME, TOP, NOUT = "fifo_oss", "fifo_oss_top", 2
D = 16
BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {"BUG_1": "khung dài đúng 16 bị coi là quá dài", "BUG_2": "khung lỗi 1 từ không bị bỏ",
             "BUG_3": "thiếu cờ good_frame khi từ cuối = 0x00", "BUG_4": "status_depth sai khi đầy",
             "BUG_5": "thiếu cờ overflow khi đầu ra đang đọc", "BUG_6": "khung quá dài + lỗi làm bỏ luôn khung sau",
             "BUG_7": "pause có hiệu lực giữa khung", "BUG_8": "đọc + nhận từ cuối khi gần đầy làm mất từ",
             "BUG_9": "khung tốt sau 2 khung lỗi liên tiếp (sâu)", "BUG_10": ">= 3 khung trong FIFO và FIFO đầy (sâu)",
             "BUG_11": "khung quá dài đúng 17 từ có cờ lỗi (sâu)", "BUG_12": "tuser của từ giữa khung bị xóa"}


# input word : [0]s_req [8:1]s_data [9]s_last [10]s_user (đánh dấu khung lỗi) [11]m_tready [12]pause_req
#   s_req đi vào bộ phát AXI-Stream của wrapper: giữ tvalid/tdata/tlast/tuser tới khi bắt tay.
# out0: [0]s_tready [1]s_tvalid [9:2]s_tdata [10]s_tlast [11]s_tuser [12]m_tvalid [20:13]m_tdata [21]m_tlast
#       [22]m_tuser [23]status_overflow [24]status_bad_frame [25]status_good_frame [26]pause_ack
# out1: [4:0]status_depth [9:5]status_depth_commit
def pack(req, data, last, user, mr, pause):
    return (req | (data << 1) | (last << 9) | (user << 10) | (mr << 11) | (pause << 12)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(req=v & 1, data=(v >> 1) & 0xff, last=(v >> 9) & 1, user=(v >> 10) & 1, mr=(v >> 11) & 1,
                pause=(v >> 12) & 1)


def unpack_out(o):
    a = np.asarray(o[:, 0], dtype=np.int64); b = np.asarray(o[:, 1], dtype=np.int64)
    return dict(sr=a & 1, sv=(a >> 1) & 1, sd=(a >> 2) & 0xff, sl=(a >> 10) & 1, su=(a >> 11) & 1,
                mv=(a >> 12) & 1, md=(a >> 13) & 0xff, ml=(a >> 21) & 1, mu=(a >> 22) & 1,
                ovf=(a >> 23) & 1, bad=(a >> 24) & 1, good=(a >> 25) & 1, pack_=(a >> 26) & 1,
                dep=b & 0x1f, com=(b >> 5) & 0x1f)


# ---------------- coverage plan (CHỐT trước khi đọc thân RTL, không sửa sau đó) ----------------
FLEN = ["1", "2_7", "8_15", "16"]
BINS = ([f"depth_{k}" for k in range(D + 1)] + [f"commit_{k}" for k in range(D + 1)] +
        [f"flen_{x}" for x in FLEN] +
        ["drop_oversize", "drop_bad", "good_frame", "oversize_len_17", "bad_len_1",
         "in_stall", "in_stall_8", "out_stall_mid", "pause_ack", "pause_mid_frame", "pause_while_empty",
         "good_after_bad", "bad_after_ovf", "ovf_then_good", "inout_same", "inout_full",
         "out_b2b", "frames_stored_3",
         "good_and_bad", "ovf_and_good", "out_gap_in_frame", "commit_gt_depth"])

DEPS = {f"depth_{k}": [f"depth_{k-1}"] for k in range(1, D + 1)}
DEPS.update({f"commit_{k}": [f"commit_{k-1}", f"depth_{k}"] for k in range(1, D + 1)})
DEPS.update({"flen_1": ["good_frame"], "flen_2_7": ["good_frame"], "flen_8_15": ["commit_8"],
             "flen_16": ["commit_16"], "drop_oversize": ["depth_16"], "oversize_len_17": ["drop_oversize"],
             "bad_len_1": ["drop_bad"], "in_stall": ["depth_16"], "in_stall_8": ["in_stall"],
             "out_stall_mid": ["flen_2_7"], "pause_mid_frame": ["pause_ack", "flen_2_7"],
             "pause_while_empty": ["pause_ack"], "good_after_bad": ["drop_bad"],
             "bad_after_ovf": ["drop_oversize", "drop_bad"], "ovf_then_good": ["drop_oversize"],
             "inout_full": ["inout_same", "depth_16"], "out_b2b": ["frames_stored_3"],
             "frames_stored_3": ["good_frame"], "good_and_bad": ["good_frame", "drop_bad"],
             "ovf_and_good": ["drop_oversize", "good_frame"], "out_gap_in_frame": ["flen_2_7"],
             "commit_gt_depth": ["commit_1"]})

UNREACHABLE = {"good_and_bad", "ovf_and_good", "commit_gt_depth", "out_gap_in_frame"}   # PDR: formal/fifo_oss_unreach.v


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim); hit = set()
    if n == 0: return hit
    sr, sv, sl, su = O["sr"][:n], O["sv"][:n], O["sl"][:n], O["su"][:n]
    mv, ml, mr = O["mv"][:n], O["ml"][:n], I["mr"]
    ovf, bad, good, pa = O["ovf"], O["bad"], O["good"], O["pack_"]
    dep, com = O["dep"], O["com"]
    for k in np.unique(dep):
        if k <= D: hit.add(f"depth_{k}")
    for k in np.unique(com):
        if k <= D: hit.add(f"commit_{k}")
    if np.any(ovf): hit.add("drop_oversize")
    if np.any(bad): hit.add("drop_bad")
    if np.any(good): hit.add("good_frame")
    if np.any(good & bad): hit.add("good_and_bad")
    if np.any(ovf & good): hit.add("ovf_and_good")
    if np.any(com > dep): hit.add("commit_gt_depth")
    ih = (sv == 1) & (sr == 1); oh = (mv == 1) & (mr == 1)
    # độ dài khung ở đầu ra (khung tốt được đọc ra)
    L = 0; inframe = False
    for c in range(n):
        if mv[c] and inframe and not oh[c - 1] and not mv[c - 1]: pass
        if c > 0 and inframe and not mv[c]: hit.add("out_gap_in_frame")
        if oh[c]:
            L += 1; inframe = True
            if ml[c]:
                hit.add("flen_1" if L == 1 else "flen_2_7" if L < 8 else "flen_8_15" if L < D else "flen_16" if L == D else "flen_17p")
                L = 0; inframe = False
                if c + 1 < n and mv[c + 1]: hit.add("out_b2b")
        if mv[c] and not mr[c] and L > 0: hit.add("out_stall_mid")
    hit.discard("flen_17p")
    # độ dài khung ở đầu vào + trạng thái pulse sau khung
    L = 0; ev = []
    for c in range(n):
        if ih[c]:
            L += 1
            if sl[c]:
                # pulse trạng thái xuất hiện trong vài chu kỳ sau từ cuối khung
                w = slice(c, min(c + 4, n + 1))
                if np.any(ovf[w]) and L == D + 1: hit.add("oversize_len_17")
                if np.any(bad[w]) and L == 1: hit.add("bad_len_1")
                L = 0
    for c in range(n + 1):
        if ovf[c]: ev.append("o")
        if bad[c]: ev.append("b")
        if good[c]: ev.append("g")
    for a, b in zip(ev[:-1], ev[1:]):
        if a == "b" and b == "g": hit.add("good_after_bad")
        if a == "o" and b == "b": hit.add("bad_after_ovf")
        if a == "o" and b == "g": hit.add("ovf_then_good")
    st = (sv == 1) & (sr == 0); run = 0
    for x in st:
        run = run + 1 if x else 0
        if run >= 1: hit.add("in_stall")
        if run >= 8: hit.add("in_stall_8"); break
    if np.any(ih & oh): hit.add("inout_same")
    if np.any(ih & oh & (dep[:n] == D)): hit.add("inout_full")
    pr = I["pause"]
    if np.any(pa[:n]): hit.add("pause_ack")
    # pause yêu cầu khi đang giữa khung đầu ra, ack chỉ đến sau tlast
    L = 0
    for c in range(n):
        if pr[c] and L > 0 and not pa[c]: hit.add("pause_mid_frame")
        if oh[c]: L = 0 if ml[c] else L + 1
    if np.any(pa[:n] & (dep[:n] == 0)): hit.add("pause_while_empty")
    # số khung trọn vẹn đang nằm trong FIFO: good pulse - tlast đã đọc
    stored = np.cumsum(good[:n]) - np.cumsum(oh & (ml == 1))
    if np.any(stored >= 3): hit.add("frames_stored_3")
    return hit


# ---------------- scoreboard: mô hình tham chiếu mức giao dịch, viết theo README + chú thích tham số ----------------
# Đặc tả dùng: FIFO khung (store-and-forward): khung chỉ ra đầu ra sau khi nhận đủ (tlast); khung dài hơn DEPTH bị bỏ
# + xung status_overflow; khung có tuser=1 ở từ cuối bị bỏ + xung status_bad_frame; khung tốt -> xung status_good_frame;
# m_axis_tvalid không rơi giữa khung; pause chỉ có hiệu lực giữa các khung (FRAME_PAUSE), khi pause_ack=1 thì
# m_axis_tvalid=0; s_axis_tready=0 chỉ khi FIFO đầy (status_depth = DEPTH).
# Cách hiểu chọn SAU khi đọc RTL: xung trạng thái xuất hiện 1 chu kỳ sau bắt tay của từ cuối (cho phép trễ 1-2);
# status_depth trễ 1 chu kỳ và tính cả từ đã nạp vào tầng pipeline đầu ra nên chỉ kiểm tra cận.
def check(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim)
    sr, sv, sd, sl, su = (O[k][:n] for k in ("sr", "sv", "sd", "sl", "su"))
    mv, md, ml, mu = O["mv"], O["md"], O["ml"], O["mu"]; mr = I["mr"]
    ovf, bad, good, pa, dep, com = O["ovf"], O["bad"], O["good"], O["pack_"], O["dep"], O["com"]
    # mô hình: tách khung ở đầu vào
    exp_words = []; exp_pulse = []; cur = []
    for c in np.nonzero((sv == 1) & (sr == 1))[0]:
        cur.append((int(sd[c]), int(sl[c]), int(su[c])))
        if sl[c]:
            if len(cur) > D: exp_pulse.append((c, "o"))
            elif su[c]: exp_pulse.append((c, "b"))
            else:
                exp_pulse.append((c, "g")); exp_words += [(w, c) for w in cur]
            cur = []
    # xung trạng thái: đúng loại, đúng thứ tự, trễ 1-2 chu kỳ
    got = [(c, t) for c in range(n + 1) for t, a in (("o", ovf), ("b", bad), ("g", good)) if a[c]]
    k = 0
    for (c, t) in got:
        if k >= len(exp_pulse): return c
        ec, et = exp_pulse[k]
        if t != et or not (ec + 1 <= c <= ec + 2): return c
        k += 1
    if k < len(exp_pulse) and exp_pulse[k][0] + 2 <= n: return exp_pulse[k][0]
    # dữ liệu đầu ra: đúng thứ tự từ của các khung tốt, chỉ ra sau khi khung nhận đủ
    oh = np.nonzero((mv[:n] == 1) & (mr == 1))[0]
    if len(oh) > len(exp_words): return int(oh[len(exp_words)])
    for i, c in enumerate(oh):
        (w, tl, tu), cl = exp_words[i]
        if (int(md[c]), int(ml[c]), int(mu[c])) != (w, tl, tu) or c <= cl: return int(c)
    # giao thức đầu ra: tvalid giữ tới khi bắt tay, không rơi giữa khung; dữ liệu không đổi khi chờ
    inframe = False
    for c in range(n):
        if c > 0 and mv[c - 1] and not mr[c - 1]:
            if not mv[c] or md[c] != md[c - 1] or ml[c] != ml[c - 1]: return c
        if inframe and not mv[c]: return c
        if mv[c] and mr[c]: inframe = not ml[c]
        if pa[c] and mv[c]: return c
        if c > 0 and pa[c] and not pa[c - 1] and inframe: return c
    # trạng thái: cận của depth, commit <= depth, backpressure chỉ khi đầy
    if np.any(dep > D) or np.any(com > dep): return int(np.nonzero((dep > D) | (com > dep))[0][0])
    for c in range(1, n):
        if sv[c] and not sr[c] and not sr[c - 1] and dep[c] != D: return c
    return -1


# ---------------- sinh stimulus có ràng buộc (knob) ----------------
KNOBS = {"flen": ["short", "mid", "full", "long", "mix"], "p_bad": [0.0, 0.1, 0.5], "p_umid": [0.0, 0.2],
         "p_in": [0.3, 0.7, 1.0], "p_ready": [0.05, 0.3, 0.7, 1.0], "ready_mode": ["random", "bursty"],
         "p_pause": [0.0, 0.01, 0.1], "data": ["rand", "special"], "len": [200, 800, 3000]}
DEFAULT = dict(flen="mix", p_bad=0.1, p_umid=0.0, p_in=0.7, p_ready=0.7, ready_mode="random", p_pause=0.0,
               data="rand", len=800)
FL = {"short": (1, 4), "mid": (2, 16), "full": (14, 19), "long": (17, 31), "mix": (1, 31)}


def gen(k, rng):
    n = k["len"]
    data = rng.integers(0, 256, n) if k["data"] == "rand" else rng.choice([0x00, 0xff, 0x01, 0xfe], n)
    last = np.zeros(n, np.int64); user = (rng.random(n) < k["p_umid"]).astype(np.int64)
    req = (rng.random(n) < k["p_in"]).astype(np.int64)
    # khung theo thứ tự các chu kỳ có req (bộ phát của wrapper bỏ qua req khi đang giữ từ cũ)
    idx = np.nonzero(req)[0]; i = 0; lo, hi = FL[k["flen"]]
    while i < len(idx):
        L = int(rng.integers(lo, hi)); j = min(i + L, len(idx)) - 1
        last[idx[j]] = 1; user[idx[j]] = int(rng.random() < k["p_bad"]); i = j + 1
    if k["ready_mode"] == "bursty":
        mr = np.zeros(n, np.int64); c = 0; on = False
        while c < n:
            L = int(rng.integers(5, 60)); mr[c:c + L] = on; c += L; on = not on if rng.random() < 0.9 else on
        mr &= (rng.random(n) < max(k["p_ready"], 0.5)).astype(np.int64)
    else:
        mr = (rng.random(n) < k["p_ready"]).astype(np.int64)
    pause = np.zeros(n, np.int64)
    if k["p_pause"] > 0:
        c = 0
        while c < n:
            if rng.random() < k["p_pause"]:
                L = int(rng.integers(3, 40)); pause[c:c + L] = 1; c += L
            else: c += 1
    return pack(req, data, last, user, mr, pause)


FIELD_MASKS = [0x1, 0x1fe, 0x200, 0x400, 0x800, 0x1000]
