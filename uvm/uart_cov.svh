// Functional coverage UART: covergroup + bin theo tên (duts/uart/dut.py: BINS, coverage()).
class uart_cov extends m19_cov_base;
  `uvm_component_utils(uart_cov)
  localparam int I_ = 0, ST = 1, DA = 2, PA = 3, SP = 4;
  static string PARN[4] = '{"none", "even", "odd", "none"};   // parity = 3 coi như none

  // khung hoàn tất (TX: SP->IDLE, RX: rx_done) x tốc độ baud x parity x định dạng
`ifndef M19_NO_CG   // +define+M19_NO_CG: bỏ covergroup (simulator không hỗ trợ / không có license); bin theo tên vẫn chạy
  covergroup cg_frame with function sample(bit is_rx, int div, int par, bit stop2, bit bits7);
    option.per_instance = 1;
    cp_dir: coverpoint is_rx;
    cp_div: coverpoint div { bins d[] = {[0:3]}; }
    cp_par: coverpoint par { bins none = {0, 3}; bins even = {1}; bins odd = {2}; }
    cp_stop2: coverpoint stop2;
    cp_bits7: coverpoint bits7;
    x_div_par: cross cp_dir, cp_div, cp_par;
    x_fmt: cross cp_dir, cp_stop2, cp_bits7;
  endgroup
  // số phần tử trong FIFO TX / RX
  covergroup cg_cnt with function sample(int tc, int rc);
    option.per_instance = 1;
    cp_tc: coverpoint tc { bins k[] = {[0:4]}; }
    cp_rc: coverpoint rc { bins k[] = {[0:4]}; }
  endgroup
  // TX back-to-back theo tốc độ baud
  covergroup cg_b2b with function sample(int div);
    option.per_instance = 1;
    cp_div: coverpoint div { bins d[] = {[0:3]}; }
  endgroup
  // cờ lỗi và tình huống góc (lấy mẫu một lần mỗi test)
  covergroup cg_evt with function sample(bit perr_even, bit perr_odd, bit ferr, bit brk, bit brk_bits7,
      bit ovr, bit false_start, bit perr_and_ferr, bit ferr_stop2_second, bit tx_wr_full, bit rx_rd_empty,
      bit cfg_err, bit cfg_change, bit txrx_both_busy, bit rx_done_rd_full, bit clr_while_err,
      bit cfg_err_rx_busy);
    option.per_instance = 1;
    cp_01: coverpoint perr_even { bins hit = {1}; }
    cp_02: coverpoint perr_odd { bins hit = {1}; }
    cp_03: coverpoint ferr { bins hit = {1}; }
    cp_04: coverpoint brk { bins hit = {1}; }
    cp_05: coverpoint brk_bits7 { bins hit = {1}; }
    cp_06: coverpoint ovr { bins hit = {1}; }
    cp_07: coverpoint false_start { bins hit = {1}; }
    cp_08: coverpoint perr_and_ferr { bins hit = {1}; }
    cp_09: coverpoint ferr_stop2_second { bins hit = {1}; }
    cp_10: coverpoint tx_wr_full { bins hit = {1}; }
    cp_11: coverpoint rx_rd_empty { bins hit = {1}; }
    cp_12: coverpoint cfg_err { bins hit = {1}; }
    cp_13: coverpoint cfg_change { bins hit = {1}; }
    cp_14: coverpoint txrx_both_busy { bins hit = {1}; }
    cp_15: coverpoint rx_done_rd_full { bins hit = {1}; }
    cp_16: coverpoint clr_while_err { bins hit = {1}; }
    cp_17: coverpoint cfg_err_rx_busy { bins hit = {1}; }
    // tx_low_idle, rx_push_full_no_ovr: unreachable (formal/), không đưa vào covergroup
  endgroup
`endif

  function new(string name, uvm_component parent);
    super.new(name, parent);
`ifndef M19_NO_CG
    cg_frame = new(); cg_cnt = new(); cg_b2b = new(); cg_evt = new();
`endif
  endfunction
  function int num_plan_bins(); return 24 + 8 + 2 + 7 + 10 + 4 + 4 + 6; endfunction
  function bit h(string b); return test_hits.exists(b); endfunction
  // các trường của output
  function int ts(int c);  return o0[c][20:18]; endfunction
  function int rs(int c);  return o0[c][23:21]; endfunction
  function int cfg(int c); return o1[c][5:0]; endfunction
  function bit done(int c); return o1[c][6]; endfunction
  function void frame(string dir, int g);
    hit_bin($sformatf("%s_div%0d_%s", dir, g & 3, PARN[(g >> 2) & 3]));
    hit_bin($sformatf("%s_stop%0d_bits%0d", dir, ((g >> 4) & 1) + 1, 8 - ((g >> 5) & 1)));
`ifndef M19_NO_CG
    cg_frame.sample(dir == "rx", g & 3, (g >> 2) & 3, (g >> 4) & 1, (g >> 5) & 1);
