"""Monitor coverage dạng mạch (Verilog) cho từng IP: mỗi bin trong dut.BINS là một dây hit[i] bằng 1 ở chu kỳ chạm bin.
Dùng để đưa bin vào bộ giải SAT (BMC). Monitor KHÔNG dùng để tính coverage: mọi test do bộ giải sinh ra đều được mô phỏng
lại và coverage vẫn tính bằng dut.coverage() của Đồ án 2. hybrid/check_monitors.py kiểm monitor khớp dut.coverage()."""


def _fifo():
    b = {}
    for k in range(33): b[f"cnt_{k}"] = f"count == {k}"
    opx = {"flush": "flush", "pushpop": "!flush && push && pop", "pop": "!flush && pop && !push",
           "push": "!flush && push && !pop", "idle": "!flush && !push && !pop"}
    rgx = {"empty": "count == 0", "full": "count == 32", "high": "count >= 16 && count < 32", "low": "count > 0 && count < 16"}
    for o, e in opx.items():
        for r, f in rgx.items(): b[f"op_{o}@{r}"] = f"({e}) && ({f})"
    b.update({"af_rise": "pv && af && !p_af", "af_fall": "pv && !af && p_af", "ae_rise": "pv && ae && !p_ae",
              "ae_fall": "pv && !ae && p_ae", "ovf_set": "pv && ovf && !p_ovf", "udf_set": "pv && udf && !p_udf",
              "clr_while_err": "(ovf || udf) && clr && !flush", "flush_while_err": "(ovf || udf) && flush",
              "af_and_ae": "af && ae", "drain_full_to_empty": "!flush && !full && empty && seen",
              "pushpop_full_x8": "!flush && full && push && pop && pp >= 3",
              "wrap_3x": "!flush && push && (!full || pop) && pushes >= 96", "ovf_and_udf": "ovf && udf",
              "full_and_empty": "full && empty", "ovf_not_full": "pv && ovf && !p_ovf && !p_full"})
    for k in range(32):
        b[f"af_cfg_{k}"] = f"af && cfg_af == {k}"
        b[f"ae_cfg_{k}"] = f"ae && count != 0 && cfg_ae == {k}"
        b[f"af_rise_cfg_{k}"] = f"pv && af && !p_af && cfg_af == p_cfg && cfg_af == {k}"
    return """
  wire push = v[0], pop = v[1], flush = v[2], clr = v[3]; wire [4:0] cfg_af = v[16:12], cfg_ae = v[21:17];
  wire full, empty, af, ae, ovf, udf; wire [5:0] count; wire [7:0] dout;
  fifo u (.clk(clk), .rst_n(rst_n), .push(push), .pop(pop), .flush(flush), .clr_err(clr), .din(v[11:4]), .cfg_af(cfg_af),
    .cfg_ae(cfg_ae), .dout(dout), .full(full), .empty(empty), .almost_full(af), .almost_empty(ae), .overflow(ovf),
    .underflow(udf), .count(count));
  reg pv, p_af, p_ae, p_ovf, p_udf, p_full, seen; reg [4:0] p_cfg; reg [2:0] pp; reg [6:0] pushes;
  always @(posedge clk) if (!rst_n) begin pv <= 0; p_af <= 0; p_ae <= 0; p_ovf <= 0; p_udf <= 0; p_full <= 0; seen <= 0;
      p_cfg <= 0; pp <= 0; pushes <= 0; end
    else begin pv <= 1; p_af <= af; p_ae <= ae; p_ovf <= ovf; p_udf <= udf; p_full <= full; p_cfg <= cfg_af;
      if (flush) begin seen <= 0; pp <= 0; pushes <= 0; end
      else begin
        if (full) seen <= 1; else if (empty) seen <= 0;
        if (full && push && pop) pp <= (pp == 7) ? 7 : pp + 1; else pp <= 0;
        if (push && (!full || pop)) pushes <= (pushes == 127) ? 127 : pushes + 1;
      end end
""", b


