"""IP1: FIFO đồng bộ 32 phần tử. Mô hình tham chiếu, scoreboard, coverage plan, sinh stimulus."""
import numpy as np

NAME, TOP, NOUT = "fifo", "fifo", 1
D = 32
BUGS = [f"BUG_{i}" for i in range(1, 13)]
BUG_CLASS = {  # phân loại lỗi cấy
    "BUG_1": "điều kiện biên (full)", "BUG_2": "so sánh ngưỡng", "BUG_3": "so sánh ngưỡng",
    "BUG_4": "đồng thời push/pop", "BUG_5": "reset/flush", "BUG_6": "wrap con trỏ",
    "BUG_7": "cờ lỗi", "BUG_8": "ưu tiên flush/clr_err",
    "BUG_9": "ngưỡng tối đa (sâu)", "BUG_10": "chuỗi push+pop dài khi full (sâu)",
    "BUG_11": "flush xóa cờ", "BUG_12": "ngưỡng almost-empty cao (sâu)"}


def pack(push, pop, flush, clr, din, af, ae):
    return (push | (pop << 1) | (flush << 2) | (clr << 3) | (din << 4) | (af << 12) | (ae << 17)).astype(np.uint32)


def unpack_in(v):
    v = np.asarray(v, dtype=np.int64)
    return dict(push=v & 1, pop=(v >> 1) & 1, flush=(v >> 2) & 1, clr=(v >> 3) & 1,
                din=(v >> 4) & 0xff, af=(v >> 12) & 0x1f, ae=(v >> 17) & 0x1f)


def unpack_out(o):
    o = np.asarray(o[:, 0], dtype=np.int64)
    return dict(dout=o & 0xff, full=(o >> 8) & 1, empty=(o >> 9) & 1, af=(o >> 10) & 1,
                ae=(o >> 11) & 1, ovf=(o >> 12) & 1, udf=(o >> 13) & 1, cnt=(o >> 14) & 0x3f)


# ---------------- mô hình tham chiếu + scoreboard ----------------
def check(stim, trace):
    """So từng chu kỳ với mô hình tham chiếu. Trả về số chu kỳ lỗi đầu tiên hoặc -1."""
    I = unpack_in(stim); O = unpack_out(trace)
    q = []; ovf = udf = 0
    n = len(stim)
    for c in range(n + 1):
        af = int(I["af"][c]) if c < n else 0
        ae = int(I["ae"][c]) if c < n else 0
        cnt = len(q)
        exp = (q[0] if q else None, int(cnt == D), int(cnt == 0), int(cnt >= af + 1),
               int(cnt <= ae), ovf, udf, cnt)
        got = (int(O["dout"][c]), int(O["full"][c]), int(O["empty"][c]), int(O["af"][c]),
               int(O["ae"][c]), int(O["ovf"][c]), int(O["udf"][c]), int(O["cnt"][c]))
        if (exp[0] is not None and exp[0] != got[0]) or exp[1:] != got[1:]:
            return c
        if c == n:
            break
        push, pop, fl, clr, din = (int(I[k][c]) for k in ("push", "pop", "flush", "clr", "din"))
        if fl:
            q = []
            if clr: ovf = udf = 0
            continue
        do_pop = pop and cnt > 0
        do_push = push and (cnt < D or do_pop)
        nq = q[1:] if do_pop else q
        if do_push: nq = nq + [din]
        if clr: ovf = udf = 0
        else:
            if push and not do_push: ovf = 1
            if pop and cnt == 0: udf = 1
        q = nq
    return -1


# ---------------- coverage plan (đóng băng) ----------------
OPS = ["idle", "push", "pop", "pushpop", "flush"]
REG = ["empty", "low", "high", "full"]
BINS = ([f"cnt_{k}" for k in range(D + 1)] +
        [f"op_{o}@{r}" for o in OPS for r in REG] +
        ["af_rise", "af_fall", "ae_rise", "ae_fall", "ovf_set", "udf_set", "clr_while_err",
         "flush_while_err"] +
        [f"af_cfg_{k}" for k in range(D)] + [f"ae_cfg_{k}" for k in range(D)] + [f"af_rise_cfg_{k}" for k in range(D)] +
        ["af_and_ae", "drain_full_to_empty", "pushpop_full_x8", "wrap_3x", "ovf_and_udf",
         "full_and_empty", "ovf_not_full"])
