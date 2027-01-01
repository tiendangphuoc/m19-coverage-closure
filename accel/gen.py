"""Sinh accel/pico_mon.v: PicoRV32 (RV32IM + IRQ) + mạch ràng buộc stimulus (legal) + monitor coverage. Coverage plan chốt ngày 01/01/2027,
trước khi chạy so sánh. Mỗi bin là một dây hit[i]. Cùng một mạch này được dùng cho FPGA, mô phỏng Verilator và bộ giải."""
import os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
R = lambda f7, f3: f"{{7'd{f7}, rs2, rs1, 3'd{f3}, rd, 7'h33}}"
I = lambda f3, op: f"{{imm, rs1, 3'd{f3}, rd, 7'h{op:02x}}}"
LD = lambda f3: f"{{aimm, ars1, 3'd{f3}, rd, 7'h03}}"
ST = lambda f3: f"{{aimm[11:5], rs2, ars1, 3'd{f3}, aimm[4:0], 7'h23}}"
BR = lambda f3: f"{{off[12], off[10:5], rs2, rs1, 3'd{f3}, off[4:1], off[11], 7'h63}}"
OPS = {}
for i, n in enumerate("add sll slt sltu xor srl or and".split()): OPS[n] = R(0, i)
OPS["sub"] = R(32, 0); OPS["sra"] = R(32, 5)
for i, n in enumerate("mul mulh mulhsu mulhu div divu rem remu".split()): OPS[n] = R(1, i)
for n, f in dict(addi=0, slti=2, sltiu=3, xori=4, ori=6, andi=7).items(): OPS[n] = I(f, 0x13)
for n, (f7, f3) in dict(slli=(0, 1), srli=(0, 5), srai=(32, 5)).items(): OPS[n] = f"{{7'd{f7}, rs2, rs1, 3'd{f3}, rd, 7'h13}}"
for n, f in dict(lb=0, lh=1, lw=2, lbu=4, lhu=5).items(): OPS[n] = LD(f)
for n, f in dict(sb=0, sh=1, sw=2).items(): OPS[n] = ST(f)
for n, f in dict(beq=0, bne=1, blt=4, bge=5, bltu=6, bgeu=7).items(): OPS[n] = BR(f)
OPS["lui"] = "{val[31:12], rd, 7'h37}"; OPS["auipc"] = "{val[31:12], rd, 7'h17}"
OPS["jal"] = "{joff[20], joff[10:1], joff[11], joff[19:12], rd, 7'h6f}"; OPS["jalr"] = "{aimm, ars1, 3'd0, rd, 7'h67}"
OPS["getq"] = "{7'd0, 5'd0, 3'd0, rs1[1:0], 3'd4, rd, 7'h0b}"; OPS["setq"] = "{7'd1, 5'd0, rs1, 3'd2, 3'd0, rd[1:0], 7'h0b}"
OPS["retirq"] = "{7'd2, 25'h0000b}"; OPS["maskirq"] = "{7'd3, 5'd0, rs1, 3'd6, rd, 7'h0b}"
OPS["waitirq"] = "{7'd4, 5'd0, 5'd0, 3'd4, rd, 7'h0b}"; OPS["timer"] = "{7'd5, 5'd0, rs1, 3'd6, rd, 7'h0b}"
REAL = list(OPS)                                   # 51 lệnh hợp lệ
OPS["ebreak"] = "32'h00100073"; OPS["ecall"] = "32'h00000073"; OPS["illegal"] = "32'hffffffff"
SEL = list(OPS) + "lui addi div rem lw sw beq jal lw addi".split(); assert len(SEL) == 64, len(SEL)
CLS = {c: [SEL.index(x) for x in s.split()] for c, s in {       # lớp lệnh để bộ sinh tập trung (8 chỉ số mỗi lớp)
    0: "div rem divu remu mul mulh mulhsu mulhu", 1: "maskirq timer waitirq retirq getq setq lui addi", 2: "lw lb lh lhu sw sh sb lui",
    3: "beq bne blt bge bltu bgeu jal jalr", 4: "add sub sll srl sra slt lui addi", 5: "maskirq timer div mulh lw sw addi lui",
    6: "lw lw beq lui jal jalr sw lbu", 7: "div rem sw lw addi lui beq maskirq"}.items()}

