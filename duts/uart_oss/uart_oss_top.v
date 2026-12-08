// Wrapper môi trường kiểm chứng cho IP mã nguồn mở uart (alexforencich/verilog-uart, MIT).
// KHÔNG thuộc IP: chỉ gồm (1) bộ phát AXI-Stream tuân thủ giao thức (giữ tvalid/tdata tới khi bắt tay),
// (2) bộ chọn loopback rxd = txd, (3) prescale = pre + 1 để thời gian bit ngắn (8..64 chu kỳ).
`timescale 1ns / 1ps
module uart_oss_top (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       s_req,        // yêu cầu gửi 1 byte (bỏ qua nếu bộ phát đang giữ byte cũ)
    input  wire [7:0] s_data,
    input  wire       m_tready,
    input  wire       rxd_in,
    input  wire       loop,
    input  wire [2:0] pre,
    output wire       txd,
    output wire       tx_busy,
    output wire       rx_busy,
    output wire       s_tready,
    output reg        s_tvalid,
    output reg  [7:0] s_tdata,
    output wire       m_tvalid,
    output wire [7:0] m_tdata,
    output wire       ovr,
    output wire       ferr,
    output wire       rxd_eff
);
    wire rst = !rst_n;
    assign rxd_eff = loop ? txd : rxd_in;
    always @(posedge clk) begin
        if (rst) begin
            s_tvalid <= 1'b0; s_tdata <= 8'd0;
        end else if (s_tvalid && s_tready) begin
            s_tvalid <= 1'b0;
        end else if (!s_tvalid && s_req) begin
            s_tvalid <= 1'b1; s_tdata <= s_data;
        end
    end
    uart #(.DATA_WIDTH(8)) u_uart (
        .clk(clk), .rst(rst),
        .s_axis_tdata(s_tdata), .s_axis_tvalid(s_tvalid), .s_axis_tready(s_tready),
        .m_axis_tdata(m_tdata), .m_axis_tvalid(m_tvalid), .m_axis_tready(m_tready),
        .rxd(rxd_eff), .txd(txd),
        .tx_busy(tx_busy), .rx_busy(rx_busy), .rx_overrun_error(ovr), .rx_frame_error(ferr),
        .prescale({13'd0, pre} + 16'd1)
    );
endmodule
