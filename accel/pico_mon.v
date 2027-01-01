// SINH TỰ ĐỘNG bởi accel/gen.py, đừng sửa tay. 628 bin.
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
  wire [4:0] ars1 = mis ? rs1 : 5'd0; wire [11:0] aimm = mis ? imm : {imm[11:2], 2'd0};
  wire [12:0] off = {imm[11:1], mis & imm[0], 1'b0}; wire [20:0] joff = {val[20:2], mis & val[1], 1'b0};
  always @(*) case (v[52:47])
      6'd0: ins = {7'd0, rs2, rs1, 3'd0, rd, 7'h33};
      6'd1: ins = {7'd0, rs2, rs1, 3'd1, rd, 7'h33};
      6'd2: ins = {7'd0, rs2, rs1, 3'd2, rd, 7'h33};
      6'd3: ins = {7'd0, rs2, rs1, 3'd3, rd, 7'h33};
      6'd4: ins = {7'd0, rs2, rs1, 3'd4, rd, 7'h33};
      6'd5: ins = {7'd0, rs2, rs1, 3'd5, rd, 7'h33};
      6'd6: ins = {7'd0, rs2, rs1, 3'd6, rd, 7'h33};
      6'd7: ins = {7'd0, rs2, rs1, 3'd7, rd, 7'h33};
      6'd8: ins = {7'd32, rs2, rs1, 3'd0, rd, 7'h33};
      6'd9: ins = {7'd32, rs2, rs1, 3'd5, rd, 7'h33};
      6'd10: ins = {7'd1, rs2, rs1, 3'd0, rd, 7'h33};
      6'd11: ins = {7'd1, rs2, rs1, 3'd1, rd, 7'h33};
      6'd12: ins = {7'd1, rs2, rs1, 3'd2, rd, 7'h33};
      6'd13: ins = {7'd1, rs2, rs1, 3'd3, rd, 7'h33};
      6'd14: ins = {7'd1, rs2, rs1, 3'd4, rd, 7'h33};
      6'd15: ins = {7'd1, rs2, rs1, 3'd5, rd, 7'h33};
      6'd16: ins = {7'd1, rs2, rs1, 3'd6, rd, 7'h33};
      6'd17: ins = {7'd1, rs2, rs1, 3'd7, rd, 7'h33};
      6'd18: ins = {imm, rs1, 3'd0, rd, 7'h13};
      6'd19: ins = {imm, rs1, 3'd2, rd, 7'h13};
      6'd20: ins = {imm, rs1, 3'd3, rd, 7'h13};
      6'd21: ins = {imm, rs1, 3'd4, rd, 7'h13};
      6'd22: ins = {imm, rs1, 3'd6, rd, 7'h13};
      6'd23: ins = {imm, rs1, 3'd7, rd, 7'h13};
      6'd24: ins = {7'd0, rs2, rs1, 3'd1, rd, 7'h13};
      6'd25: ins = {7'd0, rs2, rs1, 3'd5, rd, 7'h13};
      6'd26: ins = {7'd32, rs2, rs1, 3'd5, rd, 7'h13};
      6'd27: ins = {aimm, ars1, 3'd0, rd, 7'h03};
      6'd28: ins = {aimm, ars1, 3'd1, rd, 7'h03};
      6'd29: ins = {aimm, ars1, 3'd2, rd, 7'h03};
      6'd30: ins = {aimm, ars1, 3'd4, rd, 7'h03};
      6'd31: ins = {aimm, ars1, 3'd5, rd, 7'h03};
      6'd32: ins = {aimm[11:5], rs2, ars1, 3'd0, aimm[4:0], 7'h23};
      6'd33: ins = {aimm[11:5], rs2, ars1, 3'd1, aimm[4:0], 7'h23};
      6'd34: ins = {aimm[11:5], rs2, ars1, 3'd2, aimm[4:0], 7'h23};
      6'd35: ins = {off[12], off[10:5], rs2, rs1, 3'd0, off[4:1], off[11], 7'h63};
      6'd36: ins = {off[12], off[10:5], rs2, rs1, 3'd1, off[4:1], off[11], 7'h63};
      6'd37: ins = {off[12], off[10:5], rs2, rs1, 3'd4, off[4:1], off[11], 7'h63};
      6'd38: ins = {off[12], off[10:5], rs2, rs1, 3'd5, off[4:1], off[11], 7'h63};
      6'd39: ins = {off[12], off[10:5], rs2, rs1, 3'd6, off[4:1], off[11], 7'h63};
      6'd40: ins = {off[12], off[10:5], rs2, rs1, 3'd7, off[4:1], off[11], 7'h63};
      6'd41: ins = {val[31:12], rd, 7'h37};
      6'd42: ins = {val[31:12], rd, 7'h17};
      6'd43: ins = {joff[20], joff[10:1], joff[11], joff[19:12], rd, 7'h6f};
      6'd44: ins = {aimm, ars1, 3'd0, rd, 7'h67};
      6'd45: ins = {7'd0, 5'd0, 3'd0, rs1[1:0], 3'd4, rd, 7'h0b};
      6'd46: ins = {7'd1, 5'd0, rs1, 3'd2, 3'd0, rd[1:0], 7'h0b};
      6'd47: ins = {7'd2, 25'h0000b};
      6'd48: ins = {7'd3, 5'd0, rs1, 3'd6, rd, 7'h0b};
      6'd49: ins = {7'd4, 5'd0, 5'd0, 3'd4, rd, 7'h0b};
      6'd50: ins = {7'd5, 5'd0, rs1, 3'd6, rd, 7'h0b};
      6'd51: ins = 32'h00100073;
      6'd52: ins = 32'h00000073;
      6'd53: ins = 32'hffffffff;
      6'd54: ins = {val[31:12], rd, 7'h37};
      6'd55: ins = {imm, rs1, 3'd0, rd, 7'h13};
      6'd56: ins = {7'd1, rs2, rs1, 3'd4, rd, 7'h33};
      6'd57: ins = {7'd1, rs2, rs1, 3'd6, rd, 7'h33};
      6'd58: ins = {aimm, ars1, 3'd2, rd, 7'h03};
      6'd59: ins = {aimm[11:5], rs2, ars1, 3'd2, aimm[4:0], 7'h23};
      6'd60: ins = {off[12], off[10:5], rs2, rs1, 3'd0, off[4:1], off[11], 7'h63};
      6'd61: ins = {joff[20], joff[10:1], joff[11], joff[19:12], rd, 7'h6f};
      6'd62: ins = {aimm, ars1, 3'd2, rd, 7'h03};
      6'd63: ins = {imm, rs1, 3'd0, rd, 7'h13};
  endcase
  assign rdata = instr ? ins : val;