B = {}; PRE = {}
def b(n, e, *pre): B[n] = e; PRE[n] = list(pre)
m = lambda n: f"o_{n}"
MATCH = {}
for n in REAL:
    e = OPS[n]; f7 = re.match(r"\{7'd(\d+)", e); f3 = re.search(r"3'd(\d+), (rd|off|aimm\[4)", e); op = re.search(r"7'h(\w+)\}", e)
    if n in ("getq", "setq", "retirq", "maskirq", "waitirq", "timer"): MATCH[n] = f"insn[6:0] == 7'h0b && insn[31:25] == {f7[1]}"
    else: MATCH[n] = f"insn[6:0] == 7'h{op[1]}" + (f" && insn[14:12] == {f3[1]}" if f3 else "") + (f" && insn[31:25] == {f7[1]}" if f7 else "")
for n in REAL: b(f"op_{n}", m(n))
MIN, MAX, M1 = "32'h80000000", "32'h7fffffff", "32'hffffffff"
for n in ("div", "divu", "rem", "remu"): b(f"div0_{n}", f"{m(n)} && s2 == 0 && s1 != 0", f"op_{n}")
for n in ("div", "rem"): b(f"divovf_{n}", f"{m(n)} && s1 == {MIN} && s2 == {M1}", f"div0_{n}")
b("mulh_min_min", f"o_mulh && s1 == {MIN} && s2 == {MIN}", "op_mulh"); b("mulhsu_min_max", f"o_mulhsu && s1 == {MIN} && s2 == {M1}", "op_mulhsu")
b("mulhu_max_max", f"o_mulhu && s1 == {M1} && s2 == {M1}", "op_mulhu"); b("rem_neg_pos", "o_rem && s1[31] && !s2[31] && res[31]", "op_rem")
b("div_self_big", "o_div && s1 == s2 && ra != rb && big", "op_div")
for n in ("beq", "bne", "blt", "bge", "bltu", "bgeu"): b(f"tk_{n}", f"{m(n)} && btk", f"op_{n}"); b(f"nt_{n}", f"{m(n)} && !btk", f"op_{n}")
for n in ("blt", "bge", "bltu", "bgeu"): b(f"eq_{n}", f"{m(n)} && s1 == s2 && ra != rb && s1 != 0", f"op_{n}")
b("beq_big", "o_beq && s1 == s2 && ra != rb && big", "tk_beq", "op_lw"); b("blt_min_max", f"o_blt && s1 == {MIN} && s2 == {MAX}", "tk_blt")
b("slt_min_max", f"o_slt && s1 == {MIN} && s2 == {MAX}", "op_slt"); b("sltu_0_max", f"o_sltu && s1 == 0 && s2 == {M1}", "op_sltu")
b("add_zero", "o_add && s1 != 0 && s2 != 0 && s1 + s2 == 0", "op_add"); b("add_ovf", "o_add && !s1[31] && !s2[31] && res[31] && insn[11:7] != 0", "op_add")
b("sub_ovf", "o_sub && s1[31] && !s2[31] && !res[31] && insn[11:7] != 0", "op_sub")
for n in ("sll", "srl", "sra"): b(f"{n}_0", f"{m(n)} && s2[4:0] == 0 && s1 != 0", f"op_{n}"); b(f"{n}_31", f"{m(n)} && s2[4:0] == 31 && s1[31]", f"op_{n}")
for n, L in dict(lb=4, lh=2, sb=4, sh=2).items():
    for i in range(L): b(f"{n}_lane{i}", f"{m(n)} && ea[1:0] == {i * 4 // L}", f"op_{n}")
b("load_top", "o_lw && ea == 32'hfffffffc", "op_lw"); b("store_top", "o_sw && ea == 32'hfffffffc", "op_sw")
b("fetch_top", "pc == 32'hfffffffc", "op_jalr"); b("pc_wrap", "p1v && p1pc == 32'hfffffffc && pc == 0 && !p1jmp", "fetch_top")
b("jalr_odd", "o_jalr && ea[0]", "op_jalr"); b("jal_self", "o_jal && insn[31:12] == 0", "op_jal"); b("br_self", "isbr && btk && boff == 0", "tk_beq")
PC = {"ld": "p1ld", "mul": "p1mul", "div": "p1div", "alu": "p1alu", "link": "p1lnk"}; CC = {"alu": "isalu", "br": "isbr", "addr": "isst || isld", "div": "isdiv"}
for p, e in PC.items():
    for c, f in CC.items(): b(f"dep_{p}_{c}", f"p1v && {e} && p1rd != 0 && p1rd == insn[19:15] && ({f})", {"ld": "op_lw", "mul": "op_mul", "div": "op_div", "alu": "op_add", "link": "op_jal"}[p])
