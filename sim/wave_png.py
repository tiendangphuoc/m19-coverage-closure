"""Vẽ waveform từ file VCD (do make wave ghi, từ ModelSim hoặc Icarus) ra PNG để đưa vào báo cáo/slide.

  python sim/wave_png.py <ip> <wave.vcd> <out.png> [--sim "ModelSim SE-64 2020.4"] [--from C --cycles N]

Mặc định chọn cửa sổ quanh lần đầu FIFO đầy (fifo) hoặc khung RX đầu tiên (uart).
Chỉ dùng thư viện chuẩn + matplotlib; đọc VCD trực tiếp, không cần GTKWave."""
import sys, re, argparse
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIGS = {  # (đường dẫn trong VCD, nhãn, kiểu): kiểu 'b' = 1 bit, 'h' = bus hiển thị hex, 'd' = bus hiển thị thập phân
    "fifo": [("tb_top.clk", "clk", "b"), ("tb_top.rst_n", "rst_n", "b"),
             ("tb_top.dut.push", "push", "b"), ("tb_top.dut.pop", "pop", "b"), ("tb_top.dut.din", "din", "h"),
             ("tb_top.dut.count", "count", "d"), ("tb_top.dut.cfg_af", "cfg_af", "d"),
             ("tb_top.dut.almost_full", "almost_full", "b"), ("tb_top.dut.full", "full", "b"),
             ("tb_top.dut.overflow", "overflow", "b"), ("tb_top.dut.dout", "dout", "h")],
    "uart": [("tb_top.clk", "clk", "b"), ("tb_top.dut.tx_wr", "tx_wr", "b"), ("tb_top.dut.tx_data", "tx_data", "h"),
             ("tb_top.dut.tx_line", "tx_line", "b"), ("tb_top.dut.rx_line", "rx_line", "b"),
             ("tb_top.dut.rx_valid", "rx_valid", "b"), ("tb_top.dut.rx_data", "rx_data", "h"),
             ("tb_top.dut.perr", "perr", "b"), ("tb_top.dut.ferr", "ferr", "b")],
}


def read_vcd(path, want):
    ids, scope, data, t = {}, [], {}, 0
    with open(path) as f:
        for line in f:
            w = line.split()
            if not w: continue
            if w[0] == "$scope": scope.append(w[2])
            elif w[0] == "$upscope": scope.pop()
            elif w[0] == "$var":
                name = ".".join(scope + [w[4]])
                if name in want and w[3] not in ids: ids[w[3]] = name; data[name] = []
            elif w[0].startswith("#"): t = int(w[0][1:])
            elif w[0][0] in "01xzXZ" and len(w) == 1 and w[0][1:] in ids:
                data[ids[w[0][1:]]].append((t, w[0][0]))
            elif w[0][0] in "bB" and len(w) == 2 and w[1] in ids:
                data[ids[w[1]]].append((t, w[0][1:]))
    return data


def val_at(ch, t):
    v = None
    for tt, x in ch:
        if tt > t: break
        v = x
    return v


def to_int(x):
    return None if x is None or re.search("[xzXZ]", x) else int(x, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ip"); ap.add_argument("vcd"); ap.add_argument("out")
    ap.add_argument("--sim", default=""); ap.add_argument("--from", dest="c0", type=int, default=None)
    ap.add_argument("--cycles", type=int, default=48)
    a = ap.parse_args()
    sigs = SIGS[a.ip]; data = read_vcd(a.vcd, {s for s, _, _ in sigs})
    miss = [s for s, _, _ in sigs if s not in data]
    if miss: sys.exit(f"VCD thiếu tín hiệu: {miss}")
    clk = data["tb_top.clk"]; rises = [t for t, v in clk if v == "1"]
    if a.c0 is None:   # cửa sổ quanh sự kiện đáng xem
        key = "tb_top.dut.full" if a.ip == "fifo" else "tb_top.dut.rx_valid"
        ev = next((t for t, v in data[key] if v == "1" and t > rises[2]), rises[0])
        c0 = max(0, next(i for i, r in enumerate(rises) if r >= ev) - a.cycles // 2)
    else:
        c0 = a.c0
    # Vẽ theo chu kỳ: giá trị của mỗi tín hiệu lấy ngay trước cạnh lên (đúng thời điểm testbench lấy mẫu trace),
    # nên không hiện các xung hẹp do input được áp lệch 1 ps so với cạnh clock.
    rs = rises[c0:c0 + a.cycles + 1]; n = len(rs) - 1
    fig, ax = plt.subplots(figsize=(13, 0.48 * len(sigs) + 0.9))
    H = 0.6
    for i, (s, lab, kind) in enumerate(sigs):
        y = len(sigs) - 1 - i
        ax.text(-0.6, y + H / 2, lab, ha="right", va="center", fontsize=9, family="monospace")
        if s == "tb_top.clk":
            for k in range(n):
                ax.plot([k, k, k + .5, k + .5, k + 1], [y, y + H, y + H, y, y], color="#0b6e4f", lw=1.2)
            continue
        vals = [val_at(data[s], r - 1) for r in rs[:n]]
        k = 0
        while k < n:
            j = k
            while j + 1 < n and vals[j + 1] == vals[k]: j += 1
            va, ta, tb = vals[k], k, j + 1
            if kind == "b":
                lvl = y + (H if va == "1" else 0)
                ax.plot([ta, tb], [lvl, lvl], color="#c0392b" if va in (None, "x", "z") else "#0b6e4f", lw=1.4)
                if tb < n and vals[tb] != va: ax.plot([tb, tb], [y, y + H], color="#0b6e4f", lw=1.0)
            else:
                v = to_int(va); txt = "x" if v is None else (f"{v:02X}" if kind == "h" else str(v))
                e = 0.12
                ax.fill([ta + e, tb - e, tb, tb - e, ta + e, ta], [y + H, y + H, y + H / 2, y, y, y + H / 2],
                        color="#dbeafe", ec="#1d4ed8", lw=0.8)
                if tb - ta >= 0.9: ax.text((ta + tb) / 2, y + H / 2, txt, ha="center", va="center", fontsize=7)
            k = j + 1
    for k in range(n + 1):
        ax.axvline(k, color="#e5e7eb", lw=0.5, zorder=0)
    ax.set_xlim(-4.5, n + 0.2); ax.set_ylim(-0.3, len(sigs))
    ax.set_yticks([]); ax.set_xticks(range(0, n + 1, 4)); ax.set_xticklabels([str(c0 + t) for t in range(0, n + 1, 4)])
    ax.set_xlabel("chu kỳ clock trong test (giá trị lấy mẫu ngay trước cạnh lên)")
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.set_title(f"Waveform {a.ip.upper()} (tb/tb_top.sv, make wave)" + (f", {a.sim}" if a.sim else ""), loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(a.out, dpi=170)
    print(f"đã vẽ {a.out}: chu kỳ {c0}..{c0 + a.cycles}")


if __name__ == "__main__":
    main()