endmodule
module pico_mon (input clk, input rst_n, input [60:0] v, output [627:0] hit, output dead, output [34:0] prov);
  wire trap, mvalid, minstr; wire [31:0] maddr, rdata, insn, s1, s2, res, pc, mask, pend, tmr, pinsn; wire [3:0] wstrb; wire rv0, pval; wire [7:0] st; wire [1:0] ist; wire irq_act;
  wire [31:0] irqin = {26'd0, v[59:57], 3'd0}; wire rdy = v[56] && mvalid; wire [4:0] ra, rb;
  legal g (.v(v), .instr(minstr), .rdata(rdata));
  picorv32 #(.ENABLE_COUNTERS(0), .ENABLE_MUL(1), .ENABLE_DIV(1), .ENABLE_IRQ(1)) u (.clk(clk), .resetn(rst_n), .trap(trap), .mem_valid(mvalid), .mem_instr(minstr), .mem_ready(rdy),
    .mem_addr(maddr), .mem_wstrb(wstrb), .mem_rdata(rdata), .pcpi_wr(1'b0), .pcpi_rd(32'd0), .pcpi_wait(1'b0), .pcpi_ready(1'b0), .irq(irqin), .pcpi_valid(pval), .pcpi_insn(pinsn),
    .rvfi_valid(rv0), .rvfi_insn(insn), .rvfi_rs1_rdata(s1), .rvfi_rs2_rdata(s2), .rvfi_rs1_addr(ra), .rvfi_rs2_addr(rb), .rvfi_rd_wdata(res), .rvfi_pc_rdata(pc),
    .dbg_state(st), .dbg_ist(ist), .dbg_act(irq_act), .dbg_mask(mask), .dbg_pend(pend), .dbg_timer(tmr));
  wire rv = rv0 && !trap; reg p_trap; assign dead = p_trap;
  wire o_add = rv && insn[6:0] == 7'h33 && insn[14:12] == 0 && insn[31:25] == 0;
  wire o_sll = rv && insn[6:0] == 7'h33 && insn[14:12] == 1 && insn[31:25] == 0;
  wire o_slt = rv && insn[6:0] == 7'h33 && insn[14:12] == 2 && insn[31:25] == 0;
  wire o_sltu = rv && insn[6:0] == 7'h33 && insn[14:12] == 3 && insn[31:25] == 0;
  wire o_xor = rv && insn[6:0] == 7'h33 && insn[14:12] == 4 && insn[31:25] == 0;
  wire o_srl = rv && insn[6:0] == 7'h33 && insn[14:12] == 5 && insn[31:25] == 0;
  wire o_or = rv && insn[6:0] == 7'h33 && insn[14:12] == 6 && insn[31:25] == 0;
  wire o_and = rv && insn[6:0] == 7'h33 && insn[14:12] == 7 && insn[31:25] == 0;
  wire o_sub = rv && insn[6:0] == 7'h33 && insn[14:12] == 0 && insn[31:25] == 32;
  wire o_sra = rv && insn[6:0] == 7'h33 && insn[14:12] == 5 && insn[31:25] == 32;
  wire o_mul = rv && insn[6:0] == 7'h33 && insn[14:12] == 0 && insn[31:25] == 1;
  wire o_mulh = rv && insn[6:0] == 7'h33 && insn[14:12] == 1 && insn[31:25] == 1;
  wire o_mulhsu = rv && insn[6:0] == 7'h33 && insn[14:12] == 2 && insn[31:25] == 1;
  wire o_mulhu = rv && insn[6:0] == 7'h33 && insn[14:12] == 3 && insn[31:25] == 1;
  wire o_div = rv && insn[6:0] == 7'h33 && insn[14:12] == 4 && insn[31:25] == 1;
  wire o_divu = rv && insn[6:0] == 7'h33 && insn[14:12] == 5 && insn[31:25] == 1;
  wire o_rem = rv && insn[6:0] == 7'h33 && insn[14:12] == 6 && insn[31:25] == 1;
  wire o_remu = rv && insn[6:0] == 7'h33 && insn[14:12] == 7 && insn[31:25] == 1;
  wire o_addi = rv && insn[6:0] == 7'h13 && insn[14:12] == 0;
  wire o_slti = rv && insn[6:0] == 7'h13 && insn[14:12] == 2;
  wire o_sltiu = rv && insn[6:0] == 7'h13 && insn[14:12] == 3;
  wire o_xori = rv && insn[6:0] == 7'h13 && insn[14:12] == 4;
  wire o_ori = rv && insn[6:0] == 7'h13 && insn[14:12] == 6;
  wire o_andi = rv && insn[6:0] == 7'h13 && insn[14:12] == 7;
  wire o_slli = rv && insn[6:0] == 7'h13 && insn[14:12] == 1 && insn[31:25] == 0;
  wire o_srli = rv && insn[6:0] == 7'h13 && insn[14:12] == 5 && insn[31:25] == 0;
  wire o_srai = rv && insn[6:0] == 7'h13 && insn[14:12] == 5 && insn[31:25] == 32;
  wire o_lb = rv && insn[6:0] == 7'h03 && insn[14:12] == 0;
  wire o_lh = rv && insn[6:0] == 7'h03 && insn[14:12] == 1;
  wire o_lw = rv && insn[6:0] == 7'h03 && insn[14:12] == 2;
  wire o_lbu = rv && insn[6:0] == 7'h03 && insn[14:12] == 4;
  wire o_lhu = rv && insn[6:0] == 7'h03 && insn[14:12] == 5;
  wire o_sb = rv && insn[6:0] == 7'h23 && insn[14:12] == 0;
  wire o_sh = rv && insn[6:0] == 7'h23 && insn[14:12] == 1;
  wire o_sw = rv && insn[6:0] == 7'h23 && insn[14:12] == 2;
  wire o_beq = rv && insn[6:0] == 7'h63 && insn[14:12] == 0;
  wire o_bne = rv && insn[6:0] == 7'h63 && insn[14:12] == 1;
  wire o_blt = rv && insn[6:0] == 7'h63 && insn[14:12] == 4;
  wire o_bge = rv && insn[6:0] == 7'h63 && insn[14:12] == 5;
  wire o_bltu = rv && insn[6:0] == 7'h63 && insn[14:12] == 6;
  wire o_bgeu = rv && insn[6:0] == 7'h63 && insn[14:12] == 7;
  wire o_lui = rv && insn[6:0] == 7'h37;
  wire o_auipc = rv && insn[6:0] == 7'h17;
  wire o_jal = rv && insn[6:0] == 7'h6f;
  wire o_jalr = rv && insn[6:0] == 7'h67 && insn[14:12] == 0;
  wire o_getq = rv && insn[6:0] == 7'h0b && insn[31:25] == 0;
  wire o_setq = rv && insn[6:0] == 7'h0b && insn[31:25] == 1;
  wire o_retirq = rv && insn[6:0] == 7'h0b && insn[31:25] == 2;
  wire o_maskirq = rv && insn[6:0] == 7'h0b && insn[31:25] == 3;
  wire o_waitirq = rv && insn[6:0] == 7'h0b && insn[31:25] == 4;
  wire o_timer = rv && insn[6:0] == 7'h0b && insn[31:25] == 5;
  wire [627:0] h; reg [31:0] fr; reg pfree; reg [9:0] p1rs; wire disj = p1rs[4:0] != insn[19:15] && p1rs[9:5] != insn[19:15] && p1rs[4:0] != insn[24:20] && p1rs[9:5] != insn[24:20];
  assign prov = {rv, mvalid && rdy && minstr, mvalid && rdy && !minstr && wstrb == 0, insn};   // nguồn gốc dữ liệu: lệnh vừa xong, nhịp nạp lệnh, nhịp đọc dữ liệu (máy chủ dùng để biết giá trị nào đến từ chu kỳ nào)
   // fr[i]: thanh ghi i vừa được nạp bằng lw, tức giá trị của nó hoàn toàn do stimulus quyết định
  wire fcur = fr[insn[19:15]] && fr[insn[24:20]] && insn[19:15] != insn[24:20];
  wire isdiv = o_div | o_divu | o_rem | o_remu, ismul = o_mul | o_mulh | o_mulhsu | o_mulhu, isbr = rv && insn[6:0] == 7'h63, isld = rv && insn[6:0] == 7'h03, isst = rv && insn[6:0] == 7'h23;
  wire isalu = rv && !isdiv && !ismul && (insn[6:0] == 7'h33 || insn[6:0] == 7'h13); wire lt = $signed(s1) < $signed(s2), ltu = s1 < s2;
  wire btk = (insn[14] ? (insn[13] ? ltu : lt) : s1 == s2) ^ insn[12]; wire big = s1[31:12] != 0 && s1[31:12] != 20'hfffff && s1[30:0] != 0 && s1 != 32'h7fffffff;
  wire [31:0] ea = s1 + (isst ? {{20{insn[31]}}, insn[31:25], insn[11:7]} : {{20{insn[31]}}, insn[31:20]}); wire [11:0] boff = {insn[31], insn[7], insn[30:25], insn[11:8]};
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
  wire [15:0] ev = {h[78], h[79], h[81], h[80], h[82], h[84], h[83], h[59], h[58], h[57], h[56], h[55], h[54], h[53], h[52], h[51]}; reg [15:0] pev; wire [12:0] cop = {o_sub, o_sltu, o_slt, o_remu, o_rem, o_mulhu, o_mulhsu, o_mulh, o_divu, o_div, o_blt, o_beq, o_add}; reg [12:0] pop;
  always @(posedge clk) if (!rst_n) begin pev <= 0; pop <= 0; fr <= 0; pfree <= 0; p1rs <= 0; end else if (rv) begin pev <= ev; pop <= cop; pfree <= fcur; p1rs <= insn[24:15]; if (!isbr && !isst && insn[11:7] != 0) fr[insn[11:7]] <= o_lw; end
  assign h[0] = rv && (o_add);  // op_add
  assign h[1] = rv && (o_sll);  // op_sll
  assign h[2] = rv && (o_slt);  // op_slt
  assign h[3] = rv && (o_sltu);  // op_sltu
  assign h[4] = rv && (o_xor);  // op_xor
  assign h[5] = rv && (o_srl);  // op_srl
  assign h[6] = rv && (o_or);  // op_or
  assign h[7] = rv && (o_and);  // op_and
  assign h[8] = rv && (o_sub);  // op_sub
  assign h[9] = rv && (o_sra);  // op_sra
  assign h[10] = rv && (o_mul);  // op_mul
  assign h[11] = rv && (o_mulh);  // op_mulh
  assign h[12] = rv && (o_mulhsu);  // op_mulhsu
  assign h[13] = rv && (o_mulhu);  // op_mulhu
  assign h[14] = rv && (o_div);  // op_div
  assign h[15] = rv && (o_divu);  // op_divu
  assign h[16] = rv && (o_rem);  // op_rem
  assign h[17] = rv && (o_remu);  // op_remu
  assign h[18] = rv && (o_addi);  // op_addi
  assign h[19] = rv && (o_slti);  // op_slti
  assign h[20] = rv && (o_sltiu);  // op_sltiu
  assign h[21] = rv && (o_xori);  // op_xori
  assign h[22] = rv && (o_ori);  // op_ori
  assign h[23] = rv && (o_andi);  // op_andi
  assign h[24] = rv && (o_slli);  // op_slli
  assign h[25] = rv && (o_srli);  // op_srli
  assign h[26] = rv && (o_srai);  // op_srai
  assign h[27] = rv && (o_lb);  // op_lb
  assign h[28] = rv && (o_lh);  // op_lh
  assign h[29] = rv && (o_lw);  // op_lw
  assign h[30] = rv && (o_lbu);  // op_lbu
  assign h[31] = rv && (o_lhu);  // op_lhu
  assign h[32] = rv && (o_sb);  // op_sb
  assign h[33] = rv && (o_sh);  // op_sh
  assign h[34] = rv && (o_sw);  // op_sw
  assign h[35] = rv && (o_beq);  // op_beq
  assign h[36] = rv && (o_bne);  // op_bne
  assign h[37] = rv && (o_blt);  // op_blt
  assign h[38] = rv && (o_bge);  // op_bge
  assign h[39] = rv && (o_bltu);  // op_bltu
  assign h[40] = rv && (o_bgeu);  // op_bgeu
  assign h[41] = rv && (o_lui);  // op_lui
  assign h[42] = rv && (o_auipc);  // op_auipc
  assign h[43] = rv && (o_jal);  // op_jal
  assign h[44] = rv && (o_jalr);  // op_jalr
  assign h[45] = rv && (o_getq);  // op_getq
  assign h[46] = rv && (o_setq);  // op_setq
  assign h[47] = rv && (o_retirq);  // op_retirq
  assign h[48] = rv && (o_maskirq);  // op_maskirq
  assign h[49] = rv && (o_waitirq);  // op_waitirq
  assign h[50] = rv && (o_timer);  // op_timer
  assign h[51] = rv && (o_div && s2 == 0 && s1 != 0);  // div0_div
  assign h[52] = rv && (o_divu && s2 == 0 && s1 != 0);  // div0_divu
  assign h[53] = rv && (o_rem && s2 == 0 && s1 != 0);  // div0_rem
  assign h[54] = rv && (o_remu && s2 == 0 && s1 != 0);  // div0_remu
  assign h[55] = rv && (o_div && s1 == 32'h80000000 && s2 == 32'hffffffff);  // divovf_div
  assign h[56] = rv && (o_rem && s1 == 32'h80000000 && s2 == 32'hffffffff);  // divovf_rem
  assign h[57] = rv && (o_mulh && s1 == 32'h80000000 && s2 == 32'h80000000);  // mulh_min_min
  assign h[58] = rv && (o_mulhsu && s1 == 32'h80000000 && s2 == 32'hffffffff);  // mulhsu_min_max
  assign h[59] = rv && (o_mulhu && s1 == 32'hffffffff && s2 == 32'hffffffff);  // mulhu_max_max
  assign h[60] = rv && (o_rem && s1[31] && !s2[31] && res[31]);  // rem_neg_pos
  assign h[61] = rv && (o_div && s1 == s2 && ra != rb && big);  // div_self_big
  assign h[62] = rv && (o_beq && btk);  // tk_beq
  assign h[63] = rv && (o_beq && !btk);  // nt_beq
  assign h[64] = rv && (o_bne && btk);  // tk_bne
  assign h[65] = rv && (o_bne && !btk);  // nt_bne
  assign h[66] = rv && (o_blt && btk);  // tk_blt
  assign h[67] = rv && (o_blt && !btk);  // nt_blt
  assign h[68] = rv && (o_bge && btk);  // tk_bge
  assign h[69] = rv && (o_bge && !btk);  // nt_bge
  assign h[70] = rv && (o_bltu && btk);  // tk_bltu
  assign h[71] = rv && (o_bltu && !btk);  // nt_bltu
  assign h[72] = rv && (o_bgeu && btk);  // tk_bgeu
  assign h[73] = rv && (o_bgeu && !btk);  // nt_bgeu
  assign h[74] = rv && (o_blt && s1 == s2 && ra != rb && s1 != 0);  // eq_blt
  assign h[75] = rv && (o_bge && s1 == s2 && ra != rb && s1 != 0);  // eq_bge
  assign h[76] = rv && (o_bltu && s1 == s2 && ra != rb && s1 != 0);  // eq_bltu
  assign h[77] = rv && (o_bgeu && s1 == s2 && ra != rb && s1 != 0);  // eq_bgeu
  assign h[78] = rv && (o_beq && s1 == s2 && ra != rb && big);  // beq_big
  assign h[79] = rv && (o_blt && s1 == 32'h80000000 && s2 == 32'h7fffffff);  // blt_min_max
  assign h[80] = rv && (o_slt && s1 == 32'h80000000 && s2 == 32'h7fffffff);  // slt_min_max
  assign h[81] = rv && (o_sltu && s1 == 0 && s2 == 32'hffffffff);  // sltu_0_max
  assign h[82] = rv && (o_add && s1 != 0 && s2 != 0 && s1 + s2 == 0);  // add_zero
  assign h[83] = rv && (o_add && !s1[31] && !s2[31] && res[31] && insn[11:7] != 0);  // add_ovf
  assign h[84] = rv && (o_sub && s1[31] && !s2[31] && !res[31] && insn[11:7] != 0);  // sub_ovf
  assign h[85] = rv && (o_sll && s2[4:0] == 0 && s1 != 0);  // sll_0
  assign h[86] = rv && (o_sll && s2[4:0] == 31 && s1[31]);  // sll_31
  assign h[87] = rv && (o_srl && s2[4:0] == 0 && s1 != 0);  // srl_0
  assign h[88] = rv && (o_srl && s2[4:0] == 31 && s1[31]);  // srl_31
  assign h[89] = rv && (o_sra && s2[4:0] == 0 && s1 != 0);  // sra_0
  assign h[90] = rv && (o_sra && s2[4:0] == 31 && s1[31]);  // sra_31
  assign h[91] = rv && (o_lb && ea[1:0] == 0);  // lb_lane0
  assign h[92] = rv && (o_lb && ea[1:0] == 1);  // lb_lane1
  assign h[93] = rv && (o_lb && ea[1:0] == 2);  // lb_lane2
  assign h[94] = rv && (o_lb && ea[1:0] == 3);  // lb_lane3
  assign h[95] = rv && (o_lh && ea[1:0] == 0);  // lh_lane0
  assign h[96] = rv && (o_lh && ea[1:0] == 2);  // lh_lane1
  assign h[97] = rv && (o_sb && ea[1:0] == 0);  // sb_lane0
  assign h[98] = rv && (o_sb && ea[1:0] == 1);  // sb_lane1
  assign h[99] = rv && (o_sb && ea[1:0] == 2);  // sb_lane2
  assign h[100] = rv && (o_sb && ea[1:0] == 3);  // sb_lane3
  assign h[101] = rv && (o_sh && ea[1:0] == 0);  // sh_lane0
  assign h[102] = rv && (o_sh && ea[1:0] == 2);  // sh_lane1
  assign h[103] = rv && (o_lw && ea == 32'hfffffffc);  // load_top
  assign h[104] = rv && (o_sw && ea == 32'hfffffffc);  // store_top
  assign h[105] = rv && (pc == 32'hfffffffc);  // fetch_top
  assign h[106] = rv && (p1v && p1pc == 32'hfffffffc && pc == 0 && !p1jmp);  // pc_wrap
  assign h[107] = rv && (o_jalr && ea[0]);  // jalr_odd
  assign h[108] = rv && (o_jal && insn[31:12] == 0);  // jal_self
  assign h[109] = rv && (isbr && btk && boff == 0);  // br_self
  assign h[110] = rv && (p1v && p1ld && p1rd != 0 && p1rd == insn[19:15] && (isalu));  // dep_ld_alu
  assign h[111] = rv && (p1v && p1ld && p1rd != 0 && p1rd == insn[19:15] && (isbr));  // dep_ld_br
  assign h[112] = rv && (p1v && p1ld && p1rd != 0 && p1rd == insn[19:15] && (isst || isld));  // dep_ld_addr
  assign h[113] = rv && (p1v && p1ld && p1rd != 0 && p1rd == insn[19:15] && (isdiv));  // dep_ld_div
  assign h[114] = rv && (p1v && p1mul && p1rd != 0 && p1rd == insn[19:15] && (isalu));  // dep_mul_alu
  assign h[115] = rv && (p1v && p1mul && p1rd != 0 && p1rd == insn[19:15] && (isbr));  // dep_mul_br
  assign h[116] = rv && (p1v && p1mul && p1rd != 0 && p1rd == insn[19:15] && (isst || isld));  // dep_mul_addr
  assign h[117] = rv && (p1v && p1mul && p1rd != 0 && p1rd == insn[19:15] && (isdiv));  // dep_mul_div
  assign h[118] = rv && (p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && (isalu));  // dep_div_alu
  assign h[119] = rv && (p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && (isbr));  // dep_div_br
  assign h[120] = rv && (p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && (isst || isld));  // dep_div_addr
  assign h[121] = rv && (p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && (isdiv));  // dep_div_div
  assign h[122] = rv && (p1v && p1alu && p1rd != 0 && p1rd == insn[19:15] && (isalu));  // dep_alu_alu
  assign h[123] = rv && (p1v && p1alu && p1rd != 0 && p1rd == insn[19:15] && (isbr));  // dep_alu_br
  assign h[124] = rv && (p1v && p1alu && p1rd != 0 && p1rd == insn[19:15] && (isst || isld));  // dep_alu_addr
  assign h[125] = rv && (p1v && p1alu && p1rd != 0 && p1rd == insn[19:15] && (isdiv));  // dep_alu_div
  assign h[126] = rv && (p1v && p1lnk && p1rd != 0 && p1rd == insn[19:15] && (isalu));  // dep_link_alu
  assign h[127] = rv && (p1v && p1lnk && p1rd != 0 && p1rd == insn[19:15] && (isbr));  // dep_link_br
  assign h[128] = rv && (p1v && p1lnk && p1rd != 0 && p1rd == insn[19:15] && (isst || isld));  // dep_link_addr
  assign h[129] = rv && (p1v && p1lnk && p1rd != 0 && p1rd == insn[19:15] && (isdiv));  // dep_link_div
  assign h[130] = rv && (isdiv && p1v && p1div && p1rd != 0 && p1rd == insn[19:15] && p2dep);  // dep_div3
  assign h[131] = rv && (o_rem && s1 == 32'h80000000 && s2 == 32'hffffffff && p1v && p1dovf);  // divovf_then_rem_ovf
  assign h[132] = rv && (o_sw && p1v && p1dovf && p1rd == insn[24:20] && p1rd != 0);  // divovf_store
  assign h[133] = rv && ((isld || isst) && p1v && p1d0 && p1rd == insn[19:15] && p1rd != 0);  // div0_addr
  assign h[134] = rv && (isbr && btk && tkrun >= 3);  // br_taken_x4
  assign h[135] = rv && (o_jalr && lkv && ({ea[31:1], 1'b0}) == lk && insn[19:15] != 0);  // call_ret
  assign h[136] = rv && (isld && lsv && ea == lsa && insn[19:15] != 0 && ea != 0);  // load_after_store_same
  assign h[137] = ent && act_irq[0];  // irq_timer
  assign h[138] = ent && act_irq[1];  // irq_ebreak
  assign h[139] = ent && act_irq[2];  // irq_buserr
  assign h[140] = ent && act_irq[3];  // irq_ext3
  assign h[141] = ent && act_irq[4];  // irq_ext4
  assign h[142] = ent && act_irq[5];  // irq_ext5
  assign h[143] = ent && two;  // irq_two
  assign h[144] = ent && &act_irq[5:3];  // irq_ext_all
  assign h[145] = ent && act_irq[0] && |act_irq[5:3];  // irq_timer_ext
  assign h[146] = ent && act_irq[1] && |act_irq[5:3];  // irq_ebreak_ext
  assign h[147] = ent && act_irq[2] && act_irq[0];  // irq_buserr_timer
  assign h[148] = newirq && !irq_act && divbusy;  // arr_div
  assign h[149] = newirq && !irq_act && mulbusy;  // arr_mul
  assign h[150] = newirq && !irq_act && st[2];  // arr_shift
  assign h[151] = newirq && !irq_act && st[0] && !rdy;  // arr_load
  assign h[152] = newirq && !irq_act && st[1] && !rdy;  // arr_store
  assign h[153] = newirq && !irq_act && st[6];  // arr_fetch
  assign h[154] = texp && divbusy && !mask[0];  // timer_in_div
  assign h[155] = texp && |(irqin[5:3] & ~mask[5:3]) && !mask[0];  // timer_with_ext
  assign h[156] = rv && (o_timer && res != 0 && insn[11:7] != 0);  // timer_rearm
  assign h[157] = newirq && irq_act;  // irq_nest_wait
  assign h[158] = ent && sret < 2;  // irq_back2back
  assign h[159] = wt == 31 && waiting;  // waitirq_32
  assign h[160] = rv && (o_maskirq && s1[5:0] == 6'h3f && res[5:0] != 6'h3f && insn[11:7] != 0);  // remask_all
  assign h[161] = pv && p_act && !irq_act && sent;  // retirq_resume
  assign h[162] = rv && (o_retirq && qmod && irqseen);  // retirq_moved
  assign h[163] = trap && !p_trap && irq_act;  // trap_in_irq
  assign h[164] = ent && nent >= 2;  // irq_x3
  assign h[165] = rv && (isdiv && s2 == 0 && irq_act);  // div0_in_irq
  assign h[166] = rv && (o_div && s1 == 32'h80000000 && s2 == 32'hffffffff && irq_act);  // divovf_in_irq
  assign h[167] = rv && (o_mulh && s1 == 32'h80000000 && s2 == 32'h80000000 && irq_act);  // mulh_min_in_irq
  assign h[168] = ent && p1v && p1dovf && p1new;  // divovf_irq_next
  assign h[169] = ent && act_irq[0] && tent >= 1;  // timer_irq_x2
  assign h[170] = rv && (pc == 32'hfffffffc && irq_act);  // fetch_top_in_irq
  assign h[171] = texp && ist != 0;  // timer_exp_at_entry
  assign h[172] = ent && act_irq[2] && p1v && p1d0 && sbe;  // buserr_div0
  assign h[173] = rv && (ev[0] && pev[0]);  // x_div0_div__div0_div
  assign h[174] = rv && (ev[1] && pev[0]);  // x_div0_div__div0_divu
  assign h[175] = rv && (ev[2] && pev[0]);  // x_div0_div__div0_rem
  assign h[176] = rv && (ev[3] && pev[0]);  // x_div0_div__div0_remu
  assign h[177] = rv && (ev[4] && pev[0]);  // x_div0_div__divovf_div
  assign h[178] = rv && (ev[5] && pev[0]);  // x_div0_div__divovf_rem
  assign h[179] = rv && (ev[6] && pev[0]);  // x_div0_div__mulh_min_min
  assign h[180] = rv && (ev[7] && pev[0]);  // x_div0_div__mulhsu_min_max
  assign h[181] = rv && (ev[8] && pev[0]);  // x_div0_div__mulhu_max_max
  assign h[182] = rv && (ev[9] && pev[0]);  // x_div0_div__add_ovf
  assign h[183] = rv && (ev[10] && pev[0]);  // x_div0_div__sub_ovf
  assign h[184] = rv && (ev[11] && pev[0]);  // x_div0_div__add_zero
  assign h[185] = rv && (ev[12] && pev[0]);  // x_div0_div__slt_min_max
  assign h[186] = rv && (ev[13] && pev[0]);  // x_div0_div__sltu_0_max
  assign h[187] = rv && (ev[14] && pev[0]);  // x_div0_div__blt_min_max
  assign h[188] = rv && (ev[15] && pev[0]);  // x_div0_div__beq_big
  assign h[189] = rv && (ev[0] && pev[1]);  // x_div0_divu__div0_div
  assign h[190] = rv && (ev[1] && pev[1]);  // x_div0_divu__div0_divu
  assign h[191] = rv && (ev[2] && pev[1]);  // x_div0_divu__div0_rem
  assign h[192] = rv && (ev[3] && pev[1]);  // x_div0_divu__div0_remu
  assign h[193] = rv && (ev[4] && pev[1]);  // x_div0_divu__divovf_div
  assign h[194] = rv && (ev[5] && pev[1]);  // x_div0_divu__divovf_rem
  assign h[195] = rv && (ev[6] && pev[1]);  // x_div0_divu__mulh_min_min
  assign h[196] = rv && (ev[7] && pev[1]);  // x_div0_divu__mulhsu_min_max
  assign h[197] = rv && (ev[8] && pev[1]);  // x_div0_divu__mulhu_max_max
  assign h[198] = rv && (ev[9] && pev[1]);  // x_div0_divu__add_ovf
  assign h[199] = rv && (ev[10] && pev[1]);  // x_div0_divu__sub_ovf
  assign h[200] = rv && (ev[11] && pev[1]);  // x_div0_divu__add_zero
  assign h[201] = rv && (ev[12] && pev[1]);  // x_div0_divu__slt_min_max
  assign h[202] = rv && (ev[13] && pev[1]);  // x_div0_divu__sltu_0_max
  assign h[203] = rv && (ev[14] && pev[1]);  // x_div0_divu__blt_min_max
  assign h[204] = rv && (ev[15] && pev[1]);  // x_div0_divu__beq_big
  assign h[205] = rv && (ev[0] && pev[2]);  // x_div0_rem__div0_div
  assign h[206] = rv && (ev[1] && pev[2]);  // x_div0_rem__div0_divu
  assign h[207] = rv && (ev[2] && pev[2]);  // x_div0_rem__div0_rem
  assign h[208] = rv && (ev[3] && pev[2]);  // x_div0_rem__div0_remu
  assign h[209] = rv && (ev[4] && pev[2]);  // x_div0_rem__divovf_div
  assign h[210] = rv && (ev[5] && pev[2]);  // x_div0_rem__divovf_rem
  assign h[211] = rv && (ev[6] && pev[2]);  // x_div0_rem__mulh_min_min
  assign h[212] = rv && (ev[7] && pev[2]);  // x_div0_rem__mulhsu_min_max
  assign h[213] = rv && (ev[8] && pev[2]);  // x_div0_rem__mulhu_max_max
  assign h[214] = rv && (ev[9] && pev[2]);  // x_div0_rem__add_ovf
  assign h[215] = rv && (ev[10] && pev[2]);  // x_div0_rem__sub_ovf
  assign h[216] = rv && (ev[11] && pev[2]);  // x_div0_rem__add_zero
  assign h[217] = rv && (ev[12] && pev[2]);  // x_div0_rem__slt_min_max
  assign h[218] = rv && (ev[13] && pev[2]);  // x_div0_rem__sltu_0_max
  assign h[219] = rv && (ev[14] && pev[2]);  // x_div0_rem__blt_min_max
  assign h[220] = rv && (ev[15] && pev[2]);  // x_div0_rem__beq_big
  assign h[221] = rv && (ev[0] && pev[3]);  // x_div0_remu__div0_div
  assign h[222] = rv && (ev[1] && pev[3]);  // x_div0_remu__div0_divu
  assign h[223] = rv && (ev[2] && pev[3]);  // x_div0_remu__div0_rem
  assign h[224] = rv && (ev[3] && pev[3]);  // x_div0_remu__div0_remu
  assign h[225] = rv && (ev[4] && pev[3]);  // x_div0_remu__divovf_div
  assign h[226] = rv && (ev[5] && pev[3]);  // x_div0_remu__divovf_rem
  assign h[227] = rv && (ev[6] && pev[3]);  // x_div0_remu__mulh_min_min
  assign h[228] = rv && (ev[7] && pev[3]);  // x_div0_remu__mulhsu_min_max
  assign h[229] = rv && (ev[8] && pev[3]);  // x_div0_remu__mulhu_max_max
  assign h[230] = rv && (ev[9] && pev[3]);  // x_div0_remu__add_ovf
  assign h[231] = rv && (ev[10] && pev[3]);  // x_div0_remu__sub_ovf
  assign h[232] = rv && (ev[11] && pev[3]);  // x_div0_remu__add_zero
  assign h[233] = rv && (ev[12] && pev[3]);  // x_div0_remu__slt_min_max
  assign h[234] = rv && (ev[13] && pev[3]);  // x_div0_remu__sltu_0_max
  assign h[235] = rv && (ev[14] && pev[3]);  // x_div0_remu__blt_min_max
  assign h[236] = rv && (ev[15] && pev[3]);  // x_div0_remu__beq_big
  assign h[237] = rv && (ev[0] && pev[4]);  // x_divovf_div__div0_div
  assign h[238] = rv && (ev[1] && pev[4]);  // x_divovf_div__div0_divu
  assign h[239] = rv && (ev[2] && pev[4]);  // x_divovf_div__div0_rem
  assign h[240] = rv && (ev[3] && pev[4]);  // x_divovf_div__div0_remu
  assign h[241] = rv && (ev[4] && pev[4]);  // x_divovf_div__divovf_div
  assign h[242] = rv && (ev[5] && pev[4]);  // x_divovf_div__divovf_rem
  assign h[243] = rv && (ev[6] && pev[4]);  // x_divovf_div__mulh_min_min
  assign h[244] = rv && (ev[7] && pev[4]);  // x_divovf_div__mulhsu_min_max
  assign h[245] = rv && (ev[8] && pev[4]);  // x_divovf_div__mulhu_max_max
  assign h[246] = rv && (ev[9] && pev[4]);  // x_divovf_div__add_ovf
  assign h[247] = rv && (ev[10] && pev[4]);  // x_divovf_div__sub_ovf
  assign h[248] = rv && (ev[11] && pev[4]);  // x_divovf_div__add_zero
  assign h[249] = rv && (ev[12] && pev[4]);  // x_divovf_div__slt_min_max
  assign h[250] = rv && (ev[13] && pev[4]);  // x_divovf_div__sltu_0_max
  assign h[251] = rv && (ev[14] && pev[4]);  // x_divovf_div__blt_min_max
  assign h[252] = rv && (ev[15] && pev[4]);  // x_divovf_div__beq_big
  assign h[253] = rv && (ev[0] && pev[5]);  // x_divovf_rem__div0_div
  assign h[254] = rv && (ev[1] && pev[5]);  // x_divovf_rem__div0_divu
  assign h[255] = rv && (ev[2] && pev[5]);  // x_divovf_rem__div0_rem
  assign h[256] = rv && (ev[3] && pev[5]);  // x_divovf_rem__div0_remu
  assign h[257] = rv && (ev[4] && pev[5]);  // x_divovf_rem__divovf_div
  assign h[258] = rv && (ev[5] && pev[5]);  // x_divovf_rem__divovf_rem
  assign h[259] = rv && (ev[6] && pev[5]);  // x_divovf_rem__mulh_min_min
  assign h[260] = rv && (ev[7] && pev[5]);  // x_divovf_rem__mulhsu_min_max
  assign h[261] = rv && (ev[8] && pev[5]);  // x_divovf_rem__mulhu_max_max
  assign h[262] = rv && (ev[9] && pev[5]);  // x_divovf_rem__add_ovf
  assign h[263] = rv && (ev[10] && pev[5]);  // x_divovf_rem__sub_ovf
  assign h[264] = rv && (ev[11] && pev[5]);  // x_divovf_rem__add_zero
  assign h[265] = rv && (ev[12] && pev[5]);  // x_divovf_rem__slt_min_max
  assign h[266] = rv && (ev[13] && pev[5]);  // x_divovf_rem__sltu_0_max
  assign h[267] = rv && (ev[14] && pev[5]);  // x_divovf_rem__blt_min_max
  assign h[268] = rv && (ev[15] && pev[5]);  // x_divovf_rem__beq_big
  assign h[269] = rv && (ev[0] && pev[6]);  // x_mulh_min_min__div0_div
  assign h[270] = rv && (ev[1] && pev[6]);  // x_mulh_min_min__div0_divu
  assign h[271] = rv && (ev[2] && pev[6]);  // x_mulh_min_min__div0_rem
  assign h[272] = rv && (ev[3] && pev[6]);  // x_mulh_min_min__div0_remu
  assign h[273] = rv && (ev[4] && pev[6]);  // x_mulh_min_min__divovf_div
  assign h[274] = rv && (ev[5] && pev[6]);  // x_mulh_min_min__divovf_rem
  assign h[275] = rv && (ev[6] && pev[6]);  // x_mulh_min_min__mulh_min_min
  assign h[276] = rv && (ev[7] && pev[6]);  // x_mulh_min_min__mulhsu_min_max
  assign h[277] = rv && (ev[8] && pev[6]);  // x_mulh_min_min__mulhu_max_max
  assign h[278] = rv && (ev[9] && pev[6]);  // x_mulh_min_min__add_ovf
  assign h[279] = rv && (ev[10] && pev[6]);  // x_mulh_min_min__sub_ovf
  assign h[280] = rv && (ev[11] && pev[6]);  // x_mulh_min_min__add_zero
  assign h[281] = rv && (ev[12] && pev[6]);  // x_mulh_min_min__slt_min_max
  assign h[282] = rv && (ev[13] && pev[6]);  // x_mulh_min_min__sltu_0_max
  assign h[283] = rv && (ev[14] && pev[6]);  // x_mulh_min_min__blt_min_max
  assign h[284] = rv && (ev[15] && pev[6]);  // x_mulh_min_min__beq_big
  assign h[285] = rv && (ev[0] && pev[7]);  // x_mulhsu_min_max__div0_div
  assign h[286] = rv && (ev[1] && pev[7]);  // x_mulhsu_min_max__div0_divu
  assign h[287] = rv && (ev[2] && pev[7]);  // x_mulhsu_min_max__div0_rem
  assign h[288] = rv && (ev[3] && pev[7]);  // x_mulhsu_min_max__div0_remu
  assign h[289] = rv && (ev[4] && pev[7]);  // x_mulhsu_min_max__divovf_div
  assign h[290] = rv && (ev[5] && pev[7]);  // x_mulhsu_min_max__divovf_rem
  assign h[291] = rv && (ev[6] && pev[7]);  // x_mulhsu_min_max__mulh_min_min
  assign h[292] = rv && (ev[7] && pev[7]);  // x_mulhsu_min_max__mulhsu_min_max
  assign h[293] = rv && (ev[8] && pev[7]);  // x_mulhsu_min_max__mulhu_max_max
  assign h[294] = rv && (ev[9] && pev[7]);  // x_mulhsu_min_max__add_ovf
  assign h[295] = rv && (ev[10] && pev[7]);  // x_mulhsu_min_max__sub_ovf
  assign h[296] = rv && (ev[11] && pev[7]);  // x_mulhsu_min_max__add_zero
  assign h[297] = rv && (ev[12] && pev[7]);  // x_mulhsu_min_max__slt_min_max
  assign h[298] = rv && (ev[13] && pev[7]);  // x_mulhsu_min_max__sltu_0_max
  assign h[299] = rv && (ev[14] && pev[7]);  // x_mulhsu_min_max__blt_min_max
  assign h[300] = rv && (ev[15] && pev[7]);  // x_mulhsu_min_max__beq_big
  assign h[301] = rv && (ev[0] && pev[8]);  // x_mulhu_max_max__div0_div
  assign h[302] = rv && (ev[1] && pev[8]);  // x_mulhu_max_max__div0_divu
  assign h[303] = rv && (ev[2] && pev[8]);  // x_mulhu_max_max__div0_rem
  assign h[304] = rv && (ev[3] && pev[8]);  // x_mulhu_max_max__div0_remu
  assign h[305] = rv && (ev[4] && pev[8]);  // x_mulhu_max_max__divovf_div
  assign h[306] = rv && (ev[5] && pev[8]);  // x_mulhu_max_max__divovf_rem
  assign h[307] = rv && (ev[6] && pev[8]);  // x_mulhu_max_max__mulh_min_min
  assign h[308] = rv && (ev[7] && pev[8]);  // x_mulhu_max_max__mulhsu_min_max
  assign h[309] = rv && (ev[8] && pev[8]);  // x_mulhu_max_max__mulhu_max_max
  assign h[310] = rv && (ev[9] && pev[8]);  // x_mulhu_max_max__add_ovf
  assign h[311] = rv && (ev[10] && pev[8]);  // x_mulhu_max_max__sub_ovf
  assign h[312] = rv && (ev[11] && pev[8]);  // x_mulhu_max_max__add_zero
  assign h[313] = rv && (ev[12] && pev[8]);  // x_mulhu_max_max__slt_min_max
  assign h[314] = rv && (ev[13] && pev[8]);  // x_mulhu_max_max__sltu_0_max
  assign h[315] = rv && (ev[14] && pev[8]);  // x_mulhu_max_max__blt_min_max
  assign h[316] = rv && (ev[15] && pev[8]);  // x_mulhu_max_max__beq_big
  assign h[317] = rv && (ev[0] && pev[9]);  // x_add_ovf__div0_div
  assign h[318] = rv && (ev[1] && pev[9]);  // x_add_ovf__div0_divu
  assign h[319] = rv && (ev[2] && pev[9]);  // x_add_ovf__div0_rem
  assign h[320] = rv && (ev[3] && pev[9]);  // x_add_ovf__div0_remu
  assign h[321] = rv && (ev[4] && pev[9]);  // x_add_ovf__divovf_div
  assign h[322] = rv && (ev[5] && pev[9]);  // x_add_ovf__divovf_rem
  assign h[323] = rv && (ev[6] && pev[9]);  // x_add_ovf__mulh_min_min
  assign h[324] = rv && (ev[7] && pev[9]);  // x_add_ovf__mulhsu_min_max
  assign h[325] = rv && (ev[8] && pev[9]);  // x_add_ovf__mulhu_max_max
  assign h[326] = rv && (ev[9] && pev[9]);  // x_add_ovf__add_ovf
  assign h[327] = rv && (ev[10] && pev[9]);  // x_add_ovf__sub_ovf
  assign h[328] = rv && (ev[11] && pev[9]);  // x_add_ovf__add_zero
  assign h[329] = rv && (ev[12] && pev[9]);  // x_add_ovf__slt_min_max
  assign h[330] = rv && (ev[13] && pev[9]);  // x_add_ovf__sltu_0_max
  assign h[331] = rv && (ev[14] && pev[9]);  // x_add_ovf__blt_min_max
  assign h[332] = rv && (ev[15] && pev[9]);  // x_add_ovf__beq_big
  assign h[333] = rv && (ev[0] && pev[10]);  // x_sub_ovf__div0_div
  assign h[334] = rv && (ev[1] && pev[10]);  // x_sub_ovf__div0_divu
  assign h[335] = rv && (ev[2] && pev[10]);  // x_sub_ovf__div0_rem
  assign h[336] = rv && (ev[3] && pev[10]);  // x_sub_ovf__div0_remu
  assign h[337] = rv && (ev[4] && pev[10]);  // x_sub_ovf__divovf_div
  assign h[338] = rv && (ev[5] && pev[10]);  // x_sub_ovf__divovf_rem
  assign h[339] = rv && (ev[6] && pev[10]);  // x_sub_ovf__mulh_min_min
  assign h[340] = rv && (ev[7] && pev[10]);  // x_sub_ovf__mulhsu_min_max
  assign h[341] = rv && (ev[8] && pev[10]);  // x_sub_ovf__mulhu_max_max
  assign h[342] = rv && (ev[9] && pev[10]);  // x_sub_ovf__add_ovf
  assign h[343] = rv && (ev[10] && pev[10]);  // x_sub_ovf__sub_ovf
  assign h[344] = rv && (ev[11] && pev[10]);  // x_sub_ovf__add_zero
  assign h[345] = rv && (ev[12] && pev[10]);  // x_sub_ovf__slt_min_max
  assign h[346] = rv && (ev[13] && pev[10]);  // x_sub_ovf__sltu_0_max
  assign h[347] = rv && (ev[14] && pev[10]);  // x_sub_ovf__blt_min_max
  assign h[348] = rv && (ev[15] && pev[10]);  // x_sub_ovf__beq_big
  assign h[349] = rv && (ev[0] && pev[11]);  // x_add_zero__div0_div
  assign h[350] = rv && (ev[1] && pev[11]);  // x_add_zero__div0_divu
  assign h[351] = rv && (ev[2] && pev[11]);  // x_add_zero__div0_rem
  assign h[352] = rv && (ev[3] && pev[11]);  // x_add_zero__div0_remu
  assign h[353] = rv && (ev[4] && pev[11]);  // x_add_zero__divovf_div
  assign h[354] = rv && (ev[5] && pev[11]);  // x_add_zero__divovf_rem
  assign h[355] = rv && (ev[6] && pev[11]);  // x_add_zero__mulh_min_min
  assign h[356] = rv && (ev[7] && pev[11]);  // x_add_zero__mulhsu_min_max
  assign h[357] = rv && (ev[8] && pev[11]);  // x_add_zero__mulhu_max_max
  assign h[358] = rv && (ev[9] && pev[11]);  // x_add_zero__add_ovf
  assign h[359] = rv && (ev[10] && pev[11]);  // x_add_zero__sub_ovf
  assign h[360] = rv && (ev[11] && pev[11]);  // x_add_zero__add_zero
  assign h[361] = rv && (ev[12] && pev[11]);  // x_add_zero__slt_min_max
  assign h[362] = rv && (ev[13] && pev[11]);  // x_add_zero__sltu_0_max
  assign h[363] = rv && (ev[14] && pev[11]);  // x_add_zero__blt_min_max
  assign h[364] = rv && (ev[15] && pev[11]);  // x_add_zero__beq_big
  assign h[365] = rv && (ev[0] && pev[12]);  // x_slt_min_max__div0_div
  assign h[366] = rv && (ev[1] && pev[12]);  // x_slt_min_max__div0_divu
  assign h[367] = rv && (ev[2] && pev[12]);  // x_slt_min_max__div0_rem
  assign h[368] = rv && (ev[3] && pev[12]);  // x_slt_min_max__div0_remu
  assign h[369] = rv && (ev[4] && pev[12]);  // x_slt_min_max__divovf_div
  assign h[370] = rv && (ev[5] && pev[12]);  // x_slt_min_max__divovf_rem
  assign h[371] = rv && (ev[6] && pev[12]);  // x_slt_min_max__mulh_min_min
  assign h[372] = rv && (ev[7] && pev[12]);  // x_slt_min_max__mulhsu_min_max
  assign h[373] = rv && (ev[8] && pev[12]);  // x_slt_min_max__mulhu_max_max
  assign h[374] = rv && (ev[9] && pev[12]);  // x_slt_min_max__add_ovf
  assign h[375] = rv && (ev[10] && pev[12]);  // x_slt_min_max__sub_ovf
  assign h[376] = rv && (ev[11] && pev[12]);  // x_slt_min_max__add_zero
  assign h[377] = rv && (ev[12] && pev[12]);  // x_slt_min_max__slt_min_max
  assign h[378] = rv && (ev[13] && pev[12]);  // x_slt_min_max__sltu_0_max
  assign h[379] = rv && (ev[14] && pev[12]);  // x_slt_min_max__blt_min_max
  assign h[380] = rv && (ev[15] && pev[12]);  // x_slt_min_max__beq_big
  assign h[381] = rv && (ev[0] && pev[13]);  // x_sltu_0_max__div0_div
  assign h[382] = rv && (ev[1] && pev[13]);  // x_sltu_0_max__div0_divu
  assign h[383] = rv && (ev[2] && pev[13]);  // x_sltu_0_max__div0_rem
  assign h[384] = rv && (ev[3] && pev[13]);  // x_sltu_0_max__div0_remu
  assign h[385] = rv && (ev[4] && pev[13]);  // x_sltu_0_max__divovf_div
  assign h[386] = rv && (ev[5] && pev[13]);  // x_sltu_0_max__divovf_rem
  assign h[387] = rv && (ev[6] && pev[13]);  // x_sltu_0_max__mulh_min_min
  assign h[388] = rv && (ev[7] && pev[13]);  // x_sltu_0_max__mulhsu_min_max
  assign h[389] = rv && (ev[8] && pev[13]);  // x_sltu_0_max__mulhu_max_max
  assign h[390] = rv && (ev[9] && pev[13]);  // x_sltu_0_max__add_ovf
  assign h[391] = rv && (ev[10] && pev[13]);  // x_sltu_0_max__sub_ovf
  assign h[392] = rv && (ev[11] && pev[13]);  // x_sltu_0_max__add_zero
  assign h[393] = rv && (ev[12] && pev[13]);  // x_sltu_0_max__slt_min_max
  assign h[394] = rv && (ev[13] && pev[13]);  // x_sltu_0_max__sltu_0_max
  assign h[395] = rv && (ev[14] && pev[13]);  // x_sltu_0_max__blt_min_max
  assign h[396] = rv && (ev[15] && pev[13]);  // x_sltu_0_max__beq_big
  assign h[397] = rv && (ev[0] && pev[14]);  // x_blt_min_max__div0_div
  assign h[398] = rv && (ev[1] && pev[14]);  // x_blt_min_max__div0_divu
  assign h[399] = rv && (ev[2] && pev[14]);  // x_blt_min_max__div0_rem
  assign h[400] = rv && (ev[3] && pev[14]);  // x_blt_min_max__div0_remu
  assign h[401] = rv && (ev[4] && pev[14]);  // x_blt_min_max__divovf_div
  assign h[402] = rv && (ev[5] && pev[14]);  // x_blt_min_max__divovf_rem
  assign h[403] = rv && (ev[6] && pev[14]);  // x_blt_min_max__mulh_min_min
  assign h[404] = rv && (ev[7] && pev[14]);  // x_blt_min_max__mulhsu_min_max
  assign h[405] = rv && (ev[8] && pev[14]);  // x_blt_min_max__mulhu_max_max
  assign h[406] = rv && (ev[9] && pev[14]);  // x_blt_min_max__add_ovf
  assign h[407] = rv && (ev[10] && pev[14]);  // x_blt_min_max__sub_ovf
  assign h[408] = rv && (ev[11] && pev[14]);  // x_blt_min_max__add_zero
  assign h[409] = rv && (ev[12] && pev[14]);  // x_blt_min_max__slt_min_max
  assign h[410] = rv && (ev[13] && pev[14]);  // x_blt_min_max__sltu_0_max
  assign h[411] = rv && (ev[14] && pev[14]);  // x_blt_min_max__blt_min_max
  assign h[412] = rv && (ev[15] && pev[14]);  // x_blt_min_max__beq_big
  assign h[413] = rv && (ev[0] && pev[15]);  // x_beq_big__div0_div
  assign h[414] = rv && (ev[1] && pev[15]);  // x_beq_big__div0_divu
  assign h[415] = rv && (ev[2] && pev[15]);  // x_beq_big__div0_rem
  assign h[416] = rv && (ev[3] && pev[15]);  // x_beq_big__div0_remu
  assign h[417] = rv && (ev[4] && pev[15]);  // x_beq_big__divovf_div
  assign h[418] = rv && (ev[5] && pev[15]);  // x_beq_big__divovf_rem
  assign h[419] = rv && (ev[6] && pev[15]);  // x_beq_big__mulh_min_min
  assign h[420] = rv && (ev[7] && pev[15]);  // x_beq_big__mulhsu_min_max
  assign h[421] = rv && (ev[8] && pev[15]);  // x_beq_big__mulhu_max_max
  assign h[422] = rv && (ev[9] && pev[15]);  // x_beq_big__add_ovf
  assign h[423] = rv && (ev[10] && pev[15]);  // x_beq_big__sub_ovf
  assign h[424] = rv && (ev[11] && pev[15]);  // x_beq_big__add_zero
  assign h[425] = rv && (ev[12] && pev[15]);  // x_beq_big__slt_min_max
  assign h[426] = rv && (ev[13] && pev[15]);  // x_beq_big__sltu_0_max
  assign h[427] = rv && (ev[14] && pev[15]);  // x_beq_big__blt_min_max
  assign h[428] = rv && (ev[15] && pev[15]);  // x_beq_big__beq_big
  assign h[429] = rv && (o_add && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__add
  assign h[430] = rv && (o_beq && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_add__beq
  assign h[431] = rv && (o_blt && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_add__blt
  assign h[432] = rv && (o_div && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__div
  assign h[433] = rv && (o_divu && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__divu
  assign h[434] = rv && (o_mulh && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__mulh
  assign h[435] = rv && (o_mulhsu && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__mulhsu
  assign h[436] = rv && (o_mulhu && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__mulhu
  assign h[437] = rv && (o_rem && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__rem
  assign h[438] = rv && (o_remu && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__remu
  assign h[439] = rv && (o_slt && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__slt
  assign h[440] = rv && (o_sltu && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__sltu
  assign h[441] = rv && (o_sub && p1v && pop[0] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_add__sub
  assign h[442] = rv && (o_add && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__add
  assign h[443] = rv && (o_beq && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk && p1jmp);  // n_beq__beq
  assign h[444] = rv && (o_blt && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk && p1jmp);  // n_beq__blt
  assign h[445] = rv && (o_div && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__div
  assign h[446] = rv && (o_divu && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__divu
  assign h[447] = rv && (o_mulh && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__mulh
  assign h[448] = rv && (o_mulhsu && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__mulhsu
  assign h[449] = rv && (o_mulhu && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__mulhu
  assign h[450] = rv && (o_rem && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__rem
  assign h[451] = rv && (o_remu && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__remu
  assign h[452] = rv && (o_slt && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__slt
  assign h[453] = rv && (o_sltu && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__sltu
  assign h[454] = rv && (o_sub && p1v && pop[1] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_beq__sub
  assign h[455] = rv && (o_add && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__add
  assign h[456] = rv && (o_beq && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk && p1jmp);  // n_blt__beq
  assign h[457] = rv && (o_blt && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk && p1jmp);  // n_blt__blt
  assign h[458] = rv && (o_div && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__div
  assign h[459] = rv && (o_divu && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__divu
  assign h[460] = rv && (o_mulh && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__mulh
  assign h[461] = rv && (o_mulhsu && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__mulhsu
  assign h[462] = rv && (o_mulhu && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__mulhu
  assign h[463] = rv && (o_rem && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__rem
  assign h[464] = rv && (o_remu && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__remu
  assign h[465] = rv && (o_slt && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__slt
  assign h[466] = rv && (o_sltu && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__sltu
  assign h[467] = rv && (o_sub && p1v && pop[2] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && p1jmp);  // n_blt__sub
  assign h[468] = rv && (o_add && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__add
  assign h[469] = rv && (o_beq && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_div__beq
  assign h[470] = rv && (o_blt && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_div__blt
  assign h[471] = rv && (o_div && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__div
  assign h[472] = rv && (o_divu && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__divu
  assign h[473] = rv && (o_mulh && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__mulh
  assign h[474] = rv && (o_mulhsu && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__mulhsu
  assign h[475] = rv && (o_mulhu && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__mulhu
  assign h[476] = rv && (o_rem && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__rem
  assign h[477] = rv && (o_remu && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__remu
  assign h[478] = rv && (o_slt && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__slt
  assign h[479] = rv && (o_sltu && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__sltu
  assign h[480] = rv && (o_sub && p1v && pop[3] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_div__sub
  assign h[481] = rv && (o_add && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__add
  assign h[482] = rv && (o_beq && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_divu__beq
  assign h[483] = rv && (o_blt && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_divu__blt
  assign h[484] = rv && (o_div && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__div
  assign h[485] = rv && (o_divu && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__divu
  assign h[486] = rv && (o_mulh && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__mulh
  assign h[487] = rv && (o_mulhsu && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__mulhsu
  assign h[488] = rv && (o_mulhu && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__mulhu
  assign h[489] = rv && (o_rem && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__rem
  assign h[490] = rv && (o_remu && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__remu
  assign h[491] = rv && (o_slt && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__slt
  assign h[492] = rv && (o_sltu && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__sltu
  assign h[493] = rv && (o_sub && p1v && pop[4] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_divu__sub
  assign h[494] = rv && (o_add && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__add
  assign h[495] = rv && (o_beq && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulh__beq
  assign h[496] = rv && (o_blt && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulh__blt
  assign h[497] = rv && (o_div && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__div
  assign h[498] = rv && (o_divu && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__divu
  assign h[499] = rv && (o_mulh && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__mulh
  assign h[500] = rv && (o_mulhsu && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__mulhsu
  assign h[501] = rv && (o_mulhu && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__mulhu
  assign h[502] = rv && (o_rem && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__rem
  assign h[503] = rv && (o_remu && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__remu
  assign h[504] = rv && (o_slt && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__slt
  assign h[505] = rv && (o_sltu && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__sltu
  assign h[506] = rv && (o_sub && p1v && pop[5] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulh__sub
  assign h[507] = rv && (o_add && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__add
  assign h[508] = rv && (o_beq && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulhsu__beq
  assign h[509] = rv && (o_blt && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulhsu__blt
  assign h[510] = rv && (o_div && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__div
  assign h[511] = rv && (o_divu && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__divu
  assign h[512] = rv && (o_mulh && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__mulh
  assign h[513] = rv && (o_mulhsu && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__mulhsu
  assign h[514] = rv && (o_mulhu && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__mulhu
  assign h[515] = rv && (o_rem && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__rem
  assign h[516] = rv && (o_remu && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__remu
  assign h[517] = rv && (o_slt && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__slt
  assign h[518] = rv && (o_sltu && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__sltu
  assign h[519] = rv && (o_sub && p1v && pop[6] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhsu__sub
  assign h[520] = rv && (o_add && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__add
  assign h[521] = rv && (o_beq && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulhu__beq
  assign h[522] = rv && (o_blt && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_mulhu__blt
  assign h[523] = rv && (o_div && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__div
  assign h[524] = rv && (o_divu && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__divu
  assign h[525] = rv && (o_mulh && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__mulh
  assign h[526] = rv && (o_mulhsu && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__mulhsu
  assign h[527] = rv && (o_mulhu && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__mulhu
  assign h[528] = rv && (o_rem && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__rem
  assign h[529] = rv && (o_remu && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__remu
  assign h[530] = rv && (o_slt && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__slt
  assign h[531] = rv && (o_sltu && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__sltu
  assign h[532] = rv && (o_sub && p1v && pop[7] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_mulhu__sub
  assign h[533] = rv && (o_add && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__add
  assign h[534] = rv && (o_beq && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_rem__beq
  assign h[535] = rv && (o_blt && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_rem__blt
  assign h[536] = rv && (o_div && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__div
  assign h[537] = rv && (o_divu && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__divu
  assign h[538] = rv && (o_mulh && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__mulh
  assign h[539] = rv && (o_mulhsu && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__mulhsu
  assign h[540] = rv && (o_mulhu && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__mulhu
  assign h[541] = rv && (o_rem && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__rem
  assign h[542] = rv && (o_remu && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__remu
  assign h[543] = rv && (o_slt && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__slt
  assign h[544] = rv && (o_sltu && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__sltu
  assign h[545] = rv && (o_sub && p1v && pop[8] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_rem__sub
  assign h[546] = rv && (o_add && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__add
  assign h[547] = rv && (o_beq && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_remu__beq
  assign h[548] = rv && (o_blt && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_remu__blt
  assign h[549] = rv && (o_div && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__div
  assign h[550] = rv && (o_divu && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__divu
  assign h[551] = rv && (o_mulh && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__mulh
  assign h[552] = rv && (o_mulhsu && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__mulhsu
  assign h[553] = rv && (o_mulhu && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__mulhu
  assign h[554] = rv && (o_rem && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__rem
  assign h[555] = rv && (o_remu && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__remu
  assign h[556] = rv && (o_slt && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__slt
  assign h[557] = rv && (o_sltu && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__sltu
  assign h[558] = rv && (o_sub && p1v && pop[9] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_remu__sub
  assign h[559] = rv && (o_add && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__add
  assign h[560] = rv && (o_beq && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_slt__beq
  assign h[561] = rv && (o_blt && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_slt__blt
  assign h[562] = rv && (o_div && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__div
  assign h[563] = rv && (o_divu && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__divu
  assign h[564] = rv && (o_mulh && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__mulh
  assign h[565] = rv && (o_mulhsu && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__mulhsu
  assign h[566] = rv && (o_mulhu && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__mulhu
  assign h[567] = rv && (o_rem && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__rem
  assign h[568] = rv && (o_remu && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__remu
  assign h[569] = rv && (o_slt && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__slt
  assign h[570] = rv && (o_sltu && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__sltu
  assign h[571] = rv && (o_sub && p1v && pop[10] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_slt__sub
  assign h[572] = rv && (o_add && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__add
  assign h[573] = rv && (o_beq && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_sltu__beq
  assign h[574] = rv && (o_blt && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_sltu__blt
  assign h[575] = rv && (o_div && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__div
  assign h[576] = rv && (o_divu && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__divu
  assign h[577] = rv && (o_mulh && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__mulh
  assign h[578] = rv && (o_mulhsu && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__mulhsu
  assign h[579] = rv && (o_mulhu && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__mulhu
  assign h[580] = rv && (o_rem && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__rem
  assign h[581] = rv && (o_remu && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__remu
  assign h[582] = rv && (o_slt && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__slt
  assign h[583] = rv && (o_sltu && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__sltu
  assign h[584] = rv && (o_sub && p1v && pop[11] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sltu__sub
  assign h[585] = rv && (o_add && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__add
  assign h[586] = rv && (o_beq && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_sub__beq
  assign h[587] = rv && (o_blt && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj && btk);  // n_sub__blt
  assign h[588] = rv && (o_div && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__div
  assign h[589] = rv && (o_divu && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__divu
  assign h[590] = rv && (o_mulh && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__mulh
  assign h[591] = rv && (o_mulhsu && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__mulhsu
  assign h[592] = rv && (o_mulhu && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__mulhu
  assign h[593] = rv && (o_rem && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__rem
  assign h[594] = rv && (o_remu && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__remu
  assign h[595] = rv && (o_slt && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__slt
  assign h[596] = rv && (o_sltu && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__sltu
  assign h[597] = rv && (o_sub && p1v && pop[12] && fcur && pfree && p1rd != insn[19:15] && p1rd != insn[24:20] && disj);  // n_sub__sub
  assign h[598] = rv && (o_sw && p1v && p1div && pfree && p1rd == insn[24:20] && p1rd != 0);  // n_div_store
  assign h[599] = ent && p1v && p1new && p1div && pfree;  // n_div_irq
  assign h[600] = rv && (o_div && irq_act);  // n_div_act
  assign h[601] = rv && (o_mulh && irq_act && fcur);  // n_mulh_act
  assign h[602] = rv && (o_jalr && lkv && fr[insn[19:15]]);  // n_ret
  assign h[603] = rv && (isld && lsv && fr[insn[19:15]]);  // n_ldst
  assign h[604] = rv && (o_add && fcur);  // f_add
  assign h[605] = rv && (o_sll && fcur);  // f_sll
  assign h[606] = rv && (o_slt && fcur);  // f_slt
  assign h[607] = rv && (o_sltu && fcur);  // f_sltu
  assign h[608] = rv && (o_xor && fcur);  // f_xor
  assign h[609] = rv && (o_srl && fcur);  // f_srl
  assign h[610] = rv && (o_or && fcur);  // f_or
  assign h[611] = rv && (o_and && fcur);  // f_and
  assign h[612] = rv && (o_sub && fcur);  // f_sub
  assign h[613] = rv && (o_sra && fcur);  // f_sra
  assign h[614] = rv && (o_mul && fcur);  // f_mul
  assign h[615] = rv && (o_mulh && fcur);  // f_mulh
  assign h[616] = rv && (o_mulhsu && fcur);  // f_mulhsu
  assign h[617] = rv && (o_mulhu && fcur);  // f_mulhu
  assign h[618] = rv && (o_div && fcur);  // f_div
  assign h[619] = rv && (o_divu && fcur);  // f_divu
  assign h[620] = rv && (o_rem && fcur);  // f_rem
  assign h[621] = rv && (o_remu && fcur);  // f_remu
  assign h[622] = rv && (o_beq && fcur);  // f_beq
  assign h[623] = rv && (o_bne && fcur);  // f_bne
  assign h[624] = rv && (o_blt && fcur);  // f_blt
  assign h[625] = rv && (o_bge && fcur);  // f_bge
  assign h[626] = rv && (o_bltu && fcur);  // f_bltu
  assign h[627] = rv && (o_bgeu && fcur);  // f_bgeu
  assign hit = rst_n ? h : 0;
endmodule
