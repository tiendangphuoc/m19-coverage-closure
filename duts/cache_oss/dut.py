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
BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {"BUG_1": "địa chỉ tăng sai sau lệnh 32 bit vắt dòng", "BUG_2": "err_plus2 sai khi lỗi ở nửa đầu",
             "BUG_3": "không dừng nạp khi req_i thấp", "BUG_4": "dòng có lỗi bus vẫn được ghi vào cache",
             "BUG_5": "branch vào giữa dòng khi cache tắt", "BUG_6": "so sánh tag bỏ qua bit địa chỉ 13",
             "BUG_7": "hit ở way 1 lấy nhầm nửa dữ liệu way 0 (tag có bit 11, 12 = 1)", "BUG_8": "fill buffer cũ vẫn xuất dữ liệu sau branch",
             "BUG_9": "lệnh vắt dòng, nửa sau từ cache hit (sâu)", "BUG_10": "4 fill buffer cùng bận (sâu)",
             "BUG_11": "thay thế khi cả 2 way đầy ghi nhầm way (sâu)", "BUG_12": "busy_o rơi khi còn yêu cầu bus"}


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

# Hai bin dưới là các bảo đảm trong mục "Detailed behaviour" của tài liệu (busy_o = 1 khi còn yêu cầu bus;
# valid_o giữ tới khi bắt tay hoặc branch). CHƯA chứng minh không giới hạn: formal/cache_oss.sh (sv2v + PDR) không hội tụ,
# chỉ loại được phản ví dụ dài tới 100 / 11 chu kỳ, với giả thiết branch_i ở chu kỳ đầu sau reset. Bằng chứng khác: đặc tả
# + scoreboard kiểm tra như assertion trên mọi lần mô phỏng + 0 lần chạm trong toàn bộ thí nghiệm. Xem docs/IP_MA_NGUON_MO.md.
UNREACHABLE = {"busy_low_outstanding", "valid_drop"}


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


# ---------------- bộ nhớ lệnh (giống hàm mem_word trong cache_oss_top.sv) ----------------
M32 = 0xffffffff


def mem_word(a):
    x = ((a & ~3) ^ 0x9e3779b9) & M32
    x ^= (x << 13) & M32; x ^= x >> 17; x ^= (x << 5) & M32
    x = (x * 0x2545F491) & M32
    return x ^ (x >> 15)


def is_err(a):
    return (a >> 12) == ERR_HI     # a < 0x10000 và a[15:12] = 0xF


# ---------------- scoreboard: mô hình tham chiếu mức giao dịch theo mục "Detailed behaviour" ----------------
# Kiểm tra: (1) sau branch tới A, các lệnh trả ra có addr_o = A, A+2/A+4... theo độ dài lệnh; (2) rdata đúng nội dung
# bộ nhớ (lệnh nén chỉ so 16 bit thấp); (3) err_o/err_plus2_o đúng vùng lỗi; sau lệnh lỗi không kiểm tra tới branch
# sau; (4) valid giữ và dữ liệu ổn định tới khi bắt tay hoặc branch; (5) busy_o = 1 khi còn yêu cầu bus chưa trả;
# (6) req_i thấp liên tục thì số grant mới không quá 8 (đủ hoàn tất các dòng đang nạp).
# Cách hiểu chọn SAU khi đọc RTL: lệnh nén ở nửa trên của từ có lỗi bus -> err_o, err_plus2_o = 0.
def _expect(A):
    W0 = A & ~3
    if is_err(W0): return dict(err=1, ep2=0, size=None)
    h = (mem_word(W0) >> (16 * ((A >> 1) & 1))) & 0xffff
    if (h & 3) != 3: return dict(err=0, ep2=0, size=2, lo=h)
    if A % 4 == 0: return dict(err=0, ep2=0, size=4, word=mem_word(W0))
    W1 = W0 + 4
    if is_err(W1): return dict(err=1, ep2=1, size=None)
    return dict(err=0, ep2=0, size=4, word=((mem_word(W1) & 0xffff) << 16) | h)