# Bin không thể đạt (đã chứng minh bằng formal, xem formal/): báo cáo riêng
UNREACHABLE = {"ae_cfg_0", "full_and_empty", "ovf_not_full"}

# Đồ thị phụ thuộc trạng thái (tiền điều kiện) do người viết coverage plan khai báo
DEPS = {f"cnt_{k}": [f"cnt_{k-1}"] for k in range(1, D + 1)}
for o in OPS:
    DEPS[f"op_{o}@low"] = ["cnt_1"]; DEPS[f"op_{o}@high"] = [f"cnt_{D//2}"]; DEPS[f"op_{o}@full"] = [f"cnt_{D}"]
DEPS.update({"af_rise": ["cnt_1"], "af_fall": ["af_rise"], "ae_rise": ["ae_fall"], "ae_fall": ["cnt_1"],
             "ovf_set": [f"cnt_{D}"], "clr_while_err": ["ovf_set"], "flush_while_err": ["ovf_set"],
             "drain_full_to_empty": [f"cnt_{D}"], "pushpop_full_x8": ["op_pushpop@full"],
             "wrap_3x": ["cnt_8"], "ovf_and_udf": ["ovf_set", "udf_set"], "af_and_ae": ["cnt_2"],
             "full_and_empty": [f"cnt_{D}"], "ovf_not_full": ["ovf_set"]})
for k in range(D):
    DEPS[f"af_rise_cfg_{k}"] = [f"af_cfg_{k}"]
    DEPS[f"af_cfg_{k}"] = [f"cnt_{k+1}"]
    DEPS[f"ae_cfg_{k}"] = [f"cnt_{max(k,1)}"]


