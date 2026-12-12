// Scoreboard cache: port từ duts/cache/dut.py: check().
//  arch = giá trị kiến trúc (lần ghi CPU gần nhất), back = bộ nhớ quan sát trên bus.
//  Đọc phải trả arch; invalidate => arch = back; flush xong => back == arch.
class cache_sb extends m19_sb_base;
  `uvm_component_utils(cache_sb)
  localparam int IDLE = 0, FLUSH = 3, FWB = 4;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function int ref_check();
    byte unsigned arch[256], back[256];
    for (int i = 0; i < 256; i++) begin arch[i] = 8'((i * 7 + 3) & 'hff); back[i] = arch[i]; end
    for (int c = 0; c < n; c++) begin
      bit [31:0] v = vin[c], o = o0[c];
      bit req = v[0], we = v[1], ack = v[18], fl = v[19], inv = v[20];
      int addr = v[9:2]; byte unsigned wdata = v[17:10];
      bit ready = o[0]; byte unsigned rdata = o[8:1]; int st = o[11:9];
      bit mreq = o[12], mwe = o[13]; int maddr = o[21:14]; byte unsigned mwdata = o[29:22];
      if (ready && st != IDLE) return c;
      if (mreq && mwe && ack) back[maddr] = mwdata;
      if (st == IDLE && !fl && inv) begin arch = back; continue; end
      if (ready && req) begin
        if (we) arch[addr] = wdata;
        else if (rdata != arch[addr]) return c;
      end
      if ((st == FLUSH || st == FWB) && o0[c+1][11:9] == IDLE)
        if (arch != back) return c;
    end
    return -1;
  endfunction
endclass
