"""Tổng hợp phân tích bin đuôi từ results/tail/<ip>.json (do core/tail_bins.py ghi) -> results/tail/TAIL.md, tail.json.
Bin đuôi = 5 bin reachable có trung vị chu kỳ chạm đầu tiên lớn nhất, gộp 4 phương pháp (200 lần chạy mỗi IP).
Lần chạy không chạm bin được gán ngân sách + 1."""
import json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "results", "tail")
M = ["Proposed", "Abl-noDiff", "Uniform-v3", "CRT-RandKnob"]
out = {}; L = ["# Phân tích bin đuôi (chạy lại 50 seed 5000-5049, trùng confirm50 ở mọi lần chạy)", ""]
for ip in ["fifo", "cache"]:
    d = json.load(open(os.path.join(R, f"{ip}.json"))); B = d["budget"]; reach = d["reach"]; deps = d["deps"]
    ft = lambda r, b: r["first"].get(b, B + 1)
    pooled = {b: np.median([ft(r, b) for r in d["runs"]]) for b in reach}
    tail = sorted(reach, key=lambda b: -pooled[b])[:5]
    rows = []
    for b in tail:
        row = dict(bin=b, deps=deps.get(b, []), med={}, n={})
        for m in M:
            x = np.array([ft(r, b) for r in d["runs"] if r["method"] == m])
            row["med"][m] = float(np.median(x)); row["n"][m] = int((x <= B).sum())
        # khoảng cách: chu kỳ từ lúc mọi tiền điều kiện đã phủ tới lúc chạm bin (Đề xuất), trung vị
        gaps = []
        for r in d["runs"]:
            if r["method"] != "Proposed": continue
            pre = max([ft(r, p) for p in deps.get(b, [])], default=0)
            gaps.append(ft(r, b) - pre)
        row["gap"] = float(np.median(gaps))
        # số bin chưa phủ còn lại (Đề xuất, trung vị) tại thời điểm bin này được chạm
        rem = [sum(1 for x in reach if ft(r, x) > ft(r, b)) for r in d["runs"] if r["method"] == "Proposed" and ft(r, b) <= B]
        row["remaining"] = float(np.median(rem)) if rem else None
        rows.append(row)
    # quy mô "đuôi": số bin chưa phủ của Đề xuất ở 10% và 25% ngân sách
    def unc(m, f): return float(np.median([sum(1 for x in reach if ft(r, x) > f * B) for r in d["runs"] if r["method"] == m]))
    out[ip] = dict(budget=B, rows=rows, unc10={m: unc(m, .1) for m in M}, unc25={m: unc(m, .25) for m in M})
    L += [f"## {ip.upper()} (ngân sách {B:,})", "",
          "| Bin | Tiền điều kiện | " + " | ".join(M) + " | Còn chưa phủ khi chạm (Đề xuất) | Chờ sau tiền điều kiện (Đề xuất) |",
          "|---|---|" + "---|" * len(M) + "---|---|"]
    for r in rows:
        cell = lambda m: ("–" if r["med"][m] > B else f"{r['med'][m]/1000:.0f}k") + f" ({r['n'][m]}/50)"
        L.append(f"| {r['bin']} | {', '.join(r['deps']) or '–'} | " + " | ".join(cell(m) for m in M) +
                 f" | {r['remaining']} | {r['gap']/1000:.0f}k |")
    L += ["", "Số bin chưa phủ (trung vị) ở 10% / 25% ngân sách: " +
          "; ".join(f"{m} {out[ip]['unc10'][m]:.0f} / {out[ip]['unc25'][m]:.0f}" for m in M), ""]
json.dump(out, open(os.path.join(R, "tail.json"), "w"), indent=1)
open(os.path.join(R, "TAIL.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