def coverage(stim, trace):
    I = unpack_in(stim); O = unpack_out(trace)
    n = len(stim)
    cnt = O["cnt"][:n]; full = O["full"][:n]; empty = O["empty"][:n]
    af = O["af"][:n]; ae = O["ae"][:n]; ovf = O["ovf"]; udf = O["udf"]
    hit = set()
    for k in np.unique(O["cnt"]):
        if k <= D: hit.add(f"cnt_{k}")
    op = np.where(I["flush"] == 1, 4, np.where(I["push"] & I["pop"], 3,
                  np.where(I["pop"] == 1, 2, np.where(I["push"] == 1, 1, 0))))
    reg = np.where(cnt == 0, 0, np.where(cnt == D, 3, np.where(cnt >= D // 2, 2, 1)))
    for a, b in set(zip(op.tolist(), reg.tolist())):
        hit.add(f"op_{OPS[a]}@{REG[b]}")
    AF = O["af"]; AE = O["ae"]
    if np.any((AF[1:] == 1) & (AF[:-1] == 0)): hit.add("af_rise")
    if np.any((AF[1:] == 0) & (AF[:-1] == 1)): hit.add("af_fall")
    if np.any((AE[1:] == 1) & (AE[:-1] == 0)): hit.add("ae_rise")
    if np.any((AE[1:] == 0) & (AE[:-1] == 1)): hit.add("ae_fall")
    if np.any((ovf[1:] == 1) & (ovf[:-1] == 0)): hit.add("ovf_set")
    if np.any((udf[1:] == 1) & (udf[:-1] == 0)): hit.add("udf_set")
    err = (ovf[:n] | udf[:n]) == 1
    if np.any(err & (I["clr"] == 1) & (I["flush"] == 0)): hit.add("clr_while_err")
    if np.any(err & (I["flush"] == 1)): hit.add("flush_while_err")
    for k in np.unique(I["af"][af == 1]): hit.add(f"af_cfg_{k}")
    for k in np.unique(I["ae"][(ae == 1) & (cnt > 0)]): hit.add(f"ae_cfg_{k}")
    rise = np.zeros(n, dtype=bool); rise[1:] = (af[1:] == 1) & (af[:-1] == 0)
    for k in np.unique(I["af"][rise & (I["af"] == np.roll(I["af"], 1))]): hit.add(f"af_rise_cfg_{k}")
    if np.any((af == 1) & (ae == 1)): hit.add("af_and_ae")
    if np.any((full == 1) & (empty == 1)): hit.add("full_and_empty")
    if np.any((ovf[1:n+1] == 1) & (ovf[:n] == 0) & (full == 0)): hit.add("ovf_not_full")
    if np.any(ovf[:n] & udf[:n]): hit.add("ovf_and_udf")
    # chuỗi: full -> empty không flush
    seen_full = False
    pp = 0; pushes = 0
    fl = I["flush"]; pu = I["push"]; po = I["pop"]
    for c in range(n):
        if fl[c]:
            seen_full = False; pushes = 0; pp = 0; continue
        if full[c]: seen_full = True
        elif empty[c] and seen_full: hit.add("drain_full_to_empty"); seen_full = False
        if full[c] and pu[c] and po[c]:
            pp += 1
            if pp >= 4: hit.add("pushpop_full_x8")
        else: pp = 0
        if pu[c] and (not full[c] or po[c]):
            pushes += 1
            if pushes >= 3 * D + 1: hit.add("wrap_3x")
    return hit


# ---------------- sinh stimulus có ràng buộc (knob) ----------------
KNOBS = {
    "p_push":  [0.1, 0.3, 0.5, 0.7, 0.9],
    "p_pop":   [0.1, 0.3, 0.5, 0.7, 0.9],
    "p_flush": [0.0, 0.002, 0.01, 0.05],
    "p_clr":   [0.0, 0.01, 0.05],
    "cfg":     ["rand_test", "rand_cycle", "low", "high"],
    "burst":   [0, 1],
    "len":     [100, 400, 1600],
}
DEFAULT = dict(p_push=0.5, p_pop=0.5, p_flush=0.01, p_clr=0.01, cfg="rand_test", burst=0, len=400)


def gen(knobs, rng):
    n = knobs["len"]
    pp, pq = knobs["p_push"], knobs["p_pop"]
    if knobs["burst"]:  # pha nạp/xả luân phiên, mỗi pha 20-60 chu kỳ
        ph = np.zeros(n, dtype=bool); c = 0; s = True
        while c < n:
            L = rng.integers(20, 61); ph[c:c + L] = s; c += L; s = not s
        p1 = np.where(ph, max(pp, pq), min(pp, pq)); p2 = np.where(ph, min(pp, pq), max(pp, pq))
    else:
        p1, p2 = pp, pq
    push = (rng.random(n) < p1).astype(np.int64); pop = (rng.random(n) < p2).astype(np.int64)
    fl = (rng.random(n) < knobs["p_flush"]).astype(np.int64)
    clr = (rng.random(n) < knobs["p_clr"]).astype(np.int64)
    din = rng.integers(0, 256, n)
    m = knobs["cfg"]
    if m == "rand_test":
        af = np.full(n, rng.integers(D)); ae = np.full(n, rng.integers(D))
    elif m == "rand_cycle":
        af = rng.integers(0, D, n); ae = rng.integers(0, D, n)
    elif m == "low":
        af = np.full(n, rng.integers(0, 8)); ae = np.full(n, rng.integers(0, 8))
    else:
        af = np.full(n, rng.integers(24, D)); ae = np.full(n, rng.integers(24, D))
    return pack(push, pop, fl, clr, din, af, ae)


# toán tử mutation mức chu kỳ, giữ định dạng input hợp lệ
FIELD_MASKS = [0x1, 0x2, 0x4, 0x8, 0xff0, 0x1f000, 0x3e0000]
