// Cache controller 2-way, 8 set, line 4 word x 8 bit, write-back/write-allocate, LRU.
// Bộ nhớ ngoài: giao dịch từng word, mem_ack do testbench điều khiển (tạo backpressure).
// Lệnh: flush (ghi lại mọi line dirty), inv (xóa valid/dirty, bỏ dữ liệu dirty).
// Lỗi cấy BUG_1..BUG_8 (giữ lại).
module cache (
  input clk, rst_n,
  input req, we, input [7:0] addr, input [7:0] wdata,
  output reg ready, output reg [7:0] rdata,
  input flush, inv,
  output reg mem_req, output reg mem_we, output reg [7:0] mem_addr, output reg [7:0] mem_wdata,
  input mem_ack, input [7:0] mem_rdata,
  output [2:0] st, output [15:0] valid_v, output [15:0] dirty_v, output [7:0] lru_v,
  output dbg_hway, output dbg_vway
);
  localparam IDLE = 3'd0, WB = 3'd1, REFILL = 3'd2, FLUSH = 3'd3, FWB = 3'd4;
  reg [2:0] state; assign st = state;
  reg [7:0] data [0:63];          // {set,way,off}
  reg [2:0] tag [0:15];           // {set,way}
  reg [15:0] valid, dirty; reg [7:0] lru;   // lru[s]=way nạn nhân kế tiếp
  assign valid_v = valid; assign dirty_v = dirty; assign lru_v = lru;
  wire [1:0] off = addr[1:0]; wire [2:0] idx = addr[4:2]; wire [2:0] tg = addr[7:5];
  wire [3:0] l0 = {idx, 1'b0}, l1 = {idx, 1'b1};
`ifdef BUG_8
  wire h0 = valid[l0] && tag[l0][1:0] == tg[1:0];  // so tag thiếu bit
  wire h1 = valid[l1] && tag[l1][1:0] == tg[1:0];
`elsif BUG_6
  wire h0 = valid[l0] && tag[l0] == tg;
  wire h1 = tag[l1] == tg;                          // bỏ valid của way1
`else
  wire h0 = valid[l0] && tag[l0] == tg;
  wire h1 = valid[l1] && tag[l1] == tg;
`endif
  wire hit = h0 | h1; wire hway = h1 & ~h0;
  wire vway = !valid[l0] ? 1'b0 : (!valid[l1] ? 1'b1 : lru[idx]);
  assign dbg_hway = hway; assign dbg_vway = vway;
  reg [2:0] m_idx, m_tag, v_tag; reg m_way; reg [1:0] cnt; reg [3:0] fptr;
  wire [3:0] ml = {m_idx, m_way};
  reg [3:0] gap; reg was_wb, jr; reg [7:0] jr_prev; reg all_d;   // trạng thái phụ cho BUG_9..12

  always @(*) begin
    ready = 0; rdata = 8'h00; mem_req = 0; mem_we = 0; mem_addr = 0; mem_wdata = 0;
    case (state)
      IDLE: if (!flush && !inv && req && hit) begin ready = 1; rdata = data[{idx, hway, off}];
`ifdef BUG_12
              if (jr && off == 2'd3) rdata = jr_prev;      // forwarding sai ngay sau refill
`endif
            end
      WB: begin mem_req = 1; mem_we = 1;
`ifdef BUG_2
        mem_addr = {m_tag, m_idx, cnt};
`else
        mem_addr = {v_tag, m_idx, cnt};