`endif
  endfunction

  function void sample_test();
    for (int c = 0; c <= n; c++) begin
      int tc = o0[c][26:24], rc = o0[c][29:27];
      if (c < n && ts(c) == SP && ts(c+1) == I_) frame("tx", cfg(c));
      if (done(c)) frame("rx", cfg(c));
      if (tc <= 4) hit_bin($sformatf("txcnt_%0d", tc));
      if (rc <= 4) hit_bin($sformatf("rxcnt_%0d", rc));
`ifndef M19_NO_CG
      cg_cnt.sample(tc, rc);
`endif
      if (ts(c) != I_ && rs(c) != I_) hit_bin("txrx_both_busy");
      if (ts(c) == I_ && !o0[c][0] && (c == 0 || ts(c-1) == I_)) hit_bin("tx_low_idle");
      if (c + 2 <= n && ts(c) == SP && ts(c+1) == I_ && ts(c+2) == ST) begin
        hit_bin($sformatf("tx_b2b_div%0d", cfg(c) & 3));
`ifndef M19_NO_CG
        cg_b2b.sample(cfg(c) & 3);
`endif
      end
    end
    for (int c = 1; c <= n; c++) begin
      bit [31:0] a = o0[c-1], b = o0[c];
      int g = cfg(c-1);
      if (b[13] && !a[13]) begin             // perr lên
        int p = (g >> 2) & 3;
        if (p == 1 || p == 2) hit_bin({"perr_", PARN[p]});
        if (b[14] && !a[14]) hit_bin("perr_and_ferr");
      end
      if (b[14] && !a[14]) begin             // ferr lên
        hit_bin("ferr");
        if (((g >> 4) & 1) && rs(c-1) == SP) begin
          int D = 2 << (g & 3); int cntsp = 0;
          for (int k = (c - 1 - D > 0 ? c - 1 - D : 0); k < c; k++) if (rs(k) == SP) cntsp++;
          if (cntsp > D) hit_bin("ferr_stop2_second");
        end
      end
      if (b[15] && !a[15]) begin hit_bin("brk"); if ((g >> 5) & 1) hit_bin("brk_bits7"); end
      if (b[16] && !a[16]) hit_bin("ovr");
      if (b[17] && !a[17]) hit_bin("cfg_err");
    end
    for (int c = 0; c < n; c++) begin
      bit [31:0] v = vin[c], o = o0[c];
      bit cw = v[0], tw = v[7], rd = v[16], clr = v[18];
      if (rs(c) == ST && rs(c+1) == I_) hit_bin("false_start");
      if (tw && o[1]) hit_bin("tx_wr_full");
      if (rd && !o[3]) hit_bin("rx_rd_empty");
      if (cfg(c+1) != cfg(c)) hit_bin("cfg_change");
      if (cw && rs(c) != I_ && ts(c) == I_ && o[2]) hit_bin("cfg_err_rx_busy");
      if (done(c+1) && rd && o[12] && rs(c) == SP) hit_bin("rx_done_rd_full");
      if ((o[13] || o[14] || o[15] || o[16]) && clr) hit_bin("clr_while_err");
      if (done(c+1) && o[29:27] == 4 && !rd && !clr && !o0[c+1][16]) hit_bin("rx_push_full_no_ovr");
    end
`ifndef M19_NO_CG
    cg_evt.sample(h("perr_even"), h("perr_odd"), h("ferr"), h("brk"), h("brk_bits7"), h("ovr"),
                  h("false_start"), h("perr_and_ferr"), h("ferr_stop2_second"), h("tx_wr_full"),
                  h("rx_rd_empty"), h("cfg_err"), h("cfg_change"), h("txrx_both_busy"),
                  h("rx_done_rd_full"), h("clr_while_err"), h("cfg_err_rx_busy"));
`endif
  endfunction

  function string cg_report();
`ifdef M19_NO_CG
    return "covergroup: tắt (M19_NO_CG), chỉ có danh sách bin theo tên";
`else
    return $sformatf("covergroup UART: khung %0.1f%%, số phần tử FIFO %0.1f%%, back-to-back %0.1f%%, sự kiện %0.1f%%",
                     cg_frame.get_inst_coverage(), cg_cnt.get_inst_coverage(), cg_b2b.get_inst_coverage(),
                     cg_evt.get_inst_coverage());
`endif
  endfunction
endclass
