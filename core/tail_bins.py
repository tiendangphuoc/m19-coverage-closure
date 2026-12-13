"""Phân tích bin đuôi (bổ sung sau khi chấm thử, KHÔNG thuộc thiết kế chốt trước): chạy lại đúng các lần chạy của
kiểm định xác nhận 50 seed (5000-5049) cho FIFO và CACHE, ghi chu kỳ lần đầu chạm từng bin. Mỗi lần chạy được đối chiếu
với results/confirm50/<ip>.json (chu kỳ tới 100% và số bin phủ cuối phải trùng) để chắc chắn là cùng lần chạy.
Ghi results/tail/<ip>.json và results/tail/TAIL.md. Dùng: python core/tail_bins.py [ip,...] [số luồng]"""
import sys, os, json, importlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "tail")
METHODS = ["Proposed", "Abl-noDiff", "Uniform-v3", "CRT-RandKnob"]
IPS = sys.argv[1].split(",") if len(sys.argv) > 1 else ["fifo", "cache"]
NJ = int(sys.argv[2]) if len(sys.argv) > 2 else 2


def job(a):
    ip, m, s, B = a
    dut = importlib.import_module(f"duts.{ip}.dut")
    r = runner.run(dut, m, s, B, keep_tests=False)
    c = r["curve"]; i = (c[:, 1] >= r["reach"]).nonzero()[0]
    return dict(ip=ip, method=m, seed=s, t100=int(c[i[0], 0]) if len(i) else None, final=int(c[-1, 1]),
                first={b: int(v) for b, v in r["first"].items()})


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for ip in IPS:
        ref = json.load(open(os.path.join(ROOT, "results", "confirm50", f"{ip}.json")))
        B = ref["budget"]; refd = {(r["method"], r["seed"]): r for r in ref["runs"]}
        seeds = sorted({r["seed"] for r in ref["runs"]})
        with Pool(NJ) as p:
            res = p.map(job, [(ip, m, s, B) for m in METHODS for s in seeds], chunksize=1)
        bad = [(r["method"], r["seed"]) for r in res
               if r["t100"] != refd[(r["method"], r["seed"])]["t100"][0] or r["final"] != refd[(r["method"], r["seed"])]["final"]]
        dut = importlib.import_module(f"duts.{ip}.dut")
        json.dump(dict(ip=ip, budget=B, reach=sorted(set(dut.BINS) - dut.UNREACHABLE), deps=dut.DEPS,
                       mismatch=bad, runs=res), open(os.path.join(OUT, f"{ip}.json"), "w"))
        print(ip, "lần chạy:", len(res), "lệch so với confirm50:", len(bad), flush=True)
