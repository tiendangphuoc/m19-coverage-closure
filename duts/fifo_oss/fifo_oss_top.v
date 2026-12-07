// Wrapper môi trường kiểm chứng cho IP mã nguồn mở axis_fifo (alexforencich/verilog-axis, MIT).
// KHÔNG thuộc IP: bộ phát AXI-Stream tuân thủ giao thức (giữ tvalid/tdata/tlast/tuser tới khi bắt tay)
// và cấu hình tham số của IP (FIFO khung 16 từ, 8 bit, bỏ khung quá dài và khung lỗi, có pause).
`timescale 1ns / 1ps
module fifo_oss_top (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       s_req,
    input  wire [7:0] s_data,
    input  wire       s_last,
    input  wire       s_user,
    input  wire       m_tready,
    input  wire       pause_req,
    output wire       s_tready,
    output reg        s_tvalid,
    output reg  [7:0] s_tdata,
    output reg        s_tlast,
    output reg        s_tuser,
    output wire       m_tvalid,
    output wire [7:0] m_tdata,
    output wire       m_tlast,
    output wire       m_tuser,
    output wire       ovf,
    output wire       bad,
    output wire       good,
    output wire       pause_ack,
    output wire [4:0] depth,
    output wire [4:0] depth_commit
);
    wire rst = !rst_n;
    always @(posedge clk) begin
        if (rst) begin
            s_tvalid <= 1'b0; s_tdata <= 8'd0; s_tlast <= 1'b0; s_tuser <= 1'b0;
        end else if (s_tvalid && s_tready) begin
            s_tvalid <= 1'b0;
        end else if (!s_tvalid && s_req) begin
            s_tvalid <= 1'b1; s_tdata <= s_data; s_tlast <= s_last; s_tuser <= s_user;
        end
    end
    axis_fifo #(
        .DEPTH(16), .DATA_WIDTH(8), .KEEP_ENABLE(0), .LAST_ENABLE(1), .ID_ENABLE(0), .DEST_ENABLE(0),
        .USER_ENABLE(1), .USER_WIDTH(1), .RAM_PIPELINE(1), .OUTPUT_FIFO_ENABLE(0), .FRAME_FIFO(1),
        .USER_BAD_FRAME_VALUE(1'b1), .USER_BAD_FRAME_MASK(1'b1), .DROP_OVERSIZE_FRAME(1),
        .DROP_BAD_FRAME(1), .DROP_WHEN_FULL(0), .MARK_WHEN_FULL(0), .PAUSE_ENABLE(1), .FRAME_PAUSE(1)
    ) u_fifo (
        .clk(clk), .rst(rst),
        .s_axis_tdata(s_tdata), .s_axis_tkeep(1'b1), .s_axis_tvalid(s_tvalid), .s_axis_tready(s_tready),
        .s_axis_tlast(s_tlast), .s_axis_tid(8'd0), .s_axis_tdest(8'd0), .s_axis_tuser(s_tuser),
        .m_axis_tdata(m_tdata), .m_axis_tkeep(), .m_axis_tvalid(m_tvalid), .m_axis_tready(m_tready),
        .m_axis_tlast(m_tlast), .m_axis_tid(), .m_axis_tdest(), .m_axis_tuser(m_tuser),
        .pause_req(pause_req), .pause_ack(pause_ack),
        .status_depth(depth), .status_depth_commit(depth_commit),
        .status_overflow(ovf), .status_bad_frame(bad), .status_good_frame(good)
    );
endmodule
