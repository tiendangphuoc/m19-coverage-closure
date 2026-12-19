"""Chạy một phương pháp với ngân sách chu kỳ cố định; ghi đường coverage và test đã sinh."""
import time, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import sim
from methods import strategies as S


# Cấu hình v3 (chốt trên seed tinh chỉnh 100-111 TRƯỚC khi chạy seed đánh giá 2000-2019, xem core/tune_v3.py):
# đồ thị phụ thuộc dùng để chấm điểm mục tiêu (phạt độ sâu 0.5^d + giá trị mở khóa), ràng buộc học từ bin hiếm nhất đã phủ.
P3 = dict(frontier=False, depth_w=0.5, mix=1.0)


def make(method, dut, ctx, rng):
    if method == "CRT": return S.CRT(dut, ctx, rng)
    # Bổ sung sau khi chấm thử báo cáo: CRT với knob ngẫu nhiên mỗi test (baseline CRT mạnh hơn)
    if method == "CRT-RandKnob": return S.CRTRandKnob(dut, ctx, rng)
    if method == "Uniform": return S.Targeted(dut, ctx, rng, target="uniform", bandit=False, name="Uniform")
    if method == "DirectFuzz": return S.DirectFuzz(dut, ctx, rng)
    if method == "RFUZZ": return S.DirectFuzz(dut, ctx, rng, directed=False)
    if method == "Proposed": return S.Targeted(dut, ctx, rng, **P3)
    if method == "Var-UCB1": return S.Targeted(dut, ctx, rng, name=method, selector="ucb", **P3)
    if method == "Var-NearMiss": return S.Targeted(dut, ctx, rng, name=method, eta=0.3, **P3)
    if method == "Abl-noDiff": return S.Targeted(dut, ctx, rng, target="uniform", name=method, **P3)
    if method == "Abl-noDeps": return S.Targeted(dut, ctx, rng, frontier=False, use_deps=False, name=method)
    if method == "Abl-noBandit": return S.Targeted(dut, ctx, rng, bandit=False, name=method, **P3)
    if method == "Abl-noPrefix":
        m = S.Targeted(dut, ctx, rng, name=method, **P3); m.prefix_cut = False; return m
    # Bổ sung SAU khi đã xem seed 2000-2019: Uniform trên cùng bộ máy v3 (chỉ khác cách chọn mục tiêu và bandit)
    if method == "Uniform-v3": return S.Targeted(dut, ctx, rng, target="uniform", bandit=False, name=method, **P3)
    # Thí nghiệm cơ chế (docs/KIEM_DINH_CO_CHE.md, thêm sau khi chấm thử): mix=0 để mục tiêu điều khiển ràng buộc và tiền tố
    if method == "Coupled-Diff": return S.Targeted(dut, ctx, rng, name=method, frontier=False, depth_w=0.5, mix=0.0)
    if method == "Coupled-Uniform":
        return S.Targeted(dut, ctx, rng, target="uniform", name=method, frontier=False, depth_w=0.5, mix=0.0)
    if method == "Proposed-v2": return S.Targeted(dut, ctx, rng, name=method)   # bản cũ (chỉ nhắm bin biên)
    raise ValueError(method)


BACKEND = os.environ.get("SIM_BACKEND", "verilator")   # verilator | icarus | modelsim | uvm


def _simulate(dut, exe, tests):
    """Trả về (trace, coverage). coverage = None nghĩa là tính bằng dut.coverage() Python trên trace;
    với backend uvm, coverage lấy từ coverage collector SystemVerilog của môi trường UVM."""
    if BACKEND == "verilator":
        return sim.run(exe, tests, dut.NOUT), None
    if BACKEND == "uvm":   # môi trường UVM (uvm/): mỗi batch là một lần chạy UVM
        tr, _sb, cov, _log = sim.run_uvm(dut.NAME, tests, dut.NOUT, full=True)
        return tr, cov
    return sim.run_text(dut.NAME, tests, dut.NOUT, BACKEND), None


def run(dut, method, seed, budget, batch=20, keep_tests=True):
    exe = sim.build(dut.NAME, dut.TOP) if BACKEND == "verilator" else None
    rng = np.random.default_rng(seed)
    ctx = S.Ctx(dut)
    m = make(method, dut, ctx, rng)
    reach = set(dut.BINS) - dut.UNREACHABLE
    cyc = 0; t0 = time.time(); t_sim = 0.0
    curve = []; tests_all = []; first = {}   # first: bin -> chu kỳ (cuối test) lần đầu chạm, chỉ để phân tích
    while cyc < budget and not reach <= ctx.covered:
        tests = m.propose(batch)
        ts = time.time(); tr, cov = _simulate(dut, exe, tests); t_sim += time.time() - ts
        hits, news = [], []
        for i, (s, t) in enumerate(zip(tests, tr)):
            h = (cov[i] if cov is not None else dut.coverage(s, t)) & set(dut.BINS)
            news.append(ctx.add(h)); hits.append(h)
            cyc += len(s)
            for b in news[-1]: first[b] = cyc
            curve.append((cyc, len(ctx.covered & reach), time.time() - t0))
        m._new = news; m._traces = tr
        m.update(tests, hits)
        if keep_tests: tests_all += tests
    return dict(method=method, seed=seed, curve=np.array(curve), covered=ctx.covered,
                reach=len(reach), tests=tests_all, wall=time.time() - t0, t_sim=t_sim,
                missing=sorted(reach - ctx.covered), first=first)
