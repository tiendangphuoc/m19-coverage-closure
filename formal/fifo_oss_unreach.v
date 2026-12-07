// Chứng minh 4 bin unreachable của IP mã nguồn mở axis_fifo (alexforencich) trên RTL GỐC (duts/fifo_oss/upstream/),
// cùng cấu hình tham số với duts/fifo_oss/fifo_oss_top.v, mọi input tự do (không ràng buộc giao thức).
//   good_and_bad    : status_good_frame và status_bad_frame không cùng bằng 1
//   ovf_and_good    : status_overflow và status_good_frame không cùng bằng 1
//   commit_gt_depth : status_depth_commit <= status_depth
//   out_gap_in_frame: sau bắt tay của từ không phải cuối khung, m_axis_tvalid vẫn bằng 1 ở chu kỳ sau
module fifo_oss_unreach (
    input wire clk, input wire rst,
    input wire [7:0] s_tdata, input wire s_tvalid, input wire s_tlast, input wire s_tuser,
    input wire m_tready, input wire pause_req
);
    wire s_tready, m_tvalid, m_tlast, m_tuser, pause_ack, ovf, bad, good;
    wire [7:0] m_tdata; wire [4:0] depth, depth_commit;
    axis_fifo #(
        .DEPTH(16), .DATA_WIDTH(8), .KEEP_ENABLE(0), .LAST_ENABLE(1), .ID_ENABLE(0), .DEST_ENABLE(0),
        .USER_ENABLE(1), .USER_WIDTH(1), .RAM_PIPELINE(1), .OUTPUT_FIFO_ENABLE(0), .FRAME_FIFO(1),
        .USER_BAD_FRAME_VALUE(1'b1), .USER_BAD_FRAME_MASK(1'b1), .DROP_OVERSIZE_FRAME(1),
        .DROP_BAD_FRAME(1), .DROP_WHEN_FULL(0), .MARK_WHEN_FULL(0), .PAUSE_ENABLE(1), .FRAME_PAUSE(1)
    ) dut (
        .clk(clk), .rst(rst),
        .s_axis_tdata(s_tdata), .s_axis_tkeep(1'b1), .s_axis_tvalid(s_tvalid), .s_axis_tready(s_tready),
        .s_axis_tlast(s_tlast), .s_axis_tid(8'd0), .s_axis_tdest(8'd0), .s_axis_tuser(s_tuser),
        .m_axis_tdata(m_tdata), .m_axis_tkeep(), .m_axis_tvalid(m_tvalid), .m_axis_tready(m_tready),
        .m_axis_tlast(m_tlast), .m_axis_tid(), .m_axis_tdest(), .m_axis_tuser(m_tuser),
        .pause_req(pause_req), .pause_ack(pause_ack),
        .status_depth(depth), .status_depth_commit(depth_commit),
        .status_overflow(ovf), .status_bad_frame(bad), .status_good_frame(good));
    reg past_mid = 1'b0;   // chu kỳ trước có bắt tay đầu ra của từ không phải cuối khung
    reg init = 1'b1;
    always @(posedge clk) begin
        past_mid <= !rst && m_tvalid && m_tready && !m_tlast;
        init <= 1'b0;
    end
    always @(*) begin
        assume (init == rst);           // reset ở chu kỳ đầu, sau đó không reset (như trong testbench)
        assert (!(good && bad));
        assert (!(ovf && good));
        if (!init) assert (depth_commit <= depth);
        if (!rst && past_mid) assert (m_tvalid);
    end
endmodule
