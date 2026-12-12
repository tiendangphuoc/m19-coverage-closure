"""Thí nghiệm nhiều seed với môi trường UVM làm simulator: mọi phương pháp (Proposed và baseline) × bộ seed
đánh giá như bản Verilator (2000..2000+NS-1) × các IP. Mỗi lô test là một lần chạy UVM (ModelSim nếu UVM_SIM=modelsim).

Với mỗi lần chạy (ip, phương pháp, seed):
  1. chạy vòng lặp đóng coverage, coverage mỗi test lấy từ coverage collector SV của môi trường UVM;
  2. chạy lại cùng seed trên luồng Verilator gốc (coverage tính bằng Python, vài giây) và so TOÀN BỘ đường coverage;
  3. so số chu kỳ tới 100% và số bin phủ cuối với kết quả đã nộp results/<ip>.json (cùng seed).
Mỗi lần chạy ghi một file <out>/runs/<ip>/<phương pháp>_<seed>.json ngay khi xong, nên bị ngắt (Ctrl+C, tắt máy)
thì chạy lại đúng lệnh cũ sẽ bỏ qua các lần đã xong và chạy tiếp. Cuối cùng ghi <out>/SUMMARY.md, summary.json.

Dùng:
  python uvm/run_multiseed_uvm.py --ips fifo,cache,uart --methods Proposed,CRT --ns 20 --seed0 2000 --out results/uvm_msim
  python uvm/run_multiseed_uvm.py ... --plan        chỉ in số lần chạy, số đã xong, ước tính thời gian
  python uvm/run_multiseed_uvm.py ... --summary     chỉ tổng hợp lại từ các lần đã xong
  --jobs N: chạy N lần song song (N tiến trình vsim cùng lúc; cần license cho phép)."""
import sys, os, json, importlib, time, argparse, hashlib, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from core import runner, sim

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINES = ["Proposed", "CRT", "CRT-RandKnob", "Uniform", "RFUZZ", "DirectFuzz"]
ALL = ["CRT", "CRT-RandKnob", "Uniform", "RFUZZ", "DirectFuzz", "Proposed", "Var-UCB1", "Var-NearMiss", "Abl-noDiff",
       "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix", "Proposed-v2", "Uniform-v3"]
# tốc độ đo trên ModelSim SE-64 2020.4 + WSL ngày 12/12 (make uvm-msim-closure-all), chỉ để ước tính thời gian
RATE = {"fifo": 6000, "cache": 5500, "uart": 3600}   # chu kỳ mô phỏng / giây


def sim_label():
    return "uvm-" + sim.UVM_SIM


def run_path(out, ip, m, s):
    return os.path.join(out, "runs", ip, f"{m}_{s}.json")


def t_reach(c, reach, f=1.0):
    i = np.nonzero(c[:, 1] >= f * reach)[0]
    return int(c[i[0], 0]) if len(i) else None


def one(job):
    """Chạy 1 (ip, phương pháp, seed) trên UVM và Verilator gốc, ghi file kết quả. Trả về dict tóm tắt."""
    ip, m, s, budget, out, ref = job
    dut = importlib.import_module(f"duts.{ip}.dut")
    t0 = time.time()
    try:
        runner.BACKEND = "uvm"
        r = runner.run(dut, m, s, budget, keep_tests=False)
        wall_uvm = time.time() - t0
        runner.BACKEND = "verilator"
        t1 = time.time()
        g = runner.run(dut, m, s, budget, keep_tests=False)
        wall_vl = time.time() - t1
    except Exception as e:   # không ghi file -> lần chạy sau sẽ thử lại
        return dict(ip=ip, method=m, seed=s, error=f"{type(e).__name__}: {e}"[-2000:], tb=traceback.format_exc()[-3000:])
    c, cg = r["curve"][:, :2].astype(np.int64), g["curve"][:, :2].astype(np.int64)
    same = c.shape == cg.shape and bool(np.array_equal(c, cg))
    idx = np.unique(np.searchsorted(c[:, 0], np.linspace(0, budget, 121), side="left").clip(0, len(c) - 1))
    d = dict(ip=ip, method=m, seed=s, budget=budget, simulator=sim_label(), reach=r["reach"],
             final=int(c[-1, 1]), t95=t_reach(c, r["reach"], .95), t100=t_reach(c, r["reach"]),
             cycles=int(c[-1, 0]), tests=len(c), batches=(len(c) + 19) // 20,
             wall=wall_uvm, t_sim=r["t_sim"], missing=r["missing"],
             curve_sha1=hashlib.sha1(c.tobytes()).hexdigest(),
             curve=[[int(c[i, 0]), int(c[i, 1])] for i in idx],
             verilator=dict(final=int(cg[-1, 1]), t100=t_reach(cg, g["reach"]), tests=len(cg), wall=wall_vl,
                            curve_sha1=hashlib.sha1(cg.tobytes()).hexdigest()),
             same_curve=same)
    if ref is not None:   # kết quả đã nộp (results/<ip>.json) cùng phương pháp, cùng seed
        rt = ref["t100"][0] if isinstance(ref.get("t100"), list) else ref.get("t100")
        d["ref"] = dict(final=ref["final"], t100=rt)
        d["same_ref"] = (ref["final"] == d["final"] and rt == d["t100"])
    p = run_path(out, ip, m, s)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p + ".tmp", "w"))
    os.replace(p + ".tmp", p)   # ghi nguyên tử: bị ngắt giữa chừng không để lại file hỏng
    return d