def check(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace); n = len(stim)
    v, rd, a, err, ep2 = O["valid"], O["rdata"], O["addr"], O["err"], O["errp2"]
    br, rdy, req = I["br"], I["rdy"], I["req"]
    exp_addr = None; errseen = True
    for c in range(n):
        if br[c]:
            exp_addr = int(I["addr"][c]); errseen = False; continue
        if errseen or exp_addr is None: continue
        if c > 0 and v[c - 1] and not rdy[c - 1] and not br[c - 1]:
            if not v[c] or a[c] != a[c - 1] or err[c] != err[c - 1]: return c
            if not err[c]:     # khi err_o = 1, rdata_o không xác định (theo tài liệu)
                if (rd[c - 1] & 3) == 3 and rd[c] != rd[c - 1]: return c
                if (rd[c] & 0xffff) != (rd[c - 1] & 0xffff): return c
        if v[c] and rdy[c]:
            A = int(a[c])
            if A != exp_addr: return c
            e = _expect(A)
            if int(err[c]) != e["err"]: return c
            if e["err"]:
                if int(ep2[c]) != e["ep2"]: return c
                errseen = True; continue
            r = int(rd[c])
            if e["size"] == 2 and (r & 0xffff) != e["lo"]: return c
            if e["size"] == 4 and r != e["word"]: return c
            exp_addr = (A + e["size"]) & M32
    os_ = _outstanding(O, n)
    bad = np.nonzero((O["busy"][:n] == 0) & (os_[:n] > 0))[0]
    if len(bad): return int(bad[0])
    g = (O["ignt"][:n] & O["ireq"][:n]); cnt = 0
    for c in range(n):
        if req[c]: cnt = 0; continue
        if c > 0 and not req[c - 1]: cnt += int(g[c])
        if cnt > 8: return c
    return -1


# ---------------- sinh stimulus có ràng buộc (knob) ----------------
# Vùng địa chỉ đích nhảy: near (1 KB, hay hit), wide (32 KB, gấp 8 lần cache: xung đột/thay thế), err (vùng lỗi bus)
KNOBS = {"region": ["near", "wide", "mix", "err"], "p_br": [0.002, 0.02, 0.1], "align": ["any", "line", "odd"],
         "p_rdy": [0.3, 0.8, 1.0], "p_gnt": [0.3, 0.8, 1.0], "p_rv": [0.2, 0.6, 1.0],
         "enable": ["on", "off", "toggle"], "p_inv": [0.0, 0.002, 0.02], "p_reqlow": [0.0, 0.005],
         "len": [300, 1500, 5000]}
DEFAULT = dict(region="mix", p_br=0.02, align="any", p_rdy=0.8, p_gnt=0.8, p_rv=0.6, enable="on", p_inv=0.0,
               p_reqlow=0.0, len=1500)


def _targets(k, rng, m):
    r = k["region"]
    near = rng.integers(0, 0x200, m) * 2
    wide = rng.integers(0, 0x4000, m) * 2
    errr = 0xEFF0 + rng.integers(0, 0x100, m) * 2
    if r == "near": t = near
    elif r == "wide": t = wide
    elif r == "err": t = np.where(rng.random(m) < 0.5, errr, near)
    else: t = np.where(rng.random(m) < 0.5, near, np.where(rng.random(m) < 0.8, wide, errr))
    if k["align"] == "line": t = t & ~7
    elif k["align"] == "odd": t = (t & ~7) | 6
    return t


def gen(k, rng):
    n = k["len"]
    br = (rng.random(n) < k["p_br"]).astype(np.int64); br[0] = 1
    addr = _targets(k, rng, n).astype(np.int64)
    req = np.ones(n, np.int64)
    if k["p_reqlow"] > 0:
        c = 1
        while c < n:
            if rng.random() < k["p_reqlow"]:
                L = int(rng.integers(10, 80)); req[c:c + L] = 0; br[min(c + L, n - 1)] = 1; c += L
            else: c += 1
    rdy = (rng.random(n) < k["p_rdy"]).astype(np.int64) & req    # lõi không đưa ready khi req thấp
    gnt = (rng.random(n) < k["p_gnt"]).astype(np.int64)
    rv = (rng.random(n) < k["p_rv"]).astype(np.int64)
    if k["enable"] == "on": en = np.ones(n, np.int64)
    elif k["enable"] == "off": en = np.zeros(n, np.int64)
    else:
        en = np.ones(n, np.int64); c = 0; on = 1
        while c < n:
            L = int(rng.integers(20, 300)); en[c:c + L] = on; c += L; on ^= 1
    inv = (rng.random(n) < k["p_inv"]).astype(np.int64)
    return pack(req, br, rdy, gnt, rv, en, inv, addr)


FIELD_MASKS = [0x1, 0x2, 0x4, 0x8, 0x10, 0x20, 0x40, 0x3fff80]