b("dep_div3", "isdiv && p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && p2dep", "dep_div_div")
b("divovf_then_rem_ovf", f"o_rem && s1 == {MIN} && s2 == {M1} && p1v && p1dovf", "divovf_rem", "divovf_div")
b("divovf_store", "o_sw && p1v && p1dovf && p1rd == insn[24:20] && p1rd != 0", "divovf_div"); b("div0_addr", "(isld || isst) && p1v && p1d0 && p1rd == insn[19:15] && p1rd != 0", "div0_div")
b("br_taken_x4", "isbr && btk && tkrun >= 3", "tk_beq", "tk_bge"); b("call_ret", "o_jalr && lkv && ({ea[31:1], 1'b0}) == lk && insn[19:15] != 0", "op_jal", "op_jalr")
b("load_after_store_same", "isld && lsv && ea == lsa && insn[19:15] != 0 && ea != 0", "op_sw")
# ngắt
SRC = ["timer", "ebreak", "buserr", "ext3", "ext4", "ext5"]
P_ = {0: ("op_timer",), 1: ("op_maskirq",), 2: ("op_maskirq",)}
for i, n in enumerate(SRC): B[f"irq_{n}"] = f"@ent && act_irq[{i}]"; PRE[f"irq_{n}"] = list(P_.get(i, ("op_maskirq",)))
b("irq_two", "@ent && two", "irq_ext3"); b("irq_ext_all", "@ent && &act_irq[5:3]", "irq_ext3"); b("irq_timer_ext", "@ent && act_irq[0] && |act_irq[5:3]", "irq_timer")
b("irq_ebreak_ext", "@ent && act_irq[1] && |act_irq[5:3]", "irq_ebreak"); b("irq_buserr_timer", "@ent && act_irq[2] && act_irq[0]", "irq_buserr", "irq_timer")
AR = "@newirq && !irq_act && "
for n, e in dict(div="divbusy", mul="mulbusy", shift="st[2]", load="st[0] && !rdy", store="st[1] && !rdy", fetch="st[6]").items(): b(f"arr_{n}", AR + e, "irq_ext3")
b("timer_in_div", "@texp && divbusy && !mask[0]", "irq_timer"); b("timer_with_ext", "@texp && |(irqin[5:3] & ~mask[5:3]) && !mask[0]", "irq_timer")
b("timer_rearm", "o_timer && res != 0 && insn[11:7] != 0", "op_timer"); b("irq_nest_wait", "@newirq && irq_act", "irq_ext3"); b("irq_back2back", "@ent && sret < 2", "irq_nest_wait", "op_retirq")
b("waitirq_32", "@wt == 31 && waiting", "op_waitirq"); b("remask_all", "o_maskirq && s1[5:0] == 6'h3f && res[5:0] != 6'h3f && insn[11:7] != 0", "irq_ext3")
b("retirq_resume", "@pv && p_act && !irq_act && sent", "op_retirq", "irq_ext3"); b("retirq_moved", "o_retirq && qmod && irqseen", "irq_ext3", "op_setq")
b("trap_in_irq", "@trap && !p_trap && irq_act", "irq_ext3"); b("irq_x3", "@ent && nent >= 2", "irq_back2back", "irq_nest_wait")
b("div0_in_irq", "isdiv && s2 == 0 && irq_act", "irq_ext3"); b("divovf_in_irq", f"o_div && s1 == {MIN} && s2 == {M1} && irq_act", "div0_in_irq", "irq_ext3")
b("mulh_min_in_irq", f"o_mulh && s1 == {MIN} && s2 == {MIN} && irq_act", "irq_ext3"); b("divovf_irq_next", "@ent && p1v && p1dovf && p1new", "divovf_div", "arr_div")
b("timer_irq_x2", "@ent && act_irq[0] && tent >= 1", "irq_timer", "irq_back2back"); b("fetch_top_in_irq", "pc == 32'hfffffffc && irq_act", "irq_ext3", "fetch_top")
b("timer_exp_at_entry", "@texp && ist != 0", "irq_timer"); b("buserr_div0", "@ent && act_irq[2] && p1v && p1d0 && sbe", "div0_addr", "irq_buserr")
V1 = list(B)                                       # kế hoạch v1, chốt trước mọi phép đo
# Kế hoạch v2, viết SAU khi thấy bộ sinh đã chỉnh tay phủ hết v1 trong khoảng 10^8 chu kỳ: mọi cặp có thứ tự của 16 sự kiện biên số học ở hai lệnh liên tiếp.
EV = ["div0_div", "div0_divu", "div0_rem", "div0_remu", "divovf_div", "divovf_rem", "mulh_min_min", "mulhsu_min_max", "mulhu_max_max", "add_ovf", "sub_ovf", "add_zero", "slt_min_max", "sltu_0_max", "blt_min_max", "beq_big"]
for i, x in enumerate(EV):
    for j, y in enumerate(EV): b(f"x_{x}__{y}", f"ev[{j}] && pev[{i}]", y, x)