def _cache():
    S = ["IDLE", "WB", "REFILL", "FLUSH", "FWB"]
    b = {f"st_{s}": f"st == {i}" for i, s in enumerate(S)}
    for x, y in [(0, 1), (0, 2), (1, 2), (2, 0), (0, 3), (3, 4), (4, 3), (3, 0), (4, 0)]:
        b[f"tr_{S[x]}_{S[y]}"] = f"pv && p_st == {x} && st == {y}"
    for o, w in (("rd", 0), ("wr", 1)):
        for k in (0, 1):
            b[f"{o}_hit_w{k}"] = f"acc && ready && we == {w} && hway == {k}"
            b[f"{o}_miss_w{k}"] = f"miss && we == {w} && vway == {k}"
        b[f"miss_{o}_inv"] = f"miss && we == {w} && !lv"
        b[f"miss_{o}_clean"] = f"miss && we == {w} && lv && !ld"
        b[f"miss_{o}_dirty"] = f"miss && we == {w} && lv && ld"
    for k in range(8): b[f"evict_dirty_set{k}"] = f"miss && lv && ld && idx == {k}"
    G = {"0": "== 0", "1": "== 1", "2-3": "inside23", "4-7": "inside47", "8+": ">= 8"}
    for p, s, r in (("wb", 1, "rw"), ("rf", 2, "rr")):
        for g, e in G.items():
            c = {"inside23": f"{r} >= 2 && {r} <= 3", "inside47": f"{r} >= 4 && {r} <= 7"}.get(e, f"{r} {e}")
            b[f"{p}_gap_{g}"] = f"st == {s} && ack && {c}"
    for d, e in {"0": "nd == 0", "1-3": "nd >= 1 && nd <= 3", "4-7": "nd >= 4 && nd <= 7", "8-15": "nd >= 8 && nd <= 15",
                 "16": "nd == 16"}.items(): b[f"flush_dirty_{d}"] = f"st == 0 && flush && {e}"
    for d, e in {"0": "nd == 0", "1-3": "nd >= 1 && nd <= 3", "4+": "nd >= 4"}.items():
        b[f"inv_dirty_{d}"] = f"st == 0 && !flush && inv && {e}"
    for i, s in enumerate(S[1:], 1): b[f"req_busy_{s}"] = f"req && st == {i}"
    b.update({"inv_while_req": "st == 0 && !flush && inv && req", "flush_and_inv": "st == 0 && flush && inv",
              "all_valid": "&valid", "all_dirty": "&(valid & dirty)",
              "thrash3": "miss && m1v && m2v && m1i == idx && m2i == idx && m1t != m2t && m1t != tg && m2t != tg",
              "hit_after_refill": "acc && ready && pv && p_st == 2 && p_ma == addr[7:2]",
              "ready_not_idle": "ready && st != 0", "memwrite_in_refill": "st == 2 && mwe"})
    add = " + ".join(f"vd[{i}]" for i in range(16))
    return f"""
  wire req = v[0], we = v[1], ack = v[18], flush = v[19], inv = v[20]; wire [7:0] addr = v[9:2];
  wire ready, mreq, mwe, hway, vway; wire [7:0] rdata, maddr, mwdata, lru; wire [2:0] st; wire [15:0] valid, dirty;
  cache_top u (.clk(clk), .rst_n(rst_n), .req(req), .we(we), .addr(addr), .wdata(v[17:10]), .flush(flush), .inv(inv),
    .mem_ack(ack), .ready(ready), .rdata(rdata), .mem_req(mreq), .mem_we(mwe), .mem_addr(maddr), .mem_wdata(mwdata),
    .st(st), .valid_v(valid), .dirty_v(dirty), .lru_v(lru), .dbg_hway(hway), .dbg_vway(vway));
  wire [2:0] idx = addr[4:2], tg = addr[7:5]; wire [3:0] ln = {{idx, vway}};
  wire lv = valid[ln], ld = dirty[ln]; wire acc = st == 0 && req && !flush && !inv; wire miss = acc && !ready;
  wire [15:0] vd = valid & dirty; wire [4:0] nd = {add};
  reg pv, m1v, m2v; reg [2:0] p_st, m1i, m2i, m1t, m2t; reg [5:0] p_ma; reg [3:0] rw, rr;
  always @(posedge clk) if (!rst_n) begin pv <= 0; m1v <= 0; m2v <= 0; p_st <= 0; m1i <= 0; m2i <= 0; m1t <= 0; m2t <= 0;
      p_ma <= 0; rw <= 0; rr <= 0; end
    else begin pv <= 1; p_st <= st; p_ma <= maddr[7:2];
      if (miss) begin m2v <= m1v; m2i <= m1i; m2t <= m1t; m1v <= 1; m1i <= idx; m1t <= tg; end
      rw <= (st == 1 && !ack) ? ((rw == 15) ? 15 : rw + 1) : 0; rr <= (st == 2 && !ack) ? ((rr == 15) ? 15 : rr + 1) : 0;
    end
""", b


