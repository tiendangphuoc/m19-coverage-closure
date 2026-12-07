"""IP6 (mã nguồn mở): bộ điều khiển instruction cache của lõi Ibex (lowRISC, github.com/lowRISC/ibex,
commit 743aa1a, giấy phép Apache-2.0, xem duts/cache_oss/LICENSE_UPSTREAM). Cấu hình mặc định: 4 KB, 2 way,
dòng 64 bit, 4 fill buffer, không ECC. RTL gốc giữ nguyên trong upstream/. RAM tag/data và bộ nhớ lệnh
nằm trong wrapper môi trường (cache_oss_top.sv), không thuộc IP.

Thứ tự viết (ghi lại cho trung thực, xem docs/IP_MA_NGUON_MO.md):
  1. Coverage plan (BINS, DEPS, coverage()) viết TRƯỚC khi đọc RTL, chỉ dựa vào tài liệu
     doc/03_reference/icache.rst (mục "Detailed behaviour") và danh sách cổng.
  2. Sau đó mới đọc RTL để cấy lỗi; bin unreachable xác định sau bằng formal (không sửa BINS).
  3. Tất cả được commit trước khi chạy seed đánh giá 3000-3019.
"""
import numpy as np

NAME, TOP, NOUT = "cache_oss", "cache_oss_top", 4
ERR_HI = 0xF   # vùng địa chỉ 0xF000-0xFFFF: bộ nhớ trả lỗi bus (instr_err_i)


