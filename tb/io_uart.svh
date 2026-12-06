  localparam NOUT = 2;
  wire txl, txf, txe, rxv, rxf, perr, ferr, brk, ovr, cerr, done; wire [7:0] rxd, last;
  wire [2:0] ts, rs, tc, rc; wire [5:0] cfg;
  uart dut (.clk(clk), .rst_n(rst_n), .cfg_wr(v[0]), .cfg_in(v[6:1]), .tx_wr(v[7]), .tx_data(v[15:8]),
            .rx_rd(v[16]), .rx_line(v[17]), .clr_err(v[18]), .tx_line(txl), .tx_full(txf), .tx_empty(txe),
            .rx_valid(rxv), .rx_data(rxd), .rx_full(rxf), .perr(perr), .ferr(ferr), .brk(brk), .ovr(ovr),
            .cfg_err(cerr), .txst(ts), .rxst(rs), .txcnt(tc), .rxcnt(rc), .cfg_o(cfg), .rx_done(done), .rx_last(last));
  assign o0 = {2'd0, rc, tc, rs, ts, cerr, ovr, brk, ferr, perr, rxf, rxd, rxv, txe, txf, txl};
  assign o1 = {17'd0, last, done, cfg};
  assign o2 = 0;
