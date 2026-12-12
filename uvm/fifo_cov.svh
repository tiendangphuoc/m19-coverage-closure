// Functional coverage FIFO: covergroup SystemVerilog + đánh dấu bin theo tên của coverage plan
// (duts/fifo/dut.py: BINS, coverage()). Bin unreachable (đã chứng minh formal) đặt là ignore_bins.
class fifo_cov extends m19_cov_base;
  `uvm_component_utils(fifo_cov)
  localparam int D = 32;
  static string OPS[5] = '{"idle", "push", "pop", "pushpop", "flush"};
  static string REG[4] = '{"empty", "low", "high", "full"};

  // số phần tử: cnt_0 .. cnt_32
`ifndef M19_NO_CG   // +define+M19_NO_CG: bỏ covergroup (simulator không hỗ trợ / không có license); bin theo tên vẫn chạy
  covergroup cg_cnt with function sample(int cnt);
    option.per_instance = 1;
    cp_cnt: coverpoint cnt { bins k[] = {[0:32]}; }
  endgroup
  // thao tác x vùng đầy: op_<op>@<vùng>
  covergroup cg_op with function sample(int op, int rg);
    option.per_instance = 1;
    cp_op: coverpoint op { bins o[] = {[0:4]}; }
    cp_rg: coverpoint rg { bins r[] = {[0:3]}; }
    x_op_rg: cross cp_op, cp_rg;
  endgroup
  // ngưỡng cấu hình: af_cfg_k, ae_cfg_k, af_rise_cfg_k
  covergroup cg_cfg with function sample(int af_cfg, bit af_on, bit af_rise_same, int ae_cfg, bit ae_on);
    option.per_instance = 1;
    cp_af:      coverpoint af_cfg iff (af_on)        { bins k[] = {[0:31]}; }
    cp_af_rise: coverpoint af_cfg iff (af_rise_same) { bins k[] = {[0:31]}; }
    cp_ae:      coverpoint ae_cfg iff (ae_on)        { bins k[] = {[1:31]}; ignore_bins unreach = {0}; }
  endgroup
  // sự kiện và chuỗi (lấy mẫu một lần mỗi test, 1 = test đã đạt)
  covergroup cg_evt with function sample(bit af_rise, bit af_fall, bit ae_rise, bit ae_fall, bit ovf_set,
      bit udf_set, bit clr_while_err, bit flush_while_err, bit af_and_ae, bit drain, bit pp_full,
      bit wrap3, bit ovf_and_udf, bit full_and_empty, bit ovf_not_full);
    option.per_instance = 1;
    cp_af_rise:   coverpoint af_rise         { bins hit = {1}; }
    cp_af_fall:   coverpoint af_fall         { bins hit = {1}; }
    cp_ae_rise:   coverpoint ae_rise         { bins hit = {1}; }
    cp_ae_fall:   coverpoint ae_fall         { bins hit = {1}; }
    cp_ovf_set:   coverpoint ovf_set         { bins hit = {1}; }
    cp_udf_set:   coverpoint udf_set         { bins hit = {1}; }
    cp_clr_err:   coverpoint clr_while_err   { bins hit = {1}; }
    cp_flush_err: coverpoint flush_while_err { bins hit = {1}; }
    cp_af_ae:     coverpoint af_and_ae       { bins hit = {1}; }
    cp_drain:     coverpoint drain           { bins hit = {1}; }
    cp_pp_full:   coverpoint pp_full         { bins hit = {1}; }
    cp_wrap3:     coverpoint wrap3           { bins hit = {1}; }
    cp_ovf_udf:   coverpoint ovf_and_udf     { bins hit = {1}; }
    // full_and_empty, ovf_not_full: unreachable (formal/), không đưa vào covergroup
  endgroup
`endif

  function new(string name, uvm_component parent);
    super.new(name, parent);
`ifndef M19_NO_CG
    cg_cnt = new(); cg_op = new(); cg_cfg = new(); cg_evt = new();
