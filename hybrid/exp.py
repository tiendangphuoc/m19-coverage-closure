"""Thí nghiệm so sánh. Dùng: python hybrid/exp.py <thư mục ra> <seed đầu> <số seed> <luồng> [ip,..] [method,..]"""
import sys, os, json, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multiprocessing import Pool
from hybrid import method, engine
from core import sim
IPS = ["fifo", "cache", "uart", "uart_oss"]; BUDGET = {"uart_oss": 3000000}
METHODS = ["CRT-RandKnob", "Uniform-v3", "Proposed", "HyCov", "HyCov-v3", "HyCov-TS", "HyCov-RandState", "HyCov-Reset"]


def job(a):
    ip, m, s = a; dut = importlib.import_module(f"duts.{ip}.dut")
    r = method.run(dut, m, s, BUDGET.get(ip, 600000)); r["ip"] = ip; r.pop("tests", None); r["log"] = r.get("log", []); return r


if __name__ == "__main__":
    out, s0, n, nj = sys.argv[1], *map(int, sys.argv[2:5])
    ips = sys.argv[5].split(",") if len(sys.argv) > 5 else IPS; ms = sys.argv[6].split(",") if len(sys.argv) > 6 else METHODS
    os.makedirs(out, exist_ok=True)
    for ip in ips: sim.build(ip, importlib.import_module(f"duts.{ip}.dut").TOP); engine.build(ip)
    with Pool(nj) as p:
        for ip in ips:
            t = time.time(); res = p.map(job, [(ip, m, s) for s in range(s0, s0 + n) for m in ms], chunksize=1)
            json.dump(dict(ip=ip, budget=BUDGET.get(ip, 600000), seeds=[s0, s0 + n - 1], runs=res), open(os.path.join(out, ip + ".json"), "w"))
            print(ip, round(time.time() - t), "s", flush=True)
            import numpy as np; B = BUDGET.get(ip, 600000)
            for m in ms:
                r = [x for x in res if x["method"] == m]; t = [x["t100"] or B + 1 for x in r]
                print(f"  {m:16s} {sum(x <= B for x in t)}/{len(t)} med {np.median(t):.0f}  wall {np.median([x['wall'] for x in r]):.2f}s  formal {np.median([x.get('t_formal', 0) for x in r]):.2f}s")
