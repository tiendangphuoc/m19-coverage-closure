"""Tổng hợp results/*.json thành bảng Markdown (results/SUMMARY.md)."""
import json, os, sys
import numpy as np
R = os.environ.get("M19_RESULTS") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")   # M19_RESULTS: thư mục kết quả khác (sim/Makefile dùng results/local)
lines = []
for ip in ["fifo", "cache", "uart", "uart_oss", "fifo_oss", "cache_oss"]:
    p = os.path.join(R, f"{ip}.json")
    if not os.path.exists(p): continue
    d = json.load(open(p)); runs = d["runs"]
    deep = [k for k, v in d["bug_class"].items() if "sâu" in v]
    proof = "theo đặc tả, formal chỉ giới hạn độ sâu" if ip == "cache_oss" else "đã chứng minh"
    lines += [f"\n### {ip.upper()} ({d['bins']} bin, {len(d['unreachable'])} unreachable {proof}; ngân sách {d['budget']:,} chu kỳ)\n",
              "| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /" + str(len(d['bug_class'])) + " | Lỗi sâu /" + str(len(deep)) + " | Chu kỳ tới lỗi sâu (trung vị) |",
              "|---|---|---|---|---|---|---|---|"]
    for m in dict.fromkeys(r["method"] for r in runs):
        rs = [r for r in runs if r["method"] == m]
        def med(k):
            v = [r[k][0] if r[k][0] is not None else np.inf for r in rs]
            x = np.median(v); return "không đạt" if not np.isfinite(x) else f"{x/1000:.0f}k"
        n100 = sum(r["t100"][0] is not None for r in rs)
        miss = np.mean([r["reach"] - r["final"] for r in rs])
        nb = np.mean([sum(v is not None for v in r["bugs"].values()) for r in rs])
        nd = np.mean([sum(r["bugs"][k] is not None for k in deep) for r in rs])
        td = [r["bugs"][k] if r["bugs"][k] is not None else np.inf for r in rs for k in deep]
        tdm = np.median(td); tds = "không bắt" if not np.isfinite(tdm) else f"{tdm/1000:.0f}k"
        lines.append(f"| {m} | {n100}/{len(rs)} | {med('t95')} | {med('t100')} | {miss:.1f} | {nb:.1f} | {nd:.1f} | {tds} |")
open(os.path.join(R, "SUMMARY.md"), "w").write("# Kết quả thí nghiệm M3\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