# input word: [0]req [1]branch [2]ready [3]gnt (cho phép grant) [4]rv (cho phép trả dữ liệu) [5]enable
#             [6]inval [21:7]addr[15:1] (đích nhảy, căn nửa từ)
# out0: rdata_o ; out1: addr_o ; out3: instr_addr_o
# out2: [0]valid [1]err [2]err_plus2 [3]instr_req [4]instr_gnt [5]instr_rvalid [6]instr_err [7]busy
#       [9:8]tag_req [10]tag_write [12:11]data_req [13]data_write [14]ecc_error [22:15]tag_addr
def pack(req, br, rdy, gnt, rv, en, inv, addr):
    return (req | (br << 1) | (rdy << 2) | (gnt << 3) | (rv << 4) | (en << 5) | (inv << 6) |
            (((addr >> 1) & 0x7fff) << 7)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(req=v & 1, br=(v >> 1) & 1, rdy=(v >> 2) & 1, gnt=(v >> 3) & 1, rv=(v >> 4) & 1,
                en=(v >> 5) & 1, inv=(v >> 6) & 1, addr=((v >> 7) & 0x7fff) << 1)


def unpack_out(o):
    o = np.asarray(o, dtype=np.int64); s = o[:, 2]
    return dict(rdata=o[:, 0], addr=o[:, 1], iaddr=o[:, 3], valid=s & 1, err=(s >> 1) & 1, errp2=(s >> 2) & 1,
                ireq=(s >> 3) & 1, ignt=(s >> 4) & 1, irv=(s >> 5) & 1, ierr=(s >> 6) & 1, busy=(s >> 7) & 1,
                treq=(s >> 8) & 3, twe=(s >> 10) & 1, dreq=(s >> 11) & 3, dwe=(s >> 13) & 1, ecc=(s >> 14) & 1,
                taddr=(s >> 15) & 0xff)


# ---------------- coverage plan (CHỐT trước khi đọc RTL, không sửa sau đó) ----------------
OFF = [0, 2, 4, 6]
BINS = (["alloc_way0", "alloc_way1", "inval_write"] + [f"alloc_idx_{k}" for k in range(8)] +
        ["out_comp", "out_uncomp_aligned", "out_uncomp_unaligned", "out_uncomp_crossline",
         "err_o", "err_plus2", "err_comp",
         "branch_while_valid", "branch_during_fill"] + [f"br_off_{k}" for k in OFF] +
        [f"os_{k}" for k in range(1, 5)] +
        ["req_low_stop", "out_disabled", "inval_busy", "out_during_inval", "hit_first"] +
        [f"hit_first_off_{k}" for k in OFF] +
        ["hit_under_miss", "stall_8", "gnt_wait_4", "rvalid_b2b4", "alloc_same_index_x3", "enable_toggle_busy",
         "busy_low_outstanding", "valid_drop"])

DEPS = {"alloc_way1": ["alloc_way0"], "alloc_same_index_x3": ["alloc_way1"],
        "hit_first": ["alloc_way0"], "hit_under_miss": ["hit_first"],
        "err_plus2": ["err_o", "out_uncomp_unaligned"], "err_comp": ["err_o"],
        "out_uncomp_crossline": ["out_uncomp_unaligned"], "out_during_inval": ["inval_write"],
        "inval_busy": ["inval_write"], "branch_during_fill": ["os_1"], "busy_low_outstanding": ["os_1"],
        "valid_drop": ["branch_while_valid"]}
for k in OFF: DEPS[f"hit_first_off_{k}"] = ["hit_first", f"br_off_{k}"]
for k in range(2, 5): DEPS[f"os_{k}"] = [f"os_{k-1}"]
for k in range(8): DEPS[f"alloc_idx_{k}"] = ["alloc_way0"]

UNREACHABLE = set()   # xác định SAU bằng formal (formal/cache_oss_unreach.sv)


def _outstanding(O, n):
    g = O["ignt"][:n] & O["ireq"][:n]
    return np.concatenate([[0], np.cumsum(g - O["irv"][:n])])   # trước chu kỳ c


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim); hit = set()
    if n == 0: return hit
    v, rd, err, ep2 = O["valid"][:n], O["rdata"][:n], O["err"][:n], O["errp2"][:n]
    a = O["addr"][:n]; br, rdy, req, en, inv = I["br"], I["rdy"], I["req"], I["en"], I["inv"]
    hs = (v == 1) & (rdy == 1) & (br == 0)
    dw = (O["dwe"][:n] == 1); dreq = O["dreq"][:n]; taddr = O["taddr"][:n]
    alloc = np.nonzero(dw & (dreq != 0))[0]
    for c in alloc:
        if dreq[c] & 1: hit.add("alloc_way0")
        if dreq[c] & 2: hit.add("alloc_way1")
        hit.add(f"alloc_idx_{taddr[c] >> 5}")
    ivw = (O["twe"][:n] == 1) & (O["treq"][:n] == 3)
    if np.any(ivw): hit.add("inval_write")
    from collections import Counter
    if alloc.size and max(Counter(taddr[alloc].tolist()).values()) >= 3: hit.add("alloc_same_index_x3")
    for c in np.nonzero(hs)[0]:
        r = int(rd[c]); A = int(a[c])
        if err[c]:
            hit.add("err_o")
            if ep2[c]: hit.add("err_plus2")
            if (r & 3) != 3 and not ep2[c]: hit.add("err_comp")
            continue
        if (r & 3) != 3: hit.add("out_comp")
        elif A % 4 == 0: hit.add("out_uncomp_aligned")
        else:
            hit.add("out_uncomp_unaligned")
            if A % 8 == 6: hit.add("out_uncomp_crossline")
    if np.any((br == 1) & (v == 1) & (rdy == 0)): hit.add("branch_while_valid")
    os_ = _outstanding(O, n)
    if np.any((br == 1) & (os_[:n] > 0)): hit.add("branch_during_fill")
    for c in np.nonzero(br)[0]: hit.add(f"br_off_{int(I['addr'][c]) % 8}")
    for k in range(1, 5):
        if np.any(os_ >= k): hit.add(f"os_{k}")
    if np.any((O["busy"][:n] == 0) & (os_[:n] > 0)): hit.add("busy_low_outstanding")
    # req hạ khi bus đang bận, sau đó bus ngừng hẳn (không còn instr_req) trong khi req vẫn thấp
    run = 0
    for c in range(1, n):
        run = run + 1 if not req[c] else 0
        if run == 20 and O["ireq"][c - 19] and not O["ireq"][c] and os_[c] == 0: hit.add("req_low_stop"); break
    if np.any(hs & (en == 0)): hit.add("out_disabled")
    if np.any((inv == 1) & (os_[:n] > 0)): hit.add("inval_busy")
    ivc = np.nonzero(ivw)[0]
    for c in np.nonzero(hs)[0]:
        j = np.searchsorted(ivc, c)
        if 0 < j < len(ivc) and c - ivc[j - 1] <= 4 and ivc[j] - c <= 4: hit.add("out_during_inval"); break
    # branch -> lệnh đầu tiên không có grant nào trên bus (lấy từ cache)
    bc = np.nonzero(br)[0]
    for i, c0 in enumerate(bc):
        c1 = bc[i + 1] if i + 1 < len(bc) else n
        h = np.nonzero(hs[c0 + 1:c1])[0]
        if not len(h): continue
        f = c0 + 1 + h[0]
        if err[f]: continue
        if not np.any(O["ignt"][c0:f + 1] & O["ireq"][c0:f + 1]):
            hit.add("hit_first"); hit.add(f"hit_first_off_{int(I['addr'][c0]) % 8}")
            if os_[f] > 0: hit.add("hit_under_miss")
    run = 0
    for x in (v == 1) & (rdy == 0) & (br == 0):
        run = run + 1 if x else 0
        if run >= 8: hit.add("stall_8"); break
    run = 0
    for x in (O["ireq"][:n] == 1) & (O["ignt"][:n] == 0):
        run = run + 1 if x else 0
        if run >= 4: hit.add("gnt_wait_4"); break
    run = 0
    for x in O["irv"][:n]:
        run = run + 1 if x else 0
        if run >= 4: hit.add("rvalid_b2b4"); break
    if np.any((en[1:] != en[:-1]) & (O["busy"][1:n] == 1)): hit.add("enable_toggle_busy")
    # valid rơi mà không có bắt tay/branch, khi chưa có lỗi nào được trả từ lần branch gần nhất
    errseen = False
    for c in range(n - 1):
        if br[c]: errseen = False
        if hs[c] and err[c]: errseen = True
        if v[c] and not rdy[c] and not br[c] and not v[c + 1] and not errseen: hit.add("valid_drop"); break
    return hit
