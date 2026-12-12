// Scoreboard FIFO: mô hình tham chiếu chu kỳ (port từ duts/fifo/dut.py: check()).
class fifo_sb extends m19_sb_base;
  `uvm_component_utils(fifo_sb)
  localparam int D = 32;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function int ref_check();
    int q[$]; bit ovf = 0, udf = 0;
    for (int c = 0; c <= n; c++) begin
      int af = c < n ? vin[c][16:12] : 0;
      int ae = c < n ? vin[c][21:17] : 0;
      int cnt = q.size();
      bit [31:0] g = o0[c];
      // dout chỉ so khi FIFO không rỗng
      if (cnt > 0 && q[0] != g[7:0]) return c;
      if (g[8] != (cnt == D) || g[9] != (cnt == 0) || g[10] != (cnt >= af + 1) || g[11] != (cnt <= ae) ||
          g[12] != ovf || g[13] != udf || g[19:14] != cnt) return c;
      if (c == n) break;
      begin
        bit push = vin[c][0], pop = vin[c][1], fl = vin[c][2], clr = vin[c][3];
        int din = vin[c][11:4];
        bit do_pop, do_push;
        if (fl) begin
          q.delete();
          if (clr) begin ovf = 0; udf = 0; end
          continue;
        end
        do_pop = pop && cnt > 0;
        do_push = push && (cnt < D || do_pop);
        if (do_pop) void'(q.pop_front());
        if (do_push) q.push_back(din);
        if (clr) begin ovf = 0; udf = 0; end
        else begin
          if (push && !do_push) ovf = 1;
          if (pop && cnt == 0) udf = 1;
        end
      end
    end
    return -1;
  endfunction
endclass
