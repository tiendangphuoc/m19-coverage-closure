"""Thử nghiệm nhanh: một LỖI THẬT của axi_cdma (sửa ở commit 0afd441, 2021-02-17, alexforencich/verilog-axi) đưa lại vào bản đang dùng.
So bản lỗi với bản đã sửa bằng miter: đếm test làm lệch trạng thái bên trong và test làm lệch output.
  orig: testbench dùng trong đề cương (tối đa 7 đáp ứng ghi chờ);  mod: nới tới 100 đáp ứng ghi chờ (chỉ đổi testbench).
Dùng: python expose/real_bug.py <orig|mod> <seed>"""
import sys, os, re, time, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from expose import engine as E
from hybrid import method
which, s = sys.argv[1], int(sys.argv[2]); d = os.path.join(E.B, "real_" + which); os.makedirs(d, exist_ok=True); SRC = os.path.join(E.ROOT, "duts", "axi_cdma")
dut = importlib.import_module("duts.axi_cdma.dut")
if not os.path.exists(d + "/ok"):
    top = open(SRC + "/axi_cdma_top.v").read(); good = open(SRC + "/axi_cdma.v").read()
    if which == "mod": top = top.replace("reg [2:0] bpend", "reg [6:0] bpend").replace("bpend != 7", "bpend != 100"); assert "bpend != 100" in top
    bad = good.replace("active_count_reg > 0 && !inc_active && dec_active", "active_count_reg > 0 && dec_active"); assert bad != good
    open(d + "/g.v", "w").write(good); open(d + "/b.v", "w").write(bad); open(d + "/top.v", "w").write(top)
ins=".d_req(v[0]),.d_src(v[7:1]),.d_dst(v[14:8]),.d_len(v[22:15]),.t_ar(v[23]),.t_r(v[24]),.t_aw(v[25]),.t_w(v[26]),.t_b(v[27]),.e_r(v[28]),.e_b(v[29]),.e_dec(v[30])"
outs=dict(dr=1,sv=1,serr=4,arv=1,arlen=8,araddr=14,rr=1,awv=1,awlen=8,awaddr=14,wv=1,wl=1,wstrb=4,br=1); obs="{dr, sv, serr & {4{sv}}, arv, arlen & {8{arv}}, araddr & {14{arv}}, rr, awv, awlen & {8{awv}}, awaddr & {14{awv}}, wv, wl & wv, wstrb & {4{wv}}, br}"
n=sum(outs.values())
if not os.path.exists(d+'/ok'):
    top=open(d+'/top.v').read()
    for x in 'gb':
        open(f'{d}/{x}2.v','w').write(open(f'{d}/{x}.v').read().replace('module axi_cdma','module axi_cdma_'+x)); open(f'{d}/top{x}.v','w').write(top.replace('module axi_cdma_top','module top_'+x).replace('axi_cdma #(','axi_cdma_'+x+' #('))
    w=lambda s:"".join(f"wire [{m-1}:0] {o}; " for o,m in outs.items())+f"{s} u(.clk(clk),.rst_n(rst_n),{ins},{','.join(f'.{o}({o})' for o in outs)}); assign o = {obs};"
    open(d+'/miter.v','w').write("".join(f"module w{x}(input clk, input rst_n, input [31:0] v, output [{n-1}:0] o); {w('top_'+x)} endmodule\n" for x in 'gb')+f"module fm(input clk, input rst_n, input [31:0] v, input [9:0] mutsel, output hit); wire [{n-1}:0] a,b; wg g(clk,rst_n,v,a); wb m(clk,rst_n,v,b); assign hit = a!=b; endmodule\n")
    E._sh(['yosys','-q','-p',f"read_verilog -sv {d}/g2.v {d}/b2.v {d}/topg.v {d}/topb.v {d}/miter.v; prep -top fm; flatten; memory_map; opt_expr; opt_clean; async2sync; dffunmap; setundef -undriven -zero; techmap; opt_expr; opt_clean; dffunmap; abc -g AND -fast; opt_clean; write_aiger -map {d}/m.map {d}/m.aig"])
    open(d+'/n','w').write('1'); open(d+'/ok','w').write('')
M=E.Miter.__new__(E.Miter); M._load('axi_cdma',d); print(M.nL,M.nA,len(M.pg),flush=True)
r = method.run(dut, "CRT-RandKnob", s, 3000000, keep=True); lat = ex = cyc = 0; first = None
for t in r["tests"]:
    f, i, c = M.sim(t, [1])
    if i[0] >= 0:
        lat += 1
        if first is None: first = cyc + int(i[0])
    ex += int(f[0] >= 0); cyc += len(t)
print(which, "seed", s, "coverage", r["final"], "/", r["reach"], "chu kỳ", cyc, "tests", len(r["tests"]), "lệch trạng thái", lat, "đầu tiên ở", first, "lệch output", ex)
