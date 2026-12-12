// UART TX/RX cấu hình được: div (2/4/8/16 chu kỳ/bit), parity (none/even/odd), 1-2 stop, 7-8 bit.
// FIFO TX/RX 4 phần tử. Cờ lỗi sticky: perr, ferr, brk, ovr, cfg_err. Lỗi cấy BUG_1..BUG_8.
module uart (
  input clk, rst_n,
  input cfg_wr, input [5:0] cfg_in,      // [1:0]div [3:2]par(0 none,1 even,2 odd) [4]stop2 [5]bits7
  input tx_wr, input [7:0] tx_data, input rx_rd, input rx_line, input clr_err,
  output reg tx_line, output tx_full, output tx_empty,
  output rx_valid, output [7:0] rx_data, output rx_full,
  output reg perr, ferr, brk, ovr, cfg_err,
  output [2:0] txst, output [2:0] rxst, output [2:0] txcnt, output [2:0] rxcnt, output [5:0] cfg_o,
  output reg rx_done, output reg [7:0] rx_last
);
  localparam S_IDLE = 0, S_START = 1, S_DATA = 2, S_PAR = 3, S_STOP = 4;
  reg [5:0] cfg; assign cfg_o = cfg;
  wire [4:0] D = 5'd2 << cfg[1:0];
  wire [3:0] NB = cfg[5] ? 4'd7 : 4'd8;
  // ---------------- TX ----------------
  reg [7:0] tq [0:3]; reg [2:0] tw, tr; wire [2:0] tc = tw - tr;
  assign txcnt = tc; assign tx_full = (tc == 4); assign tx_empty = (tc == 0);
  reg [2:0] ts; assign txst = ts; reg [4:0] tcnt; reg [3:0] tbit; reg [7:0] tsh; reg tpar;
  // ---------------- RX ----------------
  reg [7:0] rq [0:3]; reg [2:0] rw, rr; wire [2:0] rc = rw - rr;
  assign rxcnt = rc; assign rx_full = (rc == 4); assign rx_valid = (rc != 0);
  assign rx_data = rq[rr[1:0]];
  reg [2:0] rs; assign rxst = rs; reg [4:0] rcnt; reg [3:0] rbit; reg [7:0] rsh; reg rpar_ok, rstop2;
  reg rprev; reg tb2b;   // tb2b: TX vừa rời STOP (cho BUG_10)
  wire busy = (ts != S_IDLE) || (rs != S_IDLE) || !tx_empty;
  reg [7:0] tsh_full;   // khai báo trước khi dùng (ModelSim báo lỗi nếu dùng trước)
  wire tpar_bit = (cfg[3:2] == 2'd1) ? ^tsh_full : ~^tsh_full;
  wire par_en = cfg[3:2] == 2'd1 || cfg[3:2] == 2'd2;
`ifdef BUG_3
  wire rpar_exp = (cfg[3:2] == 2'd1) ? ^rsh : ^rsh;        // odd parity tính như even
`else
  wire rpar_exp = (cfg[3:2] == 2'd1) ? ^rsh : ~^rsh;
`endif
  wire [7:0] rsh_al = cfg[5] ? {1'b0, rsh[7:1]} : rsh;     // dữ liệu 7 bit căn phải

  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      cfg <= 6'b000011; tw <= 0; tr <= 0; ts <= S_IDLE; tx_line <= 1; tcnt <= 0; tbit <= 0; tsh <= 0;
      tsh_full <= 0; rw <= 0; rr <= 0; rs <= S_IDLE; rcnt <= 0; rbit <= 0; rsh <= 0; rprev <= 1;
      perr <= 0; ferr <= 0; brk <= 0; ovr <= 0; cfg_err <= 0; rpar_ok <= 1; rstop2 <= 0;
      rx_done <= 0; rx_last <= 0; tb2b <= 0;
    end else begin
      rx_done <= 0; tb2b <= 0;
      // cấu hình
      if (cfg_wr) begin
`ifdef BUG_1
        if (ts == S_IDLE && tx_empty) cfg <= cfg_in;       // quên kiểm tra RX bận
        else cfg_err <= 1;
`else
`ifdef BUG_11
        if (!busy || (rs == S_START && ts == S_IDLE && tx_empty)) cfg <= cfg_in; else cfg_err <= 1;  // quên cửa sổ START
`else
        if (!busy) cfg <= cfg_in; else cfg_err <= 1;
`endif
`endif
      end
      // TX FIFO ghi
`ifdef BUG_2
      if (tx_wr) begin tq[tw[1:0]] <= tx_data; tw <= tw + 1; end   // ghi đè khi full
`else
      if (tx_wr && !tx_full) begin tq[tw[1:0]] <= tx_data; tw <= tw + 1; end
`endif
      // TX FSM
      case (ts)
        S_IDLE: begin tx_line <= 1;
          if (!tx_empty) begin tsh <= tq[tr[1:0]]; tsh_full <= tq[tr[1:0]] & (cfg[5] ? 8'h7f : 8'hff);
            tr <= tr + 1; ts <= S_START; tx_line <= 0;
`ifdef BUG_10
            tcnt <= (tb2b && cfg[1:0] == 2'd0) ? D - 2 : D - 1;   // start bit ngắn khi back-to-back ở baud cao
`else
            tcnt <= D - 1;
`endif
          end
        end
        S_START: if (tcnt == 0) begin ts <= S_DATA; tbit <= 0; tcnt <= D - 1; tx_line <= tsh[0]; tsh <= tsh >> 1; end
                 else tcnt <= tcnt - 1;
        S_DATA: if (tcnt == 0) begin
                  tcnt <= D - 1;
                  if (tbit == NB - 1) begin
                    if (par_en) begin ts <= S_PAR; tx_line <= tpar_bit; end
                    else begin ts <= S_STOP; tx_line <= 1; tbit <= 0; end
                  end else begin tbit <= tbit + 1; tx_line <= tsh[0]; tsh <= tsh >> 1; end
                end else tcnt <= tcnt - 1;
        S_PAR: if (tcnt == 0) begin ts <= S_STOP; tx_line <= 1; tcnt <= D - 1; tbit <= 0; end
               else tcnt <= tcnt - 1;
        S_STOP: if (tcnt == 0) begin
`ifdef BUG_4
                  if (cfg[4] && tbit == 0 && cfg[1:0] != 2'd0) begin tbit <= 1; tcnt <= D - 1; end  // div=2 bỏ stop thứ 2
`else
                  if (cfg[4] && tbit == 0) begin tbit <= 1; tcnt <= D - 1; end
`endif
                  else begin ts <= S_IDLE; tb2b <= 1; end
                end else tcnt <= tcnt - 1;
        default: ts <= S_IDLE;
      endcase
      // RX FSM: phát hiện cạnh xuống, lấy mẫu giữa bit
      rprev <= rx_line;
      case (rs)
        S_IDLE: if (rprev && !rx_line) begin rs <= S_START; rcnt <= (D >> 1) - 1; end
        S_START: if (rcnt == 0) begin
`ifdef BUG_5
                   begin rs <= S_DATA; rcnt <= D - 1; rbit <= 0; rsh <= 0; end      // không lọc start giả
`else
                   if (rx_line) rs <= S_IDLE;
                   else begin rs <= S_DATA; rcnt <= D - 1; rbit <= 0; rsh <= 0; end
`endif
                 end else rcnt <= rcnt - 1;
        S_DATA: if (rcnt == 0) begin
                  rcnt <= D - 1;
                  rsh <= {rx_line, rsh[7:1]};
                  if (rbit == NB - 1) begin rs <= par_en ? S_PAR : S_STOP; rbit <= 0; end
                  else rbit <= rbit + 1;
                end else rcnt <= rcnt - 1;
        S_PAR: if (rcnt == 0) begin rpar_ok <= (rx_line == rpar_exp); rs <= S_STOP; rcnt <= D - 1; end
               else rcnt <= rcnt - 1;
        S_STOP: if (rcnt == 0) begin
                  if (cfg[4] && rbit == 0 && rx_line) begin rbit <= 1; rcnt <= D - 1; end
                  else begin
                    rs <= S_IDLE; rx_done <= 1; rx_last <= rsh_al;
`ifdef BUG_9
                    if (!rx_line && rbit == 0) begin                      // không kiểm stop thứ 2
`else
                    if (!rx_line) begin
`endif
                      ferr <= 1;
`ifdef BUG_6
                      if (rsh_al == 0 && cfg[5] == 0) brk <= 1;             // brk chỉ ở chế độ 8 bit
`else
                      if (rsh_al == 0) brk <= 1;
`endif
                    end
                    if (par_en && !rpar_ok) perr <= 1;
`ifdef BUG_7
                    if (rx_full && !rx_rd) ovr <= 1;
                    else begin rq[rw[1:0]] <= rsh_al; rw <= rw + 1; end
`else
                    if (rx_full) ovr <= 1;
                    else begin rq[rw[1:0]] <= rsh_al; rw <= rw + 1; end
`endif
                    rpar_ok <= 1;
                  end
                end else rcnt <= rcnt - 1;
        default: rs <= S_IDLE;
      endcase
      if (rx_rd && rx_valid) rr <= rr + 1;
      if (clr_err) begin perr <= 0;
`ifdef BUG_12
        if (!(rs == S_STOP && rcnt == 0 && !rx_line)) ferr <= 0;          // lỗi mới thắng lệnh xóa
`else
        ferr <= 0;
`endif
`ifndef BUG_8
        brk <= 0;
`endif
        ovr <= 0; cfg_err <= 0; end
    end
  end
`ifdef FORMAL
  initial assume (!rst_n);                                  // bắt đầu từ reset
  reg f_past = 0;
  always @(posedge clk) f_past <= 1;
  always @(*) begin
    assert (ts <= S_STOP); assert (rs <= S_STOP); assert (tc <= 4); assert (rc <= 4);
  end
  // bin tx_low_idle: hai chu kỳ liên tiếp ở IDLE thì đường TX phải ở mức 1
  always @(posedge clk) if (f_past && rst_n && $past(rst_n) && $past(ts) == S_IDLE && ts == S_IDLE)
    assert (tx_line);
  // bin rx_push_full_no_ovr: kết thúc khung khi FIFO RX đầy, không đọc/không xóa -> phải overrun
  always @(posedge clk) if (f_past && rst_n && $past(rst_n) && $past(rx_done == 0) && rx_done &&
                            $past(rc) == 4 && !$past(rx_rd) && !$past(clr_err))
    assert (ovr);
`endif
endmodule