def _uart():
    P = {"none": "(P[3:2] == 0 || P[3:2] == 3)", "even": "P[3:2] == 1", "odd": "P[3:2] == 2"}
    b = {}
    for pre, ev, c in (("tx", "pv && p_ts == 4 && ts == 0", "p_cfg"), ("rx", "done", "cfg")):
        for d in range(4):
            for p, e in P.items(): b[f"{pre}_div{d}_{p}"] = f"{ev} && {c}[1:0] == {d} && {e.replace('P[', c + '[')}"
        for s in range(2):
            for t in range(2): b[f"{pre}_stop{s+1}_bits{8-t}"] = f"{ev} && {c}[4] == {s} && {c}[5] == {t}"
    b.update({"perr_even": "r_perr && p_cfg[3:2] == 1", "perr_odd": "r_perr && p_cfg[3:2] == 2", "ferr": "r_ferr",
              "brk": "pv && brk && !p_brk", "brk_bits7": "pv && brk && !p_brk && p_cfg[5]", "ovr": "pv && ovr && !p_ovr",
              "false_start": "pv && p_rs == 1 && rs == 0", "perr_and_ferr": "r_perr && r_ferr",
              "ferr_stop2_second": "r_ferr && p_cfg[4] && p_rs == 4 && sprun > (6'd2 << p_cfg[1:0])"})
    for k in range(5): b[f"txcnt_{k}"] = f"tc == {k}"; b[f"rxcnt_{k}"] = f"rc == {k}"
    b.update({"tx_wr_full": "tw && txf", "rx_rd_empty": "rd && !rxv", "cfg_err": "pv && cerr && !p_cerr",
              "cfg_change": "pv && cfg != p_cfg", "txrx_both_busy": "ts != 0 && rs != 0",
              "rx_done_rd_full": "pv && done && p_rd && p_rxf && p_rs == 4", "clr_while_err": "(perr || ferr || brk || ovr) && clr",
              "cfg_err_rx_busy": "cw && rs != 0 && ts == 0 && txe", "tx_low_idle": "ts == 0 && !txl && p_ts == 0",
              "rx_push_full_no_ovr": "pv && done && p_rc == 4 && !p_rd && !p_clr && !ovr"})
    for d in range(4): b[f"tx_b2b_div{d}"] = f"pv && pp_ts == 4 && p_ts == 0 && ts == 1 && pp_cfg == {d}"
    return """
  wire cw = v[0], tw = v[7], rd = v[16], rl = v[17], clr = v[18];
  wire txl, txf, txe, rxv, rxf, perr, ferr, brk, ovr, cerr, done; wire [7:0] rxd, last; wire [2:0] ts, rs, tc, rc; wire [5:0] cfg;
  uart u (.clk(clk), .rst_n(rst_n), .cfg_wr(cw), .cfg_in(v[6:1]), .tx_wr(tw), .tx_data(v[15:8]), .rx_rd(rd), .rx_line(rl),
    .clr_err(clr), .tx_line(txl), .tx_full(txf), .tx_empty(txe), .rx_valid(rxv), .rx_data(rxd), .rx_full(rxf), .perr(perr),
    .ferr(ferr), .brk(brk), .ovr(ovr), .cfg_err(cerr), .txst(ts), .rxst(rs), .txcnt(tc), .rxcnt(rc), .cfg_o(cfg),
    .rx_done(done), .rx_last(last));
  reg pv, p_perr, p_ferr, p_brk, p_ovr, p_cerr, p_rd, p_clr, p_rxf; reg [2:0] p_ts, pp_ts, p_rs, p_rc; reg [5:0] p_cfg, sprun;
  reg [1:0] pp_cfg;
  wire r_perr = pv && perr && !p_perr, r_ferr = pv && ferr && !p_ferr;
  always @(posedge clk) if (!rst_n) begin pv <= 0; p_perr <= 0; p_ferr <= 0; p_brk <= 0; p_ovr <= 0; p_cerr <= 0; p_rd <= 0;
      p_clr <= 0; p_rxf <= 0; p_ts <= 0; pp_ts <= 0; p_rs <= 0; p_rc <= 0; p_cfg <= 0; sprun <= 0; pp_cfg <= 0; end
    else begin pv <= 1; p_perr <= perr; p_ferr <= ferr; p_brk <= brk; p_ovr <= ovr; p_cerr <= cerr; p_rd <= rd; p_clr <= clr;
      p_rxf <= rxf; p_ts <= ts; pp_ts <= p_ts; p_rs <= rs; p_rc <= rc; p_cfg <= cfg; pp_cfg <= p_cfg[1:0];
      sprun <= (rs == 4) ? ((sprun == 63) ? 63 : sprun + 1) : 0; end
""", b