`endif
        mem_wdata = data[{ml, cnt}]; end
      REFILL: begin mem_req = 1; mem_addr = {m_tag, m_idx, cnt}; end
      FWB: begin mem_req = 1; mem_we = 1; mem_addr = {tag[fptr], fptr[3:1], cnt};
`ifdef BUG_7
        mem_wdata = data[{fptr[3:1], 1'b0, cnt}]; end
`else
        mem_wdata = data[{fptr, cnt}]; end
`endif
      default: ;
    endcase
  end

  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      state <= IDLE; valid <= 0; dirty <= 0; lru <= 0; cnt <= 0; fptr <= 0;
      m_idx <= 0; m_tag <= 0; v_tag <= 0; m_way <= 0; gap <= 0;
      tag[0] <= 0; tag[1] <= 0; tag[2] <= 0; tag[3] <= 0; tag[4] <= 0; tag[5] <= 0; tag[6] <= 0; tag[7] <= 0; tag[8] <= 0; tag[9] <= 0; tag[10] <= 0; tag[11] <= 0; tag[12] <= 0; tag[13] <= 0; tag[14] <= 0; tag[15] <= 0;  // reset tag để mọi simulator xác định như nhau
      was_wb <= 0; jr <= 0; jr_prev <= 0; all_d <= 0;
    end else begin
    jr <= 0;
    gap <= (mem_req && !mem_ack) ? ((gap == 15) ? 15 : gap + 1) : 0;
    case (state)
      IDLE:
        if (flush) begin state <= FLUSH; fptr <= 0; all_d <= &(valid & dirty); end
        else if (inv) begin valid <= 0;
dirty <= 0;
`ifdef BUG_5
          valid <= valid & 16'hAAAA;               // inv quên xóa valid của way1
`endif
        end
        else if (req) begin
          if (hit) begin
            if (we) begin data[{idx, hway, off}] <= wdata;
`ifdef BUG_11
              if (!was_wb) dirty[{idx, hway}] <= 1'b1;   // ghi sau write-back không đánh dấu dirty
`elsif BUG_1
              dirty[{idx, 1'b0}] <= 1'b1;          // đánh dấu dirty sai way
`else
              dirty[{idx, hway}] <= 1'b1;
`endif
            end
            lru[idx] <= ~hway; was_wb <= 0;
          end else begin
            m_idx <= idx; m_tag <= tg; m_way <= vway; v_tag <= tag[{idx, vway}]; cnt <= 0;
            state <= (valid[{idx, vway}] && dirty[{idx, vway}]) ? WB : REFILL;
          end
        end
`ifdef BUG_9
      WB: if (mem_ack || gap >= 8) begin                // watchdog sai: bỏ qua word khi chờ ack lâu
`else
      WB: if (mem_ack) begin
`endif
            cnt <= cnt + 1;
            if (cnt == 3) begin dirty[ml] <= 0; state <= REFILL; was_wb <= 1; end
          end
      REFILL:
`ifdef BUG_4
          if (mem_ack || cnt == 3) begin           // word cuối không chờ ack
`else
          if (mem_ack) begin
`endif
            data[{ml, cnt}] <= mem_rdata; cnt <= cnt + 1;
            if (cnt == 3) begin valid[ml] <= 1; dirty[ml] <= 0; tag[ml] <= m_tag; state <= IDLE;
              jr <= 1; jr_prev <= data[{ml, 2'd2}]; end
          end
      FLUSH:
`ifdef BUG_10
        if (valid[fptr] && dirty[fptr] && !(all_d && fptr == 15)) begin state <= FWB; cnt <= 0; end  // bỏ line cuối khi mọi line dirty
`else
        if (valid[fptr] && dirty[fptr]) begin state <= FWB; cnt <= 0; end
`endif
`ifdef BUG_3
        else if (fptr == 14) state <= IDLE;        // bỏ qua line cuối
`else
        else if (fptr == 15) state <= IDLE;
`endif
        else fptr <= fptr + 1;
      FWB: if (mem_ack) begin
            cnt <= cnt + 1;
            if (cnt == 3) begin dirty[fptr] <= 0;
              if (fptr == 15) state <= IDLE; else begin fptr <= fptr + 1; state <= FLUSH; end
            end
          end
      default: state <= IDLE;
    endcase
    end
  end
`ifdef FORMAL
  initial assume (!rst_n);                                  // bắt đầu từ reset
  always @(*) begin
    assert (state <= FWB);
    assert (!ready || state == IDLE);                         // bin ready_not_idle
    assert (!(state == REFILL && mem_we));                    // bin memwrite_in_refill
  end
`endif
endmodule

// Wrapper: cache + bộ nhớ chính 256 word (khởi tạo lại khi reset)
module cache_top (
  input clk, rst_n, req, we, input [7:0] addr, input [7:0] wdata, input flush, inv, mem_ack,
  output ready, output [7:0] rdata, output mem_req, mem_we, output [7:0] mem_addr, mem_wdata,
  output [2:0] st, output [15:0] valid_v, dirty_v, output [7:0] lru_v, output dbg_hway, dbg_vway
);
  reg [7:0] mem [0:255];
  wire [7:0] mem_rdata = mem_ack ? mem[mem_addr] : 8'hEE;  // dữ liệu chỉ hợp lệ khi ack
  cache u (.clk(clk), .rst_n(rst_n), .req(req), .we(we), .addr(addr), .wdata(wdata),
    .ready(ready), .rdata(rdata), .flush(flush), .inv(inv), .mem_req(mem_req), .mem_we(mem_we),
    .mem_addr(mem_addr), .mem_wdata(mem_wdata), .mem_ack(mem_ack), .mem_rdata(mem_rdata),
    .st(st), .valid_v(valid_v), .dirty_v(dirty_v), .lru_v(lru_v), .dbg_hway(dbg_hway), .dbg_vway(dbg_vway));
  integer i;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) for (i = 0; i < 256; i = i + 1) mem[i] = i[7:0] * 8'd7 + 8'd3;
    else if (mem_req && mem_we && mem_ack) mem[mem_addr] = mem_wdata;
endmodule
