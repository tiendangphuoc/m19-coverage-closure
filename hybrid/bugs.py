"""Lỗi cấy bắt được bằng các test chạy TỚI LÚC đóng coverage (hoặc hết ngân sách). Seed 7000-7019, 4 IP có lỗi cấy.
Chạy lại đúng cấu hình của exp.py và kiểm t100 trùng. Dùng: python hybrid/bugs.py [luồng] [số seed] [ip,..]"""
import sys, os, json, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multiprocessing import Pool
from hybrid import method, exp
from core import bugeval, sim
IPS = ["fifo", "cache", "uart", "uart_oss"]; MS = ["CRT-RandKnob", "Proposed", "HyCov"]; R = os.path.join(sim.ROOT, "results", "hybrid")
def bld(a): sim.build(a[0], importlib.import_module(f"duts.{a[0]}.dut").TOP, a[1])
def job(a):
    ip, m, s = a; dut = importlib.import_module(f"duts.{ip}.dut"); r = method.run(dut, m, s, exp.BUDGET.get(ip, 600000), keep=True)
    old = [x for x in json.load(open(f"{R}/{ip}.json"))["runs"] if x["method"] == m and x["seed"] == s][0]
    ts, c = [], 0
    for t in r["tests"]:
        ts.append(t); c += len(t)
        if r["t100"] and c >= r["t100"]: break
    b = bugeval.evaluate(dut, ts); return dict(ip=ip, method=m, seed=s, same=old["t100"] == r["t100"], t100=r["t100"], bugs=b)
if __name__ == "__main__":
    nj = int(sys.argv[1]); n = int(sys.argv[2]); IPS = sys.argv[3].split(",") if len(sys.argv) > 3 else IPS
    with Pool(nj) as p:
        p.map(bld, [(ip, f"BUG_{i}") for ip in IPS for i in range(1, 13)])
        res = p.map(job, [(ip, m, s) for ip in IPS for s in range(7000, 7000 + n) for m in MS], chunksize=1)
    json.dump(res, open(f"{R}/bugs_{'_'.join(IPS)}.json", "w"))
    print("trùng t100:", sum(r["same"] for r in res), "/", len(res))
    for ip in IPS:
        print(ip, {m: round(sum(sum(v is not None for v in r["bugs"].values()) for r in res if r["ip"] == ip and r["method"] == m) / n, 2) for m in MS})
