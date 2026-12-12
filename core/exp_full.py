"""Thí nghiệm chính (M3): mọi IP × mọi phương pháp × seed 0..N-1 (seed đánh giá, không dùng để tinh chỉnh).
Lưu results/<ip>.json: đường coverage, mốc thời gian, lỗi cấy phát hiện. Dùng: python core/exp_full.py 10 600000"""
import sys, os, json, importlib, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner, bugeval

METHODS = os.environ.get("METHODS", "").split(",") if os.environ.get("METHODS") else ["CRT", "Uniform", "RFUZZ", "DirectFuzz", "Proposed", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix"]
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
BUDGET = int(sys.argv[2]) if len(sys.argv) > 2 else 600000
IPS = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else ["fifo", "cache", "uart"]
SEED0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1000   # seed đánh giá cuối, tách khỏi seed tinh chỉnh (100+)
OUT = os.environ.get("M19_RESULTS") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")   # M19_RESULTS: thư mục kết quả khác (sim/Makefile dùng results/local)
os.makedirs(OUT, exist_ok=True)

for ip in IPS:
    dut = importlib.import_module(f"duts.{ip}.dut")
    res = []
    for m in METHODS:
        for s in range(SEED0, SEED0 + NS):
            t0 = time.time()
            r = runner.run(dut, m, s, BUDGET)
            c = r["curve"]
            def t2(f):
                i = (c[:, 1] >= f * r["reach"]).nonzero()[0]
                return (int(c[i[0], 0]), float(c[i[0], 2])) if len(i) else (None, None)
            bugs = bugeval.evaluate(dut, r["tests"])
            # đường coverage lấy mẫu thưa để lưu
            idx = np.unique(np.searchsorted(c[:, 0], np.linspace(0, BUDGET, 121), side="left").clip(0, len(c) - 1))
            res.append(dict(method=m, seed=s, reach=r["reach"], final=int(c[-1, 1]),
                            t90=t2(.9), t95=t2(.95), t100=t2(1.0), wall=r["wall"], t_sim=r["t_sim"],
                            missing=r["missing"], bugs=bugs,
                            curve=[[int(c[i, 0]), int(c[i, 1])] for i in idx]))
            print(ip, m, s, res[-1]["final"], res[-1]["t100"], sum(v is not None for v in bugs.values()),
                  f"{time.time() - t0:.0f}s", flush=True)
        prev = os.path.join(OUT, f"{ip}.json")
        if os.environ.get("APPEND") and os.path.exists(prev):
            pd = json.load(open(prev))
            if pd.get("budget") != BUDGET:
                print(f"CẢNH BÁO: {prev} có ngân sách {pd.get('budget')} khác {BUDGET}; vẫn ghép nhưng so sánh sẽ không công bằng", flush=True)
            res_all = [r for r in pd["runs"] if r["method"] not in METHODS] + res
        else:
            res_all = res
            # không có APPEND: các phương pháp khác trong file cũ sẽ mất -> sao lưu file cũ một lần trước khi ghi đè
            if m == METHODS[0] and os.path.exists(prev):
                lost = sorted({r["method"] for r in json.load(open(prev))["runs"]} - set(METHODS))
                if lost:
                    os.replace(prev, prev + ".bak")
                    print(f"CẢNH BÁO: {prev} có {len(lost)} phương pháp không nằm trong METHODS ({', '.join(lost)}); "
                          f"đã sao lưu sang {prev}.bak. Dùng APPEND=1 để ghép thay vì ghi đè.", flush=True)
        json.dump(dict(ip=ip, budget=BUDGET, bins=len(dut.BINS), unreachable=sorted(dut.UNREACHABLE),
                       bug_class=dut.BUG_CLASS, runs=res_all), open(os.path.join(OUT, f"{ip}.json"), "w"))