`endif
  endfunction
  function int num_plan_bins(); return 33 + 20 + 8 + 3 * 32 + 7; endfunction

  function bit h(string b); return test_hits.exists(b); endfunction

  function void sample_test();
    bit seen_full = 0; int pp = 0, pushes = 0;
    for (int c = 0; c <= n; c++) begin
      int cnt = o0[c][19:14];
      if (cnt <= D) hit_bin($sformatf("cnt_%0d", cnt));
`ifndef M19_NO_CG
      cg_cnt.sample(cnt);
`endif
    end
    for (int c = 0; c < n; c++) begin
      bit [31:0] v = vin[c], o = o0[c];
      bit push = v[0], pop = v[1], fl = v[2], clr = v[3];
      int afc = v[16:12], aec = v[21:17];
      int cnt = o[19:14];
      bit full = o[8], empty = o[9], af = o[10], ae = o[11], ovf = o[12], udf = o[13];
      int op = fl ? 4 : (push && pop) ? 3 : pop ? 2 : push ? 1 : 0;
      int rg = cnt == 0 ? 0 : cnt == D ? 3 : cnt >= D / 2 ? 2 : 1;
      bit af_rise_same = c > 0 && af && !o0[c-1][10] && afc == int'(vin[c-1][16:12]);
      hit_bin({"op_", OPS[op], "@", REG[rg]});
`ifndef M19_NO_CG
      cg_op.sample(op, rg);
`endif
      if (af) hit_bin($sformatf("af_cfg_%0d", afc));
      if (ae && cnt > 0) hit_bin($sformatf("ae_cfg_%0d", aec));
      if (af_rise_same) hit_bin($sformatf("af_rise_cfg_%0d", afc));
`ifndef M19_NO_CG
      cg_cfg.sample(afc, af, af_rise_same, aec, ae && cnt > 0);
`endif
      if ((ovf || udf) && clr && !fl) hit_bin("clr_while_err");
      if ((ovf || udf) && fl) hit_bin("flush_while_err");
      if (af && ae) hit_bin("af_and_ae");
      if (full && empty) hit_bin("full_and_empty");
      if (o0[c+1][12] && !ovf && !full) hit_bin("ovf_not_full");
      if (ovf && udf) hit_bin("ovf_and_udf");
      // chuỗi: full -> empty không flush; push+pop khi full liên tiếp; tổng số lần push
      if (fl) begin seen_full = 0; pushes = 0; pp = 0; continue; end
      if (full) seen_full = 1;
      else if (empty && seen_full) begin hit_bin("drain_full_to_empty"); seen_full = 0; end
      if (full && push && pop) begin
        pp++;
        if (pp >= 4) hit_bin("pushpop_full_x8");
      end else pp = 0;
      if (push && (!full || pop)) begin
        pushes++;
        if (pushes >= 3 * D + 1) hit_bin("wrap_3x");
      end
    end
    for (int c = 1; c <= n; c++) begin
      bit [31:0] a = o0[c-1], b = o0[c];
      if (b[10] && !a[10]) hit_bin("af_rise");
      if (!b[10] && a[10]) hit_bin("af_fall");
      if (b[11] && !a[11]) hit_bin("ae_rise");
      if (!b[11] && a[11]) hit_bin("ae_fall");
      if (b[12] && !a[12]) hit_bin("ovf_set");
      if (b[13] && !a[13]) hit_bin("udf_set");
    end
`ifndef M19_NO_CG
    cg_evt.sample(h("af_rise"), h("af_fall"), h("ae_rise"), h("ae_fall"), h("ovf_set"), h("udf_set"),
                  h("clr_while_err"), h("flush_while_err"), h("af_and_ae"), h("drain_full_to_empty"),
                  h("pushpop_full_x8"), h("wrap_3x"), h("ovf_and_udf"), h("full_and_empty"), h("ovf_not_full"));
`endif
  endfunction

  function string cg_report();
`ifdef M19_NO_CG
    return "covergroup: tat (M19_NO_CG), chi co danh sach bin theo ten";
`else
    return $sformatf("covergroup FIFO: cnt %0.1f%%, op x vung %0.1f%%, nguong %0.1f%%, su kien %0.1f%%",
                     cg_cnt.get_inst_coverage(), cg_op.get_inst_coverage(), cg_cfg.get_inst_coverage(),
                     cg_evt.get_inst_coverage());
`endif
  endfunction
endclass
