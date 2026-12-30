"""HyCov: đóng coverage lai mô phỏng + BMC gieo từ trạng thái (bản mẫu cho proposal Luận văn).

Vòng lặp: bộ sinh nền (của Đồ án 2) chạy như cũ. Khi STALL chu kỳ liên tiếp không có bin mới, chuyển sang một lượt BMC:
với từng bin chưa phủ b (tối đa MAXT bin/lượt, bin ít lần thất bại trước), lấy một test trong kho đã chạm tiền điều kiện của b
trên đồ thị phụ thuộc, cắt tại chu kỳ chạm (cơ chế cắt tiền tố của Đồ án 2), đọc trạng thái RTL ở đó, và hỏi bộ giải SAT
chuỗi input ngắn nhất-theo-cửa-sổ đưa từ trạng thái đó tới b. Lời giải được nối thành test và MÔ PHỎNG LẠI trên DUT gốc;
coverage chỉ tính bằng dut.coverage(). Bin thất bại nhiều lần phải chờ 2^(f-3)
lượt mới được thử lại, để không đốt thời gian giải. Chu kỳ mô phỏng lại tiền tố để đọc trạng thái cũng tính vào ngân sách.

start: 'deps' (tổ tiên trên đồ thị) | 'random' (bin đã phủ bất kỳ) | 'reset' (luôn từ reset, không gieo)."""
import time, os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from collections import defaultdict
from core import sim, runner
from methods import strategies as S
from hybrid.engine import Engine

BACK = [0, 4, 16, 64]          # lùi điểm cắt δ chu kỳ trước lúc chạm tiền điều kiện (theo số lần thất bại)
# HyCov-TS (thử nghiệm sơ bộ cho hướng mới): thay bảng cố định LEVELS/BACK bằng Thompson sampling trên 12 nhánh (K, δ);
# giá trị nhánh = xác suất thành công lấy mẫu từ Beta / căn bậc hai của (32 + K). Học chung cho mọi bin trong một lần chạy.
ARMS = [(K, d) for K in (32, 128, 1024) for d in BACK]
LOG = os.environ.get('HYLOG'); TAIL = int(os.environ.get('HYTAIL', 32))   # số chu kỳ chạy tiếp sau khi chạm bin (32 = bản chốt trước)
STALL, MAXT, LEVELS = 10000, 8, [(32, 2000), (128, 2000), (256, 2000), (1024, 5000)]   # (độ sâu K, giới hạn xung đột) theo số lần thất bại
CFG = {"HyCov": ("CRT-RandKnob", "deps"), "HyCov-v3": ("Abl-noDiff", "deps"), "HyCov-TS": ("CRT-RandKnob", "deps"),
       "HyCov-RandState": ("CRT-RandKnob", "random"), "HyCov-Reset": ("CRT-RandKnob", "reset")}


