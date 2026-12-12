// Functional coverage cache 2-way write-back: covergroup + bin theo tên (duts/cache/dut.py: BINS, coverage()).
class cache_cov extends m19_cov_base;
  `uvm_component_utils(cache_cov)
  localparam int IDLE = 0, WB = 1, REFILL = 2, FLUSH = 3, FWB = 4;
  static string SN[5] = '{"IDLE", "WB", "REFILL", "FLUSH", "FWB"};
  static string GAPB[5] = '{"0", "1", "2-3", "4-7", "8+"};
  static string DB[5] = '{"0", "1-3", "4-7", "8-15", "16"};
  static string IB[3] = '{"0", "1-3", "4+"};

  // trạng thái FSM và chuyển trạng thái
`ifndef M19_NO_CG   // +define+M19_NO_CG: bỏ covergroup (simulator không hỗ trợ / không có license); bin theo tên vẫn chạy
  covergroup cg_fsm with function sample(int st, int prev, bit has_prev);
    option.per_instance = 1;
    cp_st: coverpoint st { bins s[] = {[0:4]}; }
    cp_tr: coverpoint {prev[2:0], st[2:0]} iff (has_prev && prev != st) {
      bins IDLE_WB = {6'o01}; bins IDLE_REFILL = {6'o02}; bins WB_REFILL = {6'o12};
      bins REFILL_IDLE = {6'o20}; bins IDLE_FLUSH = {6'o03}; bins FLUSH_FWB = {6'o34};
      bins FWB_FLUSH = {6'o43}; bins FLUSH_IDLE = {6'o30}; bins FWB_IDLE = {6'o40};
    }
  endgroup
  // truy cập CPU: đọc/ghi x hit/miss x way; loại line bị thay khi miss; set bị evict dirty
  covergroup cg_acc with function sample(bit we, bit hit, bit way, int kind, int set_idx);
    option.per_instance = 1;
    cp_we: coverpoint we; cp_hit: coverpoint hit; cp_way: coverpoint way;
    x_acc: cross cp_we, cp_hit, cp_way;
    cp_kind: coverpoint kind iff (!hit) { bins inv = {0}; bins clean = {1}; bins dirty = {2}; }
    x_miss: cross cp_we, cp_kind;
    cp_evict: coverpoint set_idx iff (!hit && kind == 2) { bins s[] = {[0:7]}; }
  endgroup
  // khoảng chờ ack (WB / REFILL), số line dirty khi flush / invalidate, yêu cầu khi bận
  covergroup cg_misc with function sample(int wb_gap, int rf_gap, int fl_dirty, int inv_dirty, int busy_st);
    option.per_instance = 1;
    cp_wb:  coverpoint wb_gap  { bins b[] = {[0:4]}; }
    cp_rf:  coverpoint rf_gap  { bins b[] = {[0:4]}; }
    cp_fl:  coverpoint fl_dirty  { bins b[] = {[0:4]}; }
    cp_inv: coverpoint inv_dirty { bins b[] = {[0:2]}; }
    cp_busy: coverpoint busy_st { bins s[] = {[1:4]}; }
  endgroup
  covergroup cg_evt with function sample(bit inv_while_req, bit flush_and_inv, bit all_valid, bit all_dirty,
                                        bit thrash3, bit hit_after_refill);
    option.per_instance = 1;
    cp_a: coverpoint inv_while_req { bins hit = {1}; }
    cp_b: coverpoint flush_and_inv { bins hit = {1}; }
    cp_c: coverpoint all_valid { bins hit = {1}; }
    cp_d: coverpoint all_dirty { bins hit = {1}; }
    cp_e: coverpoint thrash3 { bins hit = {1}; }
    cp_f: coverpoint hit_after_refill { bins hit = {1}; }
    // ready_not_idle, memwrite_in_refill: unreachable (formal/), không đưa vào covergroup
  endgroup
`endif

  function new(string name, uvm_component parent);
    super.new(name, parent);
`ifndef M19_NO_CG
    cg_fsm = new(); cg_acc = new(); cg_misc = new(); cg_evt = new();
`endif
  endfunction
  function int num_plan_bins(); return 5 + 9 + 8 + 6 + 8 + 5 + 5 + 5 + 3 + 4 + 8; endfunction
  function bit h(string b); return test_hits.exists(b); endfunction
  static function int bk(int x, int e0, int e1, int e2, int e3);
    return x <= e0 ? 0 : x <= e1 ? 1 : x <= e2 ? 2 : x <= e3 ? 3 : 4;
  endfunction

  function void sample_test();
    int ms_idx[$], ms_tag[$];
    for (int c = 0; c <= n; c++) begin
      int st = o0[c][11:9];
      int pv = c > 0 ? int'(o0[c-1][11:9]) : 0;
      bit [15:0] val = o1[c][15:0], dir = o1[c][31:16];
      if (st < 5) hit_bin({"st_", SN[st]});
`ifndef M19_NO_CG
      cg_fsm.sample(st, pv, c > 0);
`endif
      if (c > 0 && pv != st && pv < 5 && st < 5 &&
          ((pv == IDLE && st inside {WB, REFILL, FLUSH}) || (pv == WB && st == REFILL) ||
           (pv == REFILL && st == IDLE) || (pv == FLUSH && st inside {FWB, IDLE}) ||
           (pv == FWB && st inside {FLUSH, IDLE})))
        hit_bin({"tr_", SN[pv], "_", SN[st]});
      if (val == 16'hffff) hit_bin("all_valid");
      if ((val & dir) == 16'hffff) hit_bin("all_dirty");
    end
    begin
      int run_wb = 0, run_rf = 0;
      for (int c = 0; c < n; c++) begin
        bit [31:0] v = vin[c], o = o0[c];
        bit req = v[0], we = v[1], ack = v[18], fl = v[19], inv = v[20];
        int a = v[9:2]; int idx = (a >> 2) & 7;
        int st = o[11:9]; bit rdy = o[0];
        bit [15:0] val = o1[c][15:0], dir = o1[c][31:16];
        bit idle = st == IDLE;
        int wbg = -1, rfg = -1, fld = -1, invd = -1, busy = -1;
        if (rdy && !idle) hit_bin("ready_not_idle");
        if (st == REFILL && o[13]) hit_bin("memwrite_in_refill");
        if (idle && req && !fl && !inv) begin
          string op = we ? "wr" : "rd";
          if (rdy) begin
            hit_bin($sformatf("%s_hit_w%0d", op, o2[c][8]));
`ifndef M19_NO_CG
            cg_acc.sample(we, 1, o2[c][8], 0, idx);
`endif
          end else begin
            int w = o2[c][9]; int l = idx * 2 + w; int kind;
            string kn;
            hit_bin($sformatf("%s_miss_w%0d", op, w));
            kind = !val[l] ? 0 : dir[l] ? 2 : 1;
            kn = kind == 0 ? "inv" : kind == 2 ? "dirty" : "clean";
            hit_bin({"miss_", op, "_", kn});
            if (kind == 2) hit_bin($sformatf("evict_dirty_set%0d", idx));
`ifndef M19_NO_CG
            cg_acc.sample(we, 0, w, kind, idx);
`endif
            ms_idx.push_back(idx); ms_tag.push_back(a >> 5);
          end
          if (c > 0 && o0[c-1][11:9] == REFILL && rdy && (o0[c-1][21:14] >> 2) == (a >> 2))
            hit_bin("hit_after_refill");
        end
        // khoảng chờ ack
        if (st == WB) begin
          if (ack) begin wbg = bk(run_wb, 0, 1, 3, 7); hit_bin({"wb_gap_", GAPB[wbg]}); run_wb = 0; end
          else run_wb++;
        end else run_wb = 0;
        if (st == REFILL) begin
          if (ack) begin rfg = bk(run_rf, 0, 1, 3, 7); hit_bin({"rf_gap_", GAPB[rfg]}); run_rf = 0; end
          else run_rf++;
        end else run_rf = 0;
        if (idle && fl) begin
          fld = bk($countones(val & dir), 0, 3, 7, 15); hit_bin({"flush_dirty_", DB[fld]});
          if (inv) hit_bin("flush_and_inv");
        end
        if (idle && !fl && inv) begin
          invd = bk($countones(val & dir), 0, 3, 99, 99); hit_bin({"inv_dirty_", IB[invd]});
          if (req) hit_bin("inv_while_req");
        end
        if (req && !idle && st < 5) begin busy = st; hit_bin({"req_busy_", SN[st]}); end
`ifndef M19_NO_CG
        cg_misc.sample(wbg, rfg, fld, invd, busy);
`endif
      end
    end
    // thrash: 3 miss liên tiếp cùng set, 3 tag khác nhau
    for (int j = 2; j < ms_idx.size(); j++)
      if (ms_idx[j-2] == ms_idx[j-1] && ms_idx[j-1] == ms_idx[j] && ms_tag[j-2] != ms_tag[j-1] &&
          ms_tag[j-1] != ms_tag[j] && ms_tag[j-2] != ms_tag[j]) begin hit_bin("thrash3"); break; end
`ifndef M19_NO_CG
    cg_evt.sample(h("inv_while_req"), h("flush_and_inv"), h("all_valid"), h("all_dirty"), h("thrash3"),
                  h("hit_after_refill"));
`endif
  endfunction

  function string cg_report();
`ifdef M19_NO_CG
    return "covergroup: tat (M19_NO_CG), chi co danh sach bin theo ten";
`else
    return $sformatf("covergroup cache: FSM %0.1f%%, truy cap %0.1f%%, cho/flush/ban %0.1f%%, su kien %0.1f%%",
                     cg_fsm.get_inst_coverage(), cg_acc.get_inst_coverage(), cg_misc.get_inst_coverage(),
                     cg_evt.get_inst_coverage());
`endif
  endfunction
endclass
