// Scoreboard cho IP mã nguồn mở axis_fifo: mô hình tham chiếu mức giao dịch (port từ duts/fifo_oss/dut.py: check()).
class fifo_oss_sb extends m19_sb_base;
  `uvm_component_utils(fifo_oss_sb)
  localparam int D = 16;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function int ref_check();
    int cur_d[$], cur_l[$], cur_u[$];
    int ew_d[$], ew_l[$], ew_u[$], ew_c[$];   // từ của khung tốt dự kiến ở đầu ra + chu kỳ nhận tlast
    int ep_c[$]; byte ep_t[$];               // xung trạng thái dự kiến
    int k, oi; bit inframe;
    for (int c = 0; c < n; c++) begin
      if (o0[c][1] && o0[c][0]) begin
        cur_d.push_back(o0[c][9:2]); cur_l.push_back(o0[c][10]); cur_u.push_back(o0[c][11]);
        if (o0[c][10]) begin
          if (cur_d.size() > D) begin ep_c.push_back(c); ep_t.push_back("o"); end
          else if (o0[c][11]) begin ep_c.push_back(c); ep_t.push_back("b"); end
          else begin
            ep_c.push_back(c); ep_t.push_back("g");
            foreach (cur_d[i]) begin
              ew_d.push_back(cur_d[i]); ew_l.push_back(cur_l[i]); ew_u.push_back(cur_u[i]); ew_c.push_back(c);
            end
          end
          cur_d.delete(); cur_l.delete(); cur_u.delete();
        end
      end
    end
    // xung trạng thái: đúng loại, đúng thứ tự, trễ 1-2 chu kỳ
    k = 0;
    for (int c = 0; c <= n; c++) begin
      byte ts[3]; bit hs[3];
      ts = '{"o", "b", "g"}; hs = '{o0[c][23], o0[c][24], o0[c][25]};
      for (int j = 0; j < 3; j++) if (hs[j]) begin
        if (k >= ep_c.size()) return c;
        if (ts[j] != ep_t[k] || c < ep_c[k] + 1 || c > ep_c[k] + 2) return c;
        k++;
      end
    end
    if (k < ep_c.size() && ep_c[k] + 2 <= n) return ep_c[k];
    // dữ liệu đầu ra
    oi = 0;
    for (int c = 0; c < n; c++) if (o0[c][12] && vin[c][11]) begin
      if (oi >= ew_d.size()) return c;
      if (o0[c][20:13] != ew_d[oi] || o0[c][21] != ew_l[oi] || o0[c][22] != ew_u[oi] || c <= ew_c[oi]) return c;
      oi++;
    end
    // giao thức đầu ra, pause
    inframe = 0;
    for (int c = 0; c < n; c++) begin
      if (c > 0 && o0[c-1][12] && !vin[c-1][11])
        if (!o0[c][12] || o0[c][20:13] != o0[c-1][20:13] || o0[c][21] != o0[c-1][21]) return c;
      if (inframe && !o0[c][12]) return c;
      if (o0[c][12] && vin[c][11]) inframe = !o0[c][21];
      if (o0[c][26] && o0[c][12]) return c;
      if (c > 0 && o0[c][26] && !o0[c-1][26] && inframe) return c;
    end
    for (int c = 0; c <= n; c++) if (o1[c][4:0] > D || o1[c][9:5] > o1[c][4:0]) return c;
    for (int c = 1; c < n; c++)
      if (o0[c][1] && !o0[c][0] && !o0[c-1][0] && o1[c][4:0] != D) return c;
    return -1;
  endfunction
endclass