def run(dut, method, seed, budget, batch=5, eng=None, keep=False):
    if method not in CFG:                       # phương pháp Đồ án 2, dùng nguyên runner cũ
        r = runner.run(dut, method, seed, budget, keep_tests=keep)   # lô 20 test như Đồ án 2
        c = r["curve"]; i = (c[:, 1] >= r["reach"]).nonzero()[0]
        return dict(method=method, seed=seed, reach=r["reach"], final=int(c[-1, 1]), t100=int(c[i[0], 0]) if len(i) else None,
                    w100=float(c[i[0], 2]) if len(i) else None, wall=r["wall"], cycles=int(c[-1, 0]), missing=r["missing"],
                    curve=_thin(c), first=r["first"], tests=r["tests"])
    base, start = CFG[method]
    exe = sim.build(dut.NAME, dut.TOP); eng = eng or Engine(dut.NAME)
    rng = np.random.default_rng(seed); ctx = S.Ctx(dut); m = runner.make(base, dut, ctx, rng)
    reach = set(dut.BINS) - dut.UNREACHABLE          # để dừng và chấm điểm
    ix = {b: i for i, b in enumerate(dut.BINS)}; pool = defaultdict(list); fails = defaultdict(int); seen = set()
    cyc = 0; kept = []; t0 = time.time(); tf = 0.0; curve = []; stall = 0; first = {}; by = {}; log = []; a = None; nr = 0; ts_on = method == "HyCov-TS"; as_ = np.zeros(len(ARMS)); af_ = np.zeros(len(ARMS)); arm = 0; wait = defaultdict(int); q = dict(sat=0, unsat=0, limit=0, confirmed=0, calls=0)
    fh = S.Targeted.first_hit.__get__(type("X", (), dict(cut_cache={}, dut=dut))())

    def book(t, tr, src):
        nonlocal cyc
        h = dut.coverage(t, tr) & set(dut.BINS); new = ctx.add(h); cyc += len(t)
        if keep: kept.append(t)
        for b in h:
            if len(pool[b]) < 8: pool[b].append((t, tr))
        for b in new: first[b] = cyc; by[b] = src
        curve.append((cyc, len(ctx.covered & reach), time.time() - t0)); return h, new

    while cyc < budget and not reach <= ctx.covered:
        tests = m.propose(batch); trs = sim.run(exe, tests, dut.NOUT); hits, news = [], []
        for t, tr in zip(tests, trs):
            h, new = book(t, tr, "sim"); hits.append(h); news.append(new)
        m._new, m._traces = news, trs; m.update(tests, hits)
        stall = 0 if any(news) else stall + sum(map(len, tests))
        if stall < STALL or reach <= ctx.covered: continue
        stall = 0
        unc = [b for b in dut.BINS if b not in ctx.covered and b not in dut.UNREACHABLE]   # bin đã có chứng minh formal ở Đồ án 2
        nr += 1; unc = [b for b in unc if nr >= wait[b]]
        order = sorted(unc, key=lambda b: (fails[b], rng.random()))[:MAXT]
        for b in order:
            if b in ctx.covered or cyc >= budget: continue
            K, cl = LEVELS[min(fails[b], len(LEVELS) - 1)]; back = BACK[fails[b] % len(BACK)]
            if ts_on:
                arm = int(np.argmax([rng.beta(1 + as_[i], 1 + af_[i]) / (32 + ARMS[i][0]) ** 0.5 for i in range(len(ARMS))]))
                K, back = ARMS[arm]; cl = 5000 if K == 1024 else 2000
            stim = np.zeros(0, np.uint32)
            if start != "reset":
                src = S.ancestors_covered(b, dut.DEPS, ctx.covered) if start == "deps" else []
                src = src or sorted(ctx.covered)
                a = src[rng.integers(len(src))]; L = pool[a]
                if L: st, tr = L[rng.integers(len(L))]; stim = st[:max(0, fh(st, tr, a) - back)]
            ts = time.time(); n0 = eng.nsim
            state, _ = eng.replay(stim); cyc += eng.nsim - n0
            kn = {d: v[rng.integers(len(v))] for d, v in dut.KNOBS.items()}; kn["len"] = max(kn["len"], 64)
            fill = dut.gen(kn, rng)
            while len(fill) < K + TAIL: fill = np.concatenate([fill, dut.gen(kn, rng)])
            hv = stim[-1] if len(stim) else fill[0]      # trường cấu hình giữ đúng giá trị tại điểm cắt
            r, w = eng.bmc(state, ix[b], K, cl, fill, hv); tf += time.time() - ts; q["calls"] += 1; log.append((b, a if len(stim) else 'reset', len(stim), K, r, round(time.time() - ts, 3), cyc)); LOG and print(*log[-1], flush=True)
            if ts_on: as_[arm] += r > 0; af_[arm] += r <= 0
            if r <= 0: fails[b] += 1; wait[b] = nr + 2 ** max(0, fails[b] - 3); q["unsat" if r == 0 else "limit"] += 1; continue
            q["sat"] += 1
            t = np.concatenate([stim, w, fill[r:r + TAIL]]); tr = sim.run(exe, [t], dut.NOUT)[0]
            h, new = book(t, tr, "bmc")
            if b in h: q["confirmed"] += 1
            else: fails[b] += 1
    c = np.array(curve); i = (c[:, 1] >= len(reach)).nonzero()[0]
    return dict(method=method, seed=seed, reach=len(reach), final=int(c[-1, 1]), t100=int(c[i[0], 0]) if len(i) else None,
                w100=float(c[i[0], 2]) if len(i) else None, wall=time.time() - t0, t_formal=tf, cycles=cyc,
                missing=sorted(reach - ctx.covered), curve=_thin(c), first=first, by=by, q=q, log=log, tests=kept)


def _thin(c):
    """Giữ các điểm coverage thay đổi (và điểm cuối)."""
    c = np.asarray(c); k = np.r_[True, c[1:, 1] != c[:-1, 1]]; k[-1] = True
    return [[int(a), int(b), round(float(w), 4)] for a, b, w in c[k]]


if __name__ == "__main__":    # thử nhanh: python hybrid/method.py <ip> <method> <seed> <budget>
    ip, me, s, B = sys.argv[1:5]; d = importlib.import_module(f"duts.{ip}.dut")
    r = run(d, me, int(s), int(B)); r.pop("curve"); r.pop("first"); by = r.pop("by", {}); r.pop('log', 0); r.pop('tests', 0)
    print(r, "bmc bins:", [b for b, x in by.items() if x == "bmc"])
