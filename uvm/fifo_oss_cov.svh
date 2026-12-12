// Functional coverage cho IP mã nguồn mở axis_fifo: covergroup SV + bin theo tên của coverage plan
// (duts/fifo_oss/dut.py: BINS, coverage()). 4 bin unreachable (đã chứng minh PDR) đặt là ignore_bins.
class fifo_oss_cov extends m19_cov_base;
  `uvm_component_utils(fifo_oss_cov)
  localparam int D = 16;
`ifndef M19_NO_CG   // +define+M19_NO_CG: bỏ covergroup (simulator không hỗ trợ / không có license); bin theo tên vẫn chạy
  covergroup cg_depth with function sample(int dep, int com);
    option.per_instance = 1;
    cp_dep: coverpoint dep { bins k[] = {[0:16]}; }
    cp_com: coverpoint com { bins k[] = {[0:16]}; }
    x_unreach: cross cp_dep, cp_com { ignore_bins com_gt_dep = x_unreach with (cp_com > cp_dep); }
  endgroup
  covergroup cg_flen with function sample(int len);
    option.per_instance = 1;
    cp_len: coverpoint len { bins l1 = {1}; bins l2_7 = {[2:7]}; bins l8_15 = {[8:15]}; bins l16 = {16}; }
  endgroup
  covergroup cg_status with function sample(bit ovf, bit bad, bit good);
    option.per_instance = 1;
    cp_ovf: coverpoint ovf { bins hit = {1}; }
    cp_bad: coverpoint bad { bins hit = {1}; }
    cp_good: coverpoint good { bins hit = {1}; }
    x_st: cross cp_ovf, cp_bad, cp_good { ignore_bins unreach = x_st; }   // 2 xung cùng lúc: unreachable
  endgroup
`endif
  function new(string name, uvm_component parent);
    super.new(name, parent);
`ifndef M19_NO_CG
    cg_depth = new(); cg_flen = new(); cg_status = new();
`endif
  endfunction
  function int num_plan_bins(); return 60; endfunction
  function void sample_test();
    int L; bit inframe; int stored; byte ev[$]; int run;
    for (int c = 0; c <= n; c++) begin
      int dep = o1[c][4:0], com = o1[c][9:5];
`ifndef M19_NO_CG
      cg_depth.sample(dep, com);
`endif
`ifndef M19_NO_CG
      cg_status.sample(o0[c][23], o0[c][24], o0[c][25]);
`endif
      if (dep <= D) hit_bin($sformatf("depth_%0d", dep));
      if (com <= D) hit_bin($sformatf("commit_%0d", com));
      if (o0[c][23]) hit_bin("drop_oversize");
      if (o0[c][24]) hit_bin("drop_bad");
      if (o0[c][25]) hit_bin("good_frame");
      if (o0[c][25] && o0[c][24]) hit_bin("good_and_bad");
      if (o0[c][23] && o0[c][25]) hit_bin("ovf_and_good");
      if (com > dep) hit_bin("commit_gt_depth");
      if (o0[c][23]) ev.push_back("o");
      if (o0[c][24]) ev.push_back("b");
      if (o0[c][25]) ev.push_back("g");
    end
    for (int i = 0; i + 1 < ev.size(); i++) begin
      if (ev[i] == "b" && ev[i+1] == "g") hit_bin("good_after_bad");
      if (ev[i] == "o" && ev[i+1] == "b") hit_bin("bad_after_ovf");
      if (ev[i] == "o" && ev[i+1] == "g") hit_bin("ovf_then_good");
    end
    // đầu ra
    L = 0; inframe = 0;
    for (int c = 0; c < n; c++) begin
      bit mv = o0[c][12], ml = o0[c][21], mr = vin[c][11];
      if (c > 0 && inframe && !mv) hit_bin("out_gap_in_frame");
      if (mv && mr) begin
        L++; inframe = 1;
        if (ml) begin
`ifndef M19_NO_CG
          cg_flen.sample(L);
`endif
          if (L == 1) hit_bin("flen_1"); else if (L < 8) hit_bin("flen_2_7");
          else if (L < D) hit_bin("flen_8_15"); else if (L == D) hit_bin("flen_16");
          L = 0; inframe = 0;
          if (c + 1 < n && o0[c+1][12]) hit_bin("out_b2b");
        end
      end
      if (mv && !mr && L > 0) hit_bin("out_stall_mid");
    end
    // đầu vào
    L = 0;
    for (int c = 0; c < n; c++) if (o0[c][1] && o0[c][0]) begin
      L++;
      if (o0[c][10]) begin
        bit o = 0, b = 0;
        for (int w = c; w < c + 4 && w <= n; w++) begin o |= o0[w][23]; b |= o0[w][24]; end
        if (o && L == D + 1) hit_bin("oversize_len_17");
        if (b && L == 1) hit_bin("bad_len_1");
        L = 0;
      end
    end
    run = 0;
    for (int c = 0; c < n; c++) begin
      bit st = o0[c][1] && !o0[c][0];
      run = st ? run + 1 : 0;
      if (run >= 1) hit_bin("in_stall");
      if (run >= 8) begin hit_bin("in_stall_8"); break; end
    end
    for (int c = 0; c < n; c++) begin
      bit ih = o0[c][1] && o0[c][0], oh = o0[c][12] && vin[c][11];
      if (ih && oh) hit_bin("inout_same");
      if (ih && oh && o1[c][4:0] == D) hit_bin("inout_full");
      if (o0[c][26]) hit_bin("pause_ack");
      if (o0[c][26] && o1[c][4:0] == 0) hit_bin("pause_while_empty");
    end
    L = 0; stored = 0;
    for (int c = 0; c < n; c++) begin
      bit oh = o0[c][12] && vin[c][11];
      if (vin[c][12] && L > 0 && !o0[c][26]) hit_bin("pause_mid_frame");
      if (oh) L = o0[c][21] ? 0 : L + 1;
      stored += o0[c][25] - (oh && o0[c][21]);
      if (stored >= 3) hit_bin("frames_stored_3");
    end
  endfunction
  function string cg_report();
`ifdef M19_NO_CG
    return "covergroup: tat (M19_NO_CG), chi co danh sach bin theo ten";
`else
    return $sformatf("covergroup: depth/commit %.1f%%, do dai khung %.1f%%, xung trang thai %.1f%%",
                     cg_depth.get_inst_coverage(), cg_flen.get_inst_coverage(), cg_status.get_inst_coverage());
`endif
  endfunction
endclass
