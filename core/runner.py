"""Chạy một phương pháp với ngân sách chu kỳ cố định; ghi đường coverage và test đã sinh."""
import time, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import sim
from methods import strategies as S


def make(method, dut, ctx, rng):
    if method == "CRT": return S.CRT(dut, ctx, rng)
    if method == "Uniform": return S.Targeted(dut, ctx, rng, target="uniform", bandit=False, name="Uniform")
    if method == "DirectFuzz": return S.DirectFuzz(dut, ctx, rng)
    if method == "RFUZZ": return S.DirectFuzz(dut, ctx, rng, directed=False)
    if method == "Proposed": return S.Targeted(dut, ctx, rng)
    if method == "Abl-noDiff": return S.Targeted(dut, ctx, rng, target="uniform", name=method)
    if method == "Abl-noDeps": return S.Targeted(dut, ctx, rng, frontier=False, use_deps=False, name=method)
    if method == "Abl-noBandit": return S.Targeted(dut, ctx, rng, bandit=False, name=method)
    if method == "Abl-noPrefix":
        m = S.Targeted(dut, ctx, rng, name=method); m.prefix_cut = False; return m
    raise ValueError(method)


BACKEND = os.environ.get("SIM_BACKEND", "verilator")   # verilator | icarus | modelsim


def _simulate(dut, exe, tests):
    if BACKEND == "verilator":
        return sim.run(exe, tests, dut.NOUT)
    return sim.run_text(dut.NAME, tests, dut.NOUT, BACKEND)


def run(dut, method, seed, budget, batch=20, keep_tests=True):
    exe = sim.build(dut.NAME, dut.TOP) if BACKEND == "verilator" else None
    rng = np.random.default_rng(seed)
    ctx = S.Ctx(dut)
    m = make(method, dut, ctx, rng)
    reach = set(dut.BINS) - dut.UNREACHABLE
    cyc = 0; t0 = time.time(); t_sim = 0.0
    curve = []; tests_all = []
    while cyc < budget and not reach <= ctx.covered:
        tests = m.propose(batch)
        ts = time.time(); tr = _simulate(dut, exe, tests); t_sim += time.time() - ts
        hits, news = [], []
        for s, t in zip(tests, tr):
            h = dut.coverage(s, t) & set(dut.BINS)
            news.append(ctx.add(h)); hits.append(h)
            cyc += len(s)
            curve.append((cyc, len(ctx.covered & reach), time.time() - t0))
        m._new = news; m._traces = tr
        m.update(tests, hits)
        if keep_tests: tests_all += tests
    return dict(method=method, seed=seed, curve=np.array(curve), covered=ctx.covered,
                reach=len(reach), tests=tests_all, wall=time.time() - t0, t_sim=t_sim,
                missing=sorted(reach - ctx.covered))