def _uart_oss():
    b = {}
    D = {"00": 0, "ff": 255, "55": 85, "aa": 170}
    for p in range(8):
        b[f"tx_done_p{p+1}"] = f"tfall && p_pre == {p}"; b[f"rx_done_p{p+1}"] = f"mrise && p_pre == {p}"
        b[f"tx_b2b_p{p+1}"] = f"b2b && f_pre == {p}"; b[f"rx_ferr_p{p+1}"] = f"ferr && p_pre == {p}"
        b[f"rx_ovr_p{p+1}"] = f"ovr && p_pre == {p}"
    for k, x in D.items(): b[f"tx_data_{k}"] = f"sv && sr && sd == {x}"; b[f"rx_data_{k}"] = f"mv && mr && md == {x}"
    b.update({"tx_b2b_x4": "b2b && run >= 3", "tx_stall_8": "sv && !sr && stall >= 7", "tx_ready_while_busy": "sr && txb",
              "rx_ovr_x2": "ovr && mv && ovok", "rx_ferr_then_ok": "mrise && ffl && !ovr && !ferr",
              "rx_ovr_and_ferr": "ovr && ferr", "rx_hold_100": "mv && !mr && hold >= 99", "rx_ready_on_rise": "mrise && mr",
              "rx_false_start": "fs == 2 && !(mrise || ferr || ovr)", "rx_break": "ferr && low >= 80 * ({7'd0, p_pre} + 1)",
              "rx_busy_while_valid": "rxb && mv", "txrx_busy": "txb && rxb", "loop_byte": "lok", "loop_x3": "lok && lb >= 2",
              "cfg_change_idle": "pv && pre != p_pre && !txb && !rxb", "cfg_change_busy": "pv && pre != p_pre && (txb || rxb)"})
    return """
  wire mr = v[9]; wire [2:0] pre = v[14:12]; wire txd, txb, rxb, sr, sv, mv, ovr, ferr, rxe; wire [7:0] sd, md;
  uart_oss_top u (.clk(clk), .rst_n(rst_n), .s_req(v[0]), .s_data(v[8:1]), .m_tready(mr), .rxd_in(v[10]), .loop(v[11]),
    .pre(pre), .txd(txd), .tx_busy(txb), .rx_busy(rxb), .s_tready(sr), .s_tvalid(sv), .s_tdata(sd), .m_tvalid(mv),
    .m_tdata(md), .ovr(ovr), .ferr(ferr), .rxd_eff(rxe));
  reg pv, p_txb, p_rxb, p_mv, p_bad, p_loop, ovok, ffl, ltv; reg [2:0] p_pre, f_pre, run, stall; reg [1:0] f, fs, lb;
  reg [6:0] hold; reg [9:0] low; reg [7:0] lt;
  wire tfall = pv && !txb && p_txb, mrise = pv && mv && !p_mv, b2b = txb && (f == 1 || f == 2);
  wire rfall = pv && !rxb && p_rxb; wire bad = mrise || ferr || ovr; wire lok = mrise && p_loop && ltv && md == lt;
  always @(posedge clk) if (!rst_n) begin pv <= 0; p_txb <= 0; p_rxb <= 0; p_mv <= 0; p_bad <= 0; p_loop <= 0; ovok <= 0;
      ffl <= 0; ltv <= 0; p_pre <= 0; f_pre <= 0; run <= 0; stall <= 0; f <= 0; fs <= 0; lb <= 0; hold <= 0; low <= 0; lt <= 0; end
    else begin pv <= 1; p_txb <= txb; p_rxb <= rxb; p_mv <= mv; p_bad <= ferr || ovr; p_loop <= v[11]; p_pre <= pre;
      if (tfall) begin f <= 1; f_pre <= p_pre; end else if (b2b) f <= 0; else if (f == 1) f <= 2; else f <= 0;
      if (b2b) run <= (run == 7) ? 7 : run + 1; else if (f == 2) run <= 0;
      stall <= (sv && !sr) ? ((stall == 7) ? 7 : stall + 1) : 0;
      if (!mv || mr) ovok <= 0; else if (ovr) ovok <= 1;
      if (ferr) ffl <= 1; else if (ovr || mrise) ffl <= 0;
      hold <= (mv && !mr) ? ((hold == 127) ? 127 : hold + 1) : 0;
      if (rfall && !bad && !p_bad) fs <= 1; else if (fs == 1 && !bad) fs <= 2; else fs <= 0;
      low <= !rxe ? ((low == 1023) ? 1023 : low + 1) : 0;
      if (sv && sr) begin lt <= sd; ltv <= 1; end
      if (mrise) lb <= lok ? ((lb == 3) ? 3 : lb + 1) : 0;
    end
""", b