COV = list(B)                                     # 429 bin tính coverage
# Điểm gần trúng: chỉ phần điều khiển của bin (đúng lệnh, đúng thứ tự), bỏ điều kiện dữ liệu. FPGA tìm điểm này, bộ giải lo phần dữ liệu. KHÔNG tính vào coverage.
EOP = {e: re.search(r"o_(\w+)", "o_" + e.split("_")[1] if e.startswith("div") else "o_" + e.split("_")[0])[1] for e in EV}; NEAR = {}
ONE = sorted(set(EOP.values()))
for x in ONE:
    for y in ONE: b(f"n_{x}__{y}", f"o_{y} && p1v && pop[{ONE.index(x)}] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj" + (" && btk" if y[0] == "b" else "") + (" && p1jmp" if x[0] == "b" else ""))   # nhánh: cần đúng đường đã rẽ, nếu không thì điều khiển đổi khi đổi dữ liệu
for x in EV:
    for y in EV: NEAR[f"x_{x}__{y}"] = f"n_{EOP[x]}__{EOP[y]}"
b("n_div_store", "o_sw && p1v && p1div && pfree && p1rd == insn[24:20] && p1rd != 0"); b("n_div_irq", "@ent && p1v && p1new && p1div && pfree"); b("n_div_act", "o_div && irq_act")
b("n_mulh_act", "o_mulh && irq_act && fcur"); b("n_ret", "o_jalr && lkv && fr[insn[19:15]]"); b("n_ldst", "isld && lsv && fr[insn[19:15]]")
NEAR.update(divovf_then_rem_ovf="n_div__rem", divovf_store="n_div_store", divovf_irq_next="n_div_irq", divovf_in_irq="n_div_act", mulh_min_in_irq="n_mulh_act", call_ret="n_ret", load_after_store_same="n_ldst", div0_addr="dep_div_addr")
TWO = [n for n in REAL if OPS[n].startswith("{7'd") and ", rs2, rs1" in OPS[n] and "7'h33" in OPS[n]] + "beq bne blt bge bltu bgeu".split()
for n in TWO: b(f"f_{n}", f"o_{n} && fcur")
for n in V1:
    if n not in NEAR and PRE[n] and PRE[n][0][3:] in TWO: NEAR[n] = "f_" + PRE[n][0][3:]
for n in COV: NEAR.setdefault(n, PRE[n][0] if PRE[n] else None)
BINS = list(B)
def near_ops(b):
    n = NEAR[b]
    if n is None: return []
    L = [x for x in re.findall(r"o_(\w+)", B[n]) if x in SEL]
    if n[:3] == "op_": L = [n[3:]]
    if n.startswith("n_") and "__" in n: L = n[2:].split("__")
    for k, v in dict(p1div="div", isdiv="rem", lkv="jal", isld="lw", isst="sw", lsv="sw").items(): L += [v] if k in B[n] else []
    return L + (["maskirq", "addi"] if "irq" in B[n] + b or "@" in B[n] + B[b] else [])

