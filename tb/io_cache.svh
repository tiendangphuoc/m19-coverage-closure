  localparam NOUT = 3;
  wire ready, mreq, mwe, hw, vw; wire [7:0] rdata, maddr, mwdata, lru; wire [2:0] st; wire [15:0] val, dir;
  cache_top dut (.clk(clk), .rst_n(rst_n), .req(v[0]), .we(v[1]), .addr(v[9:2]), .wdata(v[17:10]),
                 .mem_ack(v[18]), .flush(v[19]), .inv(v[20]), .ready(ready), .rdata(rdata),
                 .mem_req(mreq), .mem_we(mwe), .mem_addr(maddr), .mem_wdata(mwdata), .st(st),
                 .valid_v(val), .dirty_v(dir), .lru_v(lru), .dbg_hway(hw), .dbg_vway(vw));
  assign o0 = {2'd0, mwdata, maddr, mwe, mreq, st, rdata, ready};
  assign o1 = {dir, val};
  assign o2 = {22'd0, vw, hw, lru};