def _axi_cdma():
    b = {f"al_s{x}_d{y}": f"dh && s[1:0] == {x} && t[1:0] == {y}" for x in range(4) for y in range(4)}
    for k, (x, y) in {"1": (1, 1), "2-4": (2, 4), "5-16": (5, 16), "17-64": (17, 64), "65-128": (65, 128), "129-255": (129, 255), "256": (256, 256)}.items():
        b[f"len_{k}"] = f"dh && ln >= {x} && ln <= {y}"
    b.update({"src_4k": "dh && s4", "dst_4k": "dh && t4", "both_4k": "dh && s4 && t4", "src_end4k": "dh && se", "dst_end4k": "dh && te",
              "both_end4k": "dh && se && te", "both_4k_unal": "dh && s4 && t4 && s[1:0] != t[1:0] && s[1:0] != 0 && t[1:0] != 0"})
    for p in ("ar", "aw"):
        for k, (x, y) in {"1": (0, 0), "2-8": (1, 7), "9-15": (8, 14), "16": (15, 15)}.items():
            b[f"{p}len_{k}"] = f"{p}v && {p}r && {p}len[3:0] >= {x} && {p}len[3:0] <= {y}"
    for k in (1, 2, 4, 8, 3, 6, 12, 7, 14, 15): b[f"wstrb_{k:04b}"] = f"wh && wstrb == {k}"
    b.update({"ar_stall_8": "arv && !arr && c_ar >= 7", "aw_stall_8": "awv && !awr && c_aw >= 7", "w_stall_16": "wv && !wr && c_w >= 15",
              "r_stall_8": "rv && !rr && c_r >= 7", "r_stall_32": "rv && !rr && c_r >= 31"})
    for k in range(1, 5): b[f"bout_{k}"] = f"nbo == {k}"
    for k in range(1, 4): b[f"dout_{k}"] = f"ndo == {k}"
    for n, x in dict(ok=0, rslv=4, rdec=5, wslv=6, wdec=7).items(): b[f"st_{n}"] = f"sv && serr == {x}"
    b.update({"st_err_then_ok": "sv && serr == 0 && ec != 0", "st_err_x2": "sv && serr != 0 && ec >= 1", "st_err_x3": "sv && serr != 0 && ec >= 2",
              "desc_wait": "dv && !dr", "rw_same": "rv && rr && wh", "ar_w_b_same": "arv && arr && wh && bh"})
    return """
  wire dv, dr, sv, arv, arr, rv, rr, rl, awv, awr, wv, wr, wl, bv, br; wire [6:0] s, t; wire [7:0] ql, arlen, awlen; wire [3:0] serr, wstrb;
  wire [13:0] araddr, awaddr;
  axi_cdma_top u (.clk(clk), .rst_n(rst_n), .d_req(v[0]), .d_src(v[7:1]), .d_dst(v[14:8]), .d_len(v[22:15]), .t_ar(v[23]), .t_r(v[24]),
    .t_aw(v[25]), .t_w(v[26]), .t_b(v[27]), .e_r(v[28]), .e_b(v[29]), .e_dec(v[30]), .dv(dv), .dr(dr), .q_src(s), .q_dst(t), .q_len(ql),
    .sv(sv), .serr(serr), .arv(arv), .arr(arr), .arlen(arlen), .araddr(araddr), .rv(rv), .rr(rr), .rl(rl), .awv(awv), .awr(awr),
    .awlen(awlen), .awaddr(awaddr), .wv(wv), .wr(wr), .wl(wl), .wstrb(wstrb), .bv(bv), .br(br));
  wire dh = dv && dr, wh = wv && wr, bh = bv && br; wire [8:0] ln = {1'b0, ql} + 9'd1; wire [8:0] es = s + ln, et = t + ln;
  wire s4 = s[6] && es > 128, t4 = t[6] && et > 128, se = s[6] && es == 128, te = t[6] && et == 128;
  reg [2:0] c_ar, c_aw; reg [3:0] c_w, bo, dn; reg [4:0] c_r; reg [1:0] ec;
  wire [3:0] nbo = bo + (wh && wl) - bh, ndo = dn + dh - sv;
  always @(posedge clk) if (!rst_n) begin c_ar <= 0; c_aw <= 0; c_w <= 0; c_r <= 0; bo <= 0; dn <= 0; ec <= 0; end
    else begin bo <= nbo; dn <= ndo;
      c_ar <= (arv && !arr) ? ((c_ar == 7) ? 7 : c_ar + 1) : 0; c_aw <= (awv && !awr) ? ((c_aw == 7) ? 7 : c_aw + 1) : 0;
      c_w <= (wv && !wr) ? ((c_w == 15) ? 15 : c_w + 1) : 0; c_r <= (rv && !rr) ? ((c_r == 31) ? 31 : c_r + 1) : 0;
      if (sv) ec <= (serr == 0) ? 0 : ((ec == 3) ? 3 : ec + 1);
    end
""", b


_M = {"axi_cdma": _axi_cdma, "fifo": _fifo, "cache": _cache, "uart": _uart, "uart_oss": _uart_oss}


def verilog(ip, bins):
    body, b = _M[ip]()
    assert set(b) == set(bins), set(b) ^ set(bins)
    a = "\n".join(f"  assign hit[{i}] = {b[n]};" for i, n in enumerate(bins))
    return f"module fm_{ip} (input clk, input rst_n, input [31:0] v, output [{len(bins)-1}:0] hit);\n{body}{a}\nendmodule\n"