def verilog():
    N = len(BINS); o = "\n".join(f"  wire o_{n} = rv && {MATCH[n]};" for n in REAL)
    sel = "\n".join(f"      6'd{i}: ins = {OPS[n]};" for i, n in enumerate(SEL))
    hit = "\n".join(f"  assign h[{i}] = " + (B[n][1:] if B[n][0] == "@" else f"rv && ({B[n]})") + f";  // {n}" for i, n in enumerate(BINS))
    return f"""// SINH TỰ ĐỘNG bởi accel/gen.py, đừng sửa tay. {N} bin.
module regs_clr (input clk, input rst_n, input wen, input [5:0] waddr, input [5:0] raddr1, input [5:0] raddr2, input [31:0] wdata, output [31:0] rdata1, output [31:0] rdata2);
  reg [31:0] m [0:63]; reg [63:0] vld;     // bit hợp lệ: mọi thanh ghi đọc ra 0 sau reset, nên một phiên chỉ phụ thuộc vào stimulus của nó
  always @(posedge clk) begin if (wen) m[waddr] <= wdata; if (!rst_n) vld <= 0; else if (wen) vld[waddr] <= 1; end
  assign rdata1 = vld[raddr1] ? m[raddr1] : 0; assign rdata2 = vld[raddr2] ? m[raddr2] : 0;
endmodule
// v -> tín hiệu hợp lệ trên bus. [31:0] dữ liệu, [36:32] rd, [41:37] rs1, [46:42] rs2, [52:47] lệnh, [55:53] giá trị biên, [56] ready, [59:57] irq, [60] cho lệch địa chỉ
module legal (input [60:0] v, input instr, output [31:0] rdata);
  wire [31:0] x = v[31:0]; wire [4:0] rd = v[36:32], rs1 = v[41:37], rs2 = v[46:42]; wire [2:0] c = v[55:53]; wire mis = v[60]; reg [31:0] val, ins; reg [11:0] imm;
  always @(*) case (c) 2: val = x & 31; 3: val = 0; 4: val = 32'hffffffff; 5: val = 32'h80000000; 6: val = 32'h7fffffff; default: val = x; endcase
  always @(*) case (c) 2: imm = x[24:20] & 31; 3: imm = 0; 4: imm = 12'hfff; 5: imm = 12'h800; 6: imm = 12'h7ff; default: imm = x[31:20]; endcase
  wire [4:0] ars1 = mis ? rs1 : 5'd0; wire [11:0] aimm = mis ? imm : {{imm[11:2], 2'd0}};
  wire [12:0] off = {{imm[11:1], mis & imm[0], 1'b0}}; wire [20:0] joff = {{val[20:2], mis & val[1], 1'b0}};
  always @(*) case (v[52:47])
{sel}
  endcase
  assign rdata = instr ? ins : val;
endmodule
module pico_mon (input clk, input rst_n, input [60:0] v, output [{N-1}:0] hit, output dead, output [34:0] prov);
  wire trap, mvalid, minstr; wire [31:0] maddr, rdata, insn, s1, s2, res, pc, mask, pend, tmr, pinsn; wire [3:0] wstrb; wire rv0, pval; wire [7:0] st; wire [1:0] ist; wire irq_act;
  wire [31:0] irqin = {{26'd0, v[59:57], 3'd0}}; wire rdy = v[56] && mvalid; wire [4:0] ra, rb;
  legal g (.v(v), .instr(minstr), .rdata(rdata));
  picorv32 #(.ENABLE_COUNTERS(0), .ENABLE_MUL(1), .ENABLE_DIV(1), .ENABLE_IRQ(1)) u (.clk(clk), .resetn(rst_n), .trap(trap), .mem_valid(mvalid), .mem_instr(minstr), .mem_ready(rdy),
    .mem_addr(maddr), .mem_wstrb(wstrb), .mem_rdata(rdata), .pcpi_wr(1'b0), .pcpi_rd(32'd0), .pcpi_wait(1'b0), .pcpi_ready(1'b0), .irq(irqin), .pcpi_valid(pval), .pcpi_insn(pinsn),
    .rvfi_valid(rv0), .rvfi_insn(insn), .rvfi_rs1_rdata(s1), .rvfi_rs2_rdata(s2), .rvfi_rs1_addr(ra), .rvfi_rs2_addr(rb), .rvfi_rd_wdata(res), .rvfi_pc_rdata(pc),
    .dbg_state(st), .dbg_ist(ist), .dbg_act(irq_act), .dbg_mask(mask), .dbg_pend(pend), .dbg_timer(tmr));
  wire rv = rv0 && !trap; reg p_trap; assign dead = p_trap;
{o}
  wire [{N-1}:0] h; reg [31:0] fr; reg pfree; reg [9:0] p1rs; wire disj = p1rs[4:0] != insn[19:15] && p1rs[9:5] != insn[19:15] && p1rs[4:0] != insn[24:20] && p1rs[9:5] != insn[24:20];
  assign prov = {{rv, mvalid && rdy && minstr, mvalid && rdy && !minstr && wstrb == 0, insn}};   // nguồn gốc dữ liệu: lệnh vừa xong, nhịp nạp lệnh, nhịp đọc dữ liệu (máy chủ dùng để biết giá trị nào đến từ chu kỳ nào)
   // fr[i]: thanh ghi i vừa được nạp bằng lw, tức giá trị của nó hoàn toàn do stimulus quyết định
  wire fcur = fr[insn[19:15]] && fr[insn[24:20]] && insn[19:15] != insn[24:20];
  wire isdiv = o_div | o_divu | o_rem | o_remu, ismul = o_mul | o_mulh | o_mulhsu | o_mulhu, isbr = rv && insn[6:0] == 7'h63, isld = rv && insn[6:0] == 7'h03, isst = rv && insn[6:0] == 7'h23;
  wire isalu = rv && !isdiv && !ismul && (insn[6:0] == 7'h33 || insn[6:0] == 7'h13); wire lt = $signed(s1) < $signed(s2), ltu = s1 < s2;
  wire btk = (insn[14] ? (insn[13] ? ltu : lt) : s1 == s2) ^ insn[12]; wire big = s1[31:12] != 0 && s1[31:12] != 20'hfffff && s1[30:0] != 0 && s1 != 32'h7fffffff;
  wire [31:0] ea = s1 + (isst ? {{{{20{{insn[31]}}}}, insn[31:25], insn[11:7]}} : {{{{20{{insn[31]}}}}, insn[31:20]}}); wire [11:0] boff = {{insn[31], insn[7], insn[30:25], insn[11:8]}};
  wire isret = rv && insn[6:0] == 7'h0b && insn[31:25] == 2;
  wire divovf = o_div && s1 == 32'h80000000 && s2 == 32'hffffffff; wire [5:0] act_irq = pend[5:0] & ~mask[5:0]; wire two = (act_irq & (act_irq - 1)) != 0;
  wire dw = !mvalid && ist == 0 && !rv0;
  wire ent = ist == 2'd2, texp = tmr == 1; wire newirq = |(irqin[5:3] & ~mask[5:3]); wire waiting = st[6] && dw; wire divbusy = pval && pinsn[6:0] == 7'h33 && pinsn[14], mulbusy = pval && pinsn[6:0] == 7'h33 && !pinsn[14];
  // đang đợi trong waitirq: chưa có ngắt nào, lõi đứng ở fetch và không đòi lệnh
  reg [4:0] wt;
  reg p1v, p1jmp, p1ld, p1mul, p1div, p1alu, p1lnk, p1dovf, p1d0, p2dep, p1new, lkv, lsv, pv, p_act, sent, qmod, irqseen, sbe; reg [4:0] p1rd; reg [31:0] p1pc, lk, lsa; reg [2:0] tkrun; reg [1:0] sret, nent, tent;
  always @(posedge clk) if (!rst_n) begin p1v <= 0; p1jmp <= 0; p1ld <= 0; p1mul <= 0; p1div <= 0; p1alu <= 0; p1lnk <= 0; p1dovf <= 0; p1d0 <= 0; p2dep <= 0; p1new <= 0; lkv <= 0; lsv <= 0; pv <= 0; p_act <= 0;
      sent <= 0; qmod <= 0; irqseen <= 0; sbe <= 0; p1rd <= 0; p1pc <= 0; lk <= 0; lsa <= 0; tkrun <= 0; sret <= 3; nent <= 0; tent <= 0; p_trap <= 0; wt <= 0; end
    else begin pv <= 1; p_act <= irq_act; p_trap <= trap; wt <= waiting ? (wt == 31 ? 31 : wt + 1) : 0;
      if (rv) begin p1v <= 1; p1new <= 1; p1pc <= pc; p1rd <= insn[11:7]; p1jmp <= o_jal | o_jalr | isret | (isbr && btk); p1ld <= isld; p1mul <= ismul; p1div <= isdiv; p1alu <= isalu; p1lnk <= o_jal | o_jalr;
        p1dovf <= divovf; p1d0 <= isdiv && s2 == 0; p2dep <= isdiv && p1div && p1v && p1rd != 0 && p1rd == insn[19:15]; sbe <= 0;
        if ((o_jal || o_jalr) && insn[11:7] != 0) begin lkv <= 1; lk <= pc + 4; end
        if (isst) begin lsv <= 1; lsa <= ea; end
        if (isbr && btk) tkrun <= (tkrun == 7) ? 7 : tkrun + 1; else tkrun <= 0;
        if (o_setq && insn[8:7] == 0) qmod <= 1; if (isret) begin qmod <= 0; sret <= 0; end else if (sret != 3) sret <= sret + 1; end
      if (pend[2]) sbe <= 1;
      if (ent) begin p1new <= 0; sent <= 1; irqseen <= 1; qmod <= 0; nent <= (nent == 3) ? 3 : nent + 1; if (act_irq[0]) tent <= (tent == 3) ? 3 : tent + 1; end
      if (p_act && !irq_act) sent <= 0;
    end
  wire [{len(EV)-1}:0] ev = {{{", ".join(f"h[{BINS.index(x)}]" for x in reversed(EV))}}}; reg [{len(EV)-1}:0] pev; wire [{len(ONE)-1}:0] cop = {{{', '.join('o_' + x for x in reversed(ONE))}}}; reg [{len(ONE)-1}:0] pop;
  always @(posedge clk) if (!rst_n) begin pev <= 0; pop <= 0; fr <= 0; pfree <= 0; p1rs <= 0; end else if (rv) begin pev <= ev; pop <= cop; pfree <= fcur; p1rs <= insn[24:15]; if (!isbr && !isst && insn[11:7] != 0) fr[insn[11:7]] <= o_lw; end
{hit}
  assign hit = rst_n ? h : 0;
endmodule
"""

