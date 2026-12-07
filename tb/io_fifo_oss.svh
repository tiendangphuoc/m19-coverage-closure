  // IP mã nguồn mở axis_fifo (qua wrapper duts/fifo_oss/fifo_oss_top.v). Gói input/output giống duts/fifo_oss/harness.h
  localparam NOUT = 2;
  wire s_tready, s_tvalid, s_tlast, s_tuser, m_tvalid, m_tlast, m_tuser, ovf, bad, good, pause_ack;
  wire [7:0] s_tdata, m_tdata; wire [4:0] depth, depth_commit;
  fifo_oss_top dut (.clk(clk), .rst_n(rst_n), .s_req(v[0]), .s_data(v[8:1]), .s_last(v[9]), .s_user(v[10]),
                    .m_tready(v[11]), .pause_req(v[12]), .s_tready(s_tready), .s_tvalid(s_tvalid), .s_tdata(s_tdata),
                    .s_tlast(s_tlast), .s_tuser(s_tuser), .m_tvalid(m_tvalid), .m_tdata(m_tdata), .m_tlast(m_tlast),
                    .m_tuser(m_tuser), .ovf(ovf), .bad(bad), .good(good), .pause_ack(pause_ack),
                    .depth(depth), .depth_commit(depth_commit));
  assign o0 = {5'd0, pause_ack, good, bad, ovf, m_tuser, m_tlast, m_tdata, m_tvalid, s_tuser, s_tlast, s_tdata,
               s_tvalid, s_tready};
  assign o1 = {22'd0, depth_commit, depth};
  assign o2 = 0;
