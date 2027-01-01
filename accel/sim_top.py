"""Mô phỏng cả hệ: m19.tcl (đúng tệp chạy với Quartus) điều khiển hyaccel_top.v qua khối altsource_probe giả. python accel/sim_top.py <check|play|rand s>
Sinh trước expect.txt và stim.txt bằng: python accel/export.py"""
from accel.engine import *
S = B + "/top"; os.makedirs(S, exist_ok=True); Q = A + "/quartus"; build()
open(S + "/stub.v", "w").write("""module altsource_probe #(parameter sld_auto_instance_index="NO", sld_instance_index=0, instance_id="", probe_width=1, source_width=1, source_initial_value="0", enable_metastability="NO")
 (output [source_width-1:0] source, input [probe_width-1:0] probe, input source_clk, input source_ena);
 reg [source_width-1:0] s /* verilator public */ = 0; wire [probe_width-1:0] p /* verilator public */ = probe; assign source = s; endmodule""")
open(S + "/m.cpp", "w").write('''#include "Vhyaccel_top.h"
#include "Vhyaccel_top___024root.h"
#include "Vhyaccel_top_hyaccel_top.h"
#include "Vhyaccel_top_altsource_probe__pi1.h"
#include <cstdio>
#include <string>
#include <iostream>
int main() { auto* t = new Vhyaccel_top; auto ck = [&](int n) { while (n--) { t->CLOCK_50 = 1; t->eval(); t->CLOCK_50 = 0; t->eval(); } }; t->KEY = 0; ck(8); t->KEY = 15; ck(8); std::string c;
  auto* q = t->rootp->hyaccel_top->issp; 
  while (std::cin >> c) { if (c == "w") { std::string h; std::cin >> h; h = std::string(24 - h.size(), '0') + h; for (int i = 0; i < 3; i++) q->s[2 - i] = std::stoul(h.substr(8 * i, 8), 0, 16); ck(12); puts("ok"); }
    else if (c == "r") { ck(2000); printf("%01X%08X%08X\\n", q->p[2], q->p[1], q->p[0]); } else { printf("%04X%08X%08X\\n", q->s[2], q->s[1], q->s[0]); } fflush(stdout); } }''')
if not os.path.exists(S + "/obj/Vhyaccel_top") or os.path.getmtime(S + "/obj/Vhyaccel_top") < os.path.getmtime(A + "/hyaccel_top.v"):
    sh(["verilator", "--cc", "--exe", "--build", "-O3", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-Wno-TIMESCALEMOD", "--top-module", "hyaccel_top", "-Mdir", S + "/obj", "-CFLAGS", "-O2", S + "/m.cpp", S + "/stub.v"] + [f"{A}/{f}.v" for f in ("hyaccel_top", "hyaccel_lane", "pico_mon", "pico_core")])
open(S + "/run.tcl", "w").write(f'''set ch [open "|{S}/obj/Vhyaccel_top" r+]; fconfigure $ch -buffering line; fconfigure stdout -encoding utf-8
proc get_hardware_names {{}} {{ return {{{{USB-Blaster gia}}}} }}; proc get_device_names {{args}} {{ return [list "@1: SOCVHPS" "@2: 5CSXFC6D6"] }}
proc start_insystem_source_probe {{args}} {{}}; proc end_insystem_source_probe {{}} {{}}
proc write_source_data {{args}} {{ global ch; puts $ch "w [lindex $args end]"; gets $ch }}
proc read_probe_data {{args}} {{ global ch; puts $ch r; gets $ch x; return $x }}
proc read_source_data {{args}} {{ global ch; puts $ch s; gets $ch x; return $x }}
source -encoding utf-8 {Q}/m19.tcl
''')
os.environ["LD_LIBRARY_PATH"] = ""; sys.exit(subprocess.call(["tclsh", S + "/run.tcl"] + sys.argv[1:]))