def load_ref(ip):
    p = os.path.join(ROOT, "results", f"{ip}.json")
    if not os.path.exists(p):
        return None, {}
    j = json.load(open(p))
    return j.get("budget"), {(x["method"], x["seed"]): x for x in j["runs"]}


def fmt_k(x):
    return "không đạt" if x is None else f"{x / 1000:.0f}k"


def ms(v):
    v = [x for x in v if x is not None]
    if not v:
        return "không đạt"
    return f"{np.mean(v) / 1000:.0f}k ± {np.std(v, ddof=1) / 1000:.0f}k" if len(v) > 1 else f"{v[0] / 1000:.0f}k"


def summarize(out, ips, methods, seeds, budget):
    rows, alljs, lines = [], [], []
    lines.append(f"# Thí nghiệm nhiều seed với UVM làm simulator ({sim_label()})\n")
    lines.append(f"Seed {seeds[0]}..{seeds[-1]}, ngân sách {budget:,} chu kỳ. Mỗi lô 20 test là một lần chạy UVM; "
                 "coverage lấy từ coverage collector SV. Cột \"== Verilator\": số seed mà TOÀN BỘ đường coverage "
                 "(chu kỳ, số bin phủ sau từng test) trùng hệt luồng Verilator gốc cùng seed. Cột \"== báo cáo\": "
                 "số seed có số chu kỳ tới 100% và số bin phủ cuối trùng results/<ip>.json. "
                 "Chu kỳ tới 100%: trung bình ± độ lệch chuẩn trên các seed đạt 100%.\n")
    n_all = n_same = n_ref = n_reft = 0
    for ip in ips:
        lines.append(f"\n### {ip.upper()}\n")
        lines.append("| Phương pháp | Seed đã chạy | Đạt 100% | Chu kỳ tới 100% (TB ± ĐLC) | Trung vị | Bin phủ cuối (TB ± ĐLC) "
                     "| == Verilator | == báo cáo | Thời gian/seed (s, TB) |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for m in methods:
            js = []
            for s in seeds:
                p = run_path(out, ip, m, s)
                if os.path.exists(p):
                    js.append(json.load(open(p)))
            alljs += js
            if not js:
                lines.append(f"| {m} | 0/{len(seeds)} | | | | | | | |")
                continue
            t = [j["t100"] for j in js]
            ok = [x for x in t if x is not None]
            fin = [j["final"] for j in js]
            same = sum(j["same_curve"] for j in js)
            refs = [j for j in js if "same_ref" in j]
            sref = sum(j["same_ref"] for j in refs)
            n_all += len(js); n_same += same; n_ref += sref; n_reft += len(refs)
            med = fmt_k(int(np.median(ok))) if ok else "không đạt"
            lines.append(f"| {m} | {len(js)}/{len(seeds)} | {len(ok)}/{len(js)} | {ms(t)} | {med} | "
                         f"{np.mean(fin):.1f} ± {np.std(fin, ddof=1) if len(fin) > 1 else 0:.1f} / {js[0]['reach']} | "
                         f"{same}/{len(js)} | {sref}/{len(refs) if refs else '-'} | {np.mean([j['wall'] for j in js]):.0f} |")
            rows.append(dict(ip=ip, method=m, runs=len(js), reached=len(ok),
                             t100_mean=float(np.mean(ok)) if ok else None,
                             t100_std=float(np.std(ok, ddof=1)) if len(ok) > 1 else None,
                             t100_median=float(np.median(ok)) if ok else None,
                             final_mean=float(np.mean(fin)), reach=js[0]["reach"], same_verilator=same,
                             same_report=sref, report_runs=len(refs),
                             wall_mean=float(np.mean([j["wall"] for j in js]))))
    diff = [j for j in alljs if not j["same_curve"] or not j.get("same_ref", True)]
    lines.append(f"\n**Tổng: {n_all} lần chạy; đường coverage trùng Verilator {n_same}/{n_all}; "
                 f"chu kỳ tới 100% + bin cuối trùng báo cáo {n_ref}/{n_reft}.**\n")
    if diff:
        lines.append("Các lần chạy KHÁC:\n")
        for j in diff:
            lines.append(f"- {j['ip']} {j['method']} seed {j['seed']}: {sim_label()} t100={j['t100']} final={j['final']}; "
                         f"Verilator t100={j['verilator']['t100']} final={j['verilator']['final']}; "
                         f"báo cáo {j.get('ref')}")
    tot = sum(j["wall"] for j in alljs)
    lines.append(f"\nTổng thời gian mô phỏng UVM: {tot / 3600:.2f} giờ.")
    open(os.path.join(out, "SUMMARY.md"), "w").write("\n".join(lines) + "\n")
    json.dump(dict(simulator=sim_label(), budget=budget, seeds=seeds, ips=ips, methods=methods, rows=rows,
                   runs=n_all, same_verilator=n_same, same_report=n_ref, report_runs=n_reft),
              open(os.path.join(out, "summary.json"), "w"), indent=1)
    print("\n".join(lines))
    ok = n_all > 0 and n_same == n_all and n_ref == n_reft
    print(f"MULTISEED_RESULT: {'PASS' if ok else 'FAIL'} {n_all} lần chạy, trùng Verilator {n_same}/{n_all}, "
          f"trùng báo cáo {n_ref}/{n_reft}")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ips", default="fifo,cache,uart")
    ap.add_argument("--methods", default=",".join(BASELINES), help="danh sách, 'baselines' hoặc 'all'")
    ap.add_argument("--ns", type=int, default=20)
    ap.add_argument("--seed0", type=int, default=2000)
    ap.add_argument("--budget", type=int, default=600000)
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "uvm_msim"))
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    ips = [x for x in a.ips.split(",") if x]
    methods = {"all": ALL, "baselines": BASELINES}.get(a.methods) or [x for x in a.methods.split(",") if x]
    seeds = list(range(a.seed0, a.seed0 + a.ns))
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)

    refs = {}
    for ip in ips:
        rb, refs[ip] = load_ref(ip)
        if rb is not None and rb != a.budget:
            print(f"CẢNH BÁO: results/{ip}.json có ngân sách {rb}, khác {a.budget}: không so với báo cáo", flush=True)
            refs[ip] = {}
    jobs, done, est = [], 0, 0.0
    for ip in ips:
        for m in methods:
            for s in seeds:
                if os.path.exists(run_path(out, ip, m, s)):
                    done += 1; continue
                ref = refs[ip].get((m, s))
                jobs.append((ip, m, s, a.budget, out, ref))
                cyc = (ref["t100"][0] if ref and ref["t100"][0] else a.budget) if ref else a.budget
                est += cyc / RATE.get(ip, 4000)
    total = done + len(jobs)
    print(f"{sim_label()}: {len(ips)} IP × {len(methods)} phương pháp × {len(seeds)} seed = {total} lần chạy; "
          f"đã xong {done}, còn {len(jobs)}; ước tính còn khoảng {est / 3600 / max(1, a.jobs):.1f} giờ "
          f"(theo tốc độ ModelSim đo 12/12, {a.jobs} luồng). Kết quả: {out}", flush=True)
    if a.plan:
        return 0
    if not a.summary and jobs:
        if runner.BACKEND != "verilator":
            print("LƯU Ý: bỏ qua SIM_BACKEND, script luôn so UVM với Verilator gốc", flush=True)
        # biên dịch trước (một lần mỗi IP) để các tiến trình con không biên dịch cùng lúc
        for ip in ips:
            dut = importlib.import_module(f"duts.{ip}.dut")
            sim.build(dut.NAME, dut.TOP)
            if sim.UVM_SIM == "modelsim":
                sim._msim_build(dut.NAME)
            else:
                sim.build_uvm(dut.NAME)
        t0, k, nerr = time.time(), 0, 0
        def report(d):
            nonlocal k, nerr
            k += 1
            el = time.time() - t0
            eta = el / k * (len(jobs) - k)
            if "error" in d:
                nerr += 1
                print(f"[{done + k}/{total}] {d['ip']} {d['method']} seed {d['seed']}: LỖI {d['error']}\n{d['tb']}", flush=True)
                return
            print(f"[{done + k}/{total}] {d['ip']} {d['method']} seed {d['seed']}: {sim_label()} phủ {d['final']}/{d['reach']}, "
                  f"100% tại {fmt_k(d['t100'])} | Verilator {d['verilator']['final']}, {fmt_k(d['verilator']['t100'])} | "
                  f"đường trùng {d['same_curve']} | báo cáo {d.get('same_ref', '-')} | {d['wall']:.0f}s, "
                  f"còn ~{eta / 60:.0f} phút", flush=True)
        try:
            if a.jobs > 1:
                import multiprocessing as mp
                with mp.get_context("fork").Pool(a.jobs) as pool:
                    for d in pool.imap_unordered(one, jobs):
                        report(d)
            else:
                for j in jobs:
                    report(one(j))
        except KeyboardInterrupt:
            print("\nDừng giữa chừng: các lần chạy đã xong được giữ lại, chạy lại cùng lệnh để tiếp tục.", flush=True)
            return 130
        if nerr:
            print(f"{nerr} lần chạy lỗi (không ghi kết quả); chạy lại cùng lệnh để thử lại.", flush=True)
    return 0 if summarize(out, ips, methods, seeds, a.budget) else 1


if __name__ == "__main__":
    sys.exit(main())