def core():
    s = open(os.path.join(D, "upstream/picorv32.v")).read()
    a = "\toutput reg trap,\n"; assert s.count(a) >= 1
    s = s.replace(a, a + "\toutput [7:0] dbg_state, output [1:0] dbg_ist, output dbg_act, output [31:0] dbg_mask, dbg_pend, dbg_timer,  // M19: chỉ đưa trạng thái ra cho monitor\n", 1)
    k = "`ifdef RISCV_FORMAL\n\treg dbg_irq_call;"; assert s.count(k) == 1
    s = s.replace(k, "\tassign dbg_state = cpu_state, dbg_ist = irq_state, dbg_act = irq_active, dbg_mask = irq_mask, dbg_pend = irq_pending, dbg_timer = timer;\n" + k)
    # khối thanh ghi ngoài có chân rst_n để xóa bit hợp lệ
    k = "`PICORV32_REGS cpuregs (\n"; assert s.count(k) == 1
    s = s.replace(k, k + "\t\t.rst_n(resetn),\n")
    return "`define RISCV_FORMAL\n`define PICORV32_REGS regs_clr\n" + s

def cls():
    return "\n".join(f"      {{3'd{c}, 3'd{i}}}: fo = 6'd{x};" for c, L in CLS.items() for i, x in enumerate(L))

if __name__ == "__main__":
    open(os.path.join(D, "pico_mon.v"), "w").write(verilog()); open(os.path.join(D, "pico_core.v"), "w").write(core())
    f = open(os.path.join(D, "hyaccel_lane.v.in")).read().replace("@CLS@", cls()).replace("@N@", str(len(BINS)))
    open(os.path.join(D, "hyaccel_lane.v"), "w").write(f)
    t = open(os.path.join(D, "hyaccel_top.v.in")).read().replace("@N@", str(len(BINS))); open(os.path.join(D, "hyaccel_top.v"), "w").write("// SINH TỰ ĐỘNG từ hyaccel_top.v.in\n" + t)
    open(os.path.join(D, "quartus/bins.txt"), "w").write("\n".join(COV) + "\n")
    print(len(COV), "bin,", len(BINS) - len(COV), "điểm gần trúng", EOP if len(sys.argv) > 1 else "")
