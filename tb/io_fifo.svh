  localparam NOUT = 1;
  wire [7:0] dout; wire full, empty, af, ae, ovf, udf; wire [5:0] count;
  fifo dut (.clk(clk), .rst_n(rst_n), .push(v[0]), .pop(v[1]), .flush(v[2]), .clr_err(v[3]),
            .din(v[11:4]), .cfg_af(v[16:12]), .cfg_ae(v[21:17]), .dout(dout), .full(full),
            .empty(empty), .almost_full(af), .almost_empty(ae), .overflow(ovf), .underflow(udf), .count(count));
  assign o0 = {12'd0, count, udf, ovf, ae, af, empty, full, dout};
  assign o1 = 0; assign o2 = 0;
