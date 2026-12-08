// Chứng minh bin "rx_ovr_and_ferr" của IP mã nguồn mở uart (alexforencich) là unreachable:
// overrun_error và frame_error không bao giờ cùng bằng 1. Dùng RTL GỐC (duts/uart_oss/upstream/), mọi input tự do.
module uart_oss_unreach (
    input wire clk, input wire rst,
    input wire [7:0] s_axis_tdata, input wire s_axis_tvalid, input wire m_axis_tready,
    input wire rxd, input wire [15:0] prescale
);
    wire s_axis_tready, m_axis_tvalid, txd, tx_busy, rx_busy, ovr, ferr;
    wire [7:0] m_axis_tdata;
    uart #(.DATA_WIDTH(8)) dut (
        .clk(clk), .rst(rst),
        .s_axis_tdata(s_axis_tdata), .s_axis_tvalid(s_axis_tvalid), .s_axis_tready(s_axis_tready),
        .m_axis_tdata(m_axis_tdata), .m_axis_tvalid(m_axis_tvalid), .m_axis_tready(m_axis_tready),
        .rxd(rxd), .txd(txd), .tx_busy(tx_busy), .rx_busy(rx_busy),
        .rx_overrun_error(ovr), .rx_frame_error(ferr), .prescale(prescale));
    always @(*) assert (!(ovr && ferr));
endmodule
