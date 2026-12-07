"""Build Verilator theo DUT/biến thể lỗi và chạy batch stimulus."""
import os, subprocess, tempfile, hashlib, time, threading
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")


def build(dut, top, bug=None):
    name = f"{dut}_{bug or 'golden'}"
    os.makedirs(BUILD, exist_ok=True)
    exe = os.path.join(BUILD, name, f"V{top}")
    if os.path.exists(exe):
        return exe
    d = os.path.join(ROOT, "duts", dut)
    lst = os.path.join(d, "srcs.txt")   # IP nhiều file SystemVerilog: danh sách theo thứ tự biên dịch
    if os.path.exists(lst):
        srcs = [os.path.join(d, f.strip()) for f in open(lst) if f.strip()]
    else:
        srcs = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".v"))
    cmd = ["verilator", "--cc", "--exe", "--build", "-O3", "-Wno-fatal", "-Wno-lint", "-Wno-style", f"-I{d}",
           "--top-module", top, "-Mdir", os.path.join(BUILD, name),
           f'-CFLAGS', f'-O2 -DHARNESS=\\"{os.path.join(d, "harness.h")}\\"',
           os.path.join(ROOT, "core", "harness_main.cpp")] + srcs
    if bug:
        cmd.append(f"+define+{bug}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
    return exe


_SERVERS = {}


class Server:
    """Tiến trình Verilator thường trú: gửi batch qua stdin, nhận trace qua stdout."""
    def __init__(self, exe):
        self.p = subprocess.Popen([exe, "--server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)

    def _read(self, n):
        buf = bytearray()
        while len(buf) < n:
            b = self.p.stdout.read(n - len(buf))
            if not b: raise RuntimeError("Verilator server đóng bất ngờ")
            buf += b
        return bytes(buf)

    def run(self, tests, nout):
        parts = [np.uint32(len(tests)).tobytes()]
        for t in tests:
            t = np.asarray(t, dtype=np.uint32)
            parts.append(np.uint32(len(t)).tobytes()); parts.append(t.tobytes())
        # ghi stdin trong luồng riêng để tránh nghẽn khi bộ đệm stdout của server đầy
        data = b"".join(parts)
        def _w():
            self.p.stdin.write(data); self.p.stdin.flush()
        th = threading.Thread(target=_w); th.start()
        out = []
        for _ in tests:
            nc = int(np.frombuffer(self._read(4), dtype=np.uint32)[0])
            k = (nc + 1) * nout
            out.append(np.frombuffer(self._read(4 * k), dtype=np.uint32).reshape(nc + 1, nout))
        th.join()
        return out


MODE = os.environ.get("SIM_MODE", "server")   # server (thường trú) | file (mỗi batch một tiến trình)


def run(exe, tests, nout):
    """tests: list mảng uint32 (input mỗi chu kỳ). Trả về list trace (nc+1, nout)."""
    if MODE == "server":
        if exe not in _SERVERS: _SERVERS[exe] = Server(exe)
        return _SERVERS[exe].run(tests, nout)
    with tempfile.TemporaryDirectory() as td:
        fi, fo = os.path.join(td, "in.bin"), os.path.join(td, "out.bin")
        with open(fi, "wb") as f:
            f.write(np.uint32(len(tests)).tobytes())
            for t in tests:
                t = np.asarray(t, dtype=np.uint32)
                f.write(np.uint32(len(t)).tobytes()); f.write(t.tobytes())
        subprocess.run([exe, fi, fo], check=True)
        raw = np.fromfile(fo, dtype=np.uint32)
    out, i = [], 0
    for _ in tests:
        nc = int(raw[i]); i += 1
        k = (nc + 1) * nout
        out.append(raw[i:i + k].reshape(nc + 1, nout)); i += k
    return out


# ---------------- Backend text-file: Icarus (kiểm tra) và ModelSim (môi trường của SV) ----------------
def write_stim_txt(path, tests):
    with open(path, "w") as f:
        f.write(f"{len(tests)}\n")
        for t in tests:
            f.write(f"{len(t)}\n")
            f.write("".join(f"{int(x):08x}\n" for x in t))


def read_trace_txt(path, nout):
    out, cur = [], None
    for line in open(path):
        p = line.split()
        if not p: continue
        if p[0] == "T":
            if cur is not None: out.append(np.array(cur, dtype=np.uint32).reshape(-1, nout))
            cur = []
        else:
            # X/Z (vd. ô nhớ FIFO chưa ghi) quy về 0 như Verilator; scoreboard bỏ qua dout khi rỗng
            cur.extend(int(x.translate(str.maketrans("xXzZ", "0000")), 2) for x in p[:nout])  # nhị phân: X quy về 0 từng bit
    if cur is not None: out.append(np.array(cur, dtype=np.uint32).reshape(-1, nout))
    return out


def run_text(dut_name, tests, nout, simulator="icarus", bug=None):
    """Chạy cùng stimulus bằng testbench SV (tb/tb_top.sv) trên Icarus hoặc ModelSim (vsim)."""
    d = os.path.join(ROOT, "duts", dut_name)
    with tempfile.TemporaryDirectory() as td:
        fi, fo = os.path.join(td, "stim.txt"), os.path.join(td, "trace.txt")
        write_stim_txt(fi, tests)
        defs = [f"IP_{dut_name.upper()}"] + ([bug] if bug else [])
        if simulator == "icarus":
            exe = os.path.join(td, "a.out")
            cmd = ["iverilog", "-g2012", "-o", exe, "-I", os.path.join(ROOT, "tb")] + \
                  [f"-D{x}" for x in defs] + [os.path.join(d, f"{dut_name}.v"), os.path.join(ROOT, "tb", "tb_top.sv")]
            subprocess.run(cmd, check=True, capture_output=True)
            subprocess.run(["vvp", "-n", exe, f"+STIM={fi}", f"+TRACE={fo}"], check=True, capture_output=True)
        else:  # modelsim / questa
            w = os.path.join(td, "work")
            subprocess.run(["vlib", w], check=True, capture_output=True)
            subprocess.run(["vlog", "-work", w, "-sv", f"+incdir+{os.path.join(ROOT, 'tb')}"] +
                           [f"+define+{x}" for x in defs] +
                           [os.path.join(d, f"{dut_name}.v"), os.path.join(ROOT, "tb", "tb_top.sv")],
                           check=True, capture_output=True)
            subprocess.run(["vsim", "-c", "-lib", w, "tb_top", f"+STIM={fi}", f"+TRACE={fo}",
                            "-do", "run -all; quit -f"], check=True, capture_output=True)
        return read_trace_txt(fo, nout)


# ---------------- Backend UVM (uvm/): Verilator >= 5.054 + thư viện UVM ----------------
# Môi trường UVM nhận stimulus dạng text (giống ModelSim), tự chạy scoreboard (mô hình tham chiếu SV)
# và functional coverage (covergroup SV + bin theo tên), ghi trace để thuật toán Python dùng tiếp.
UVM_VERILATOR = os.environ.get("UVM_VERILATOR", "verilator")
UVM_HOME = os.environ.get("UVM_HOME", "")


def _dut_srcs(dut_name):
    """File RTL của IP (+ wrapper): theo srcs.txt nếu có, nếu không là mọi file .v trong duts/<ip>/."""
    d = os.path.join(ROOT, "duts", dut_name); lst = os.path.join(d, "srcs.txt")
    if os.path.exists(lst):
        return [os.path.join(d, f.strip()) for f in open(lst) if f.strip()]
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".v"))


def build_uvm(dut_name, bug=None):
    name = f"uvm_{dut_name}_{bug or 'golden'}"
    os.makedirs(BUILD, exist_ok=True)
    mdir = os.path.join(BUILD, name)
    exe = os.path.join(mdir, "Vm19_top")
    if os.path.exists(exe):
        return exe
    if not UVM_HOME:
        raise RuntimeError("Cần đặt UVM_HOME (thư mục chứa src/uvm_pkg.sv), xem uvm/README.md")
    u = os.path.join(UVM_HOME, "src")
    cmd = [UVM_VERILATOR, "--binary", "--timing", "-j", str(os.cpu_count() or 2), "-O3",
           "-Wno-fatal", "-Wno-lint", "-Wno-style", "--timescale", "1ns/1ps", "--top-module", "m19_top", "-Mdir", mdir,
           "+define+UVM_NO_DPI", f"+define+IP_{dut_name.upper()}", f"+incdir+{u}",
           f"+incdir+{os.path.join(ROOT, 'uvm')}", f"+incdir+{os.path.join(ROOT, 'tb')}",
           os.path.join(u, "uvm_pkg.sv")] + _dut_srcs(dut_name) + [
           f"+incdir+{os.path.join(ROOT, 'duts', dut_name)}",
           os.path.join(ROOT, "uvm", "m19_if.sv"), os.path.join(ROOT, "uvm", "m19_pkg.sv"),
           os.path.join(ROOT, "uvm", "m19_top.sv")]
    if bug:
        cmd.append(f"+define+{bug}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
    return exe


def run_uvm(dut_name, tests, nout, bug=None, full=False):
    """Chạy batch stimulus trên môi trường UVM. Trả về list trace; full=True trả thêm
    (kết quả scoreboard SV: list chu kỳ lỗi hoặc -1, coverage SV: list tập bin theo test, log)."""
    exe = build_uvm(dut_name, bug)
    with tempfile.TemporaryDirectory() as td:
        fi, fo, fs, fc = (os.path.join(td, x) for x in ("stim.txt", "trace.txt", "sb.txt", "cov.txt"))
        write_stim_txt(fi, tests)
        r = subprocess.run([exe, f"+STIM={fi}", f"+TRACE={fo}", f"+SB={fs}", f"+COV={fc}",
                            "+UVM_VERBOSITY=UVM_LOW"], capture_output=True, text=True, cwd=td)
        if r.returncode != 0:
            raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
        tr = read_trace_txt(fo, nout)
        if not full:
            return tr
        sb = [int(l.split()[1]) for l in open(fs) if l.strip()]
        cov = [set(l.split()[1:]) for l in open(fc) if l.strip()]
        return tr, sb, cov, r.stdout
