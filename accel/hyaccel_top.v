// SINH TỰ ĐỘNG từ hyaccel_top.v.in
// Top cho DE10-Standard (5CSXFC6D6F31C6). Điều khiển qua cáp USB-Blaster bằng In-System Sources and Probes (không cần HPS, không cần Platform Designer).
// source: [79] đồng hồ ghi (đổi mức = ghi một lần), [78:72] địa chỉ làn/thanh ghi, [71:64] chưa dùng, [63:0] dữ liệu. probe: [63:0] dữ liệu đọc, [64] bận, [65] KEY0.
module hyaccel_top #(parameter LANES = 1) (input CLOCK_50, input [3:0] KEY, output [9:0] LEDR);
  wire clk = CLOCK_50; reg [3:0] rs = 0; always @(posedge clk) rs <= {rs[2:0], KEY[0]}; wire rst_n = rs[3];
  wire [79:0] src; reg [65:0] prb; reg [2:0] tg; always @(posedge clk) if (!rst_n) tg <= 0; else tg <= {tg[1:0], src[79]};
  wire wr = tg[2] ^ tg[1]; wire [6:0] adr = src[78:72]; wire [63:0] d = src[63:0];
  altsource_probe #(.sld_auto_instance_index("NO"), .sld_instance_index(0), .instance_id("M19"), .probe_width(66), .source_width(80), .source_initial_value("0"), .enable_metastability("YES"))
    issp (.source(src), .probe(prb), .source_clk(clk), .source_ena(1'b1));
  reg [39:0] ep0; reg [31:0] nep; reg [3:0] cfg; reg [10:0] plen, rwa; reg [5:0] twa; reg [9:0] lra; reg [5:0] word; reg [7:0] lane; reg go, clr, stop; reg [628-1:0] cm;
  reg ram_we, tab_we; reg [60:0] ram_wd; reg [5:0] tab_wd; reg [10:0] ram_wa; reg [5:0] tab_wa;
  always @(posedge clk) if (!rst_n) begin ep0 <= 0; nep <= 0; cfg <= 0; plen <= 0; rwa <= 0; twa <= 0; lra <= 0; word <= 0; lane <= 0; go <= 0; clr <= 0; stop <= 0; cm <= 0; ram_we <= 0; tab_we <= 0; end
    else begin go <= 0; clr <= 0; stop <= 0; ram_we <= 0; tab_we <= 0;
      if (wr) case (adr)
        0: begin go <= d[0]; clr <= d[1]; stop <= d[2]; end
        1: ep0 <= d[39:0]; 2: nep <= d[31:0]; 3: cfg <= d[3:0]; 4: plen <= d[10:0]; 5: rwa <= d[10:0];
        6: begin ram_we <= 1; ram_wd <= d[60:0]; ram_wa <= rwa; rwa <= rwa + 1; end
        7: twa <= d[5:0]; 8: begin tab_we <= 1; tab_wd <= d[5:0]; tab_wa <= twa; twa <= twa + 1; end
        9: cm <= {cm, d}; 10: lra <= d[9:0]; 11: word <= d[5:0]; 12: lane <= d[7:0]; default: ; endcase end
  wire [LANES-1:0] busy; wire [47:0] nc [0:LANES-1]; wire [628-1:0] cv [0:LANES-1]; wire [9:0] ln [0:LANES-1]; wire [628+55:0] lr [0:LANES-1]; genvar i;
  // mỗi làn chạy một dải phiên riêng: số phiên = {làn, ep0[31:0]} cộng với ep0[39:32]
  generate for (i = 0; i < LANES; i = i + 1) begin : ln_
    hyaccel_lane u (.clk(clk), .rst_n(rst_n), .go(go), .stop(stop), .ep0(ep0 + (i << 28)), .nep(nep), .uniform(cfg[0]), .steer(cfg[1]), .tab_we(tab_we), .tab_wa(tab_wa), .tab_wd(tab_wd), .plen(plen),
      .ram_we(ram_we), .ram_wa(ram_wa), .ram_wd(ram_wd), .clr(clr), .clr_mask(cm), .busy(busy[i]), .ncyc(nc[i]), .covered(cv[i]), .logn(ln[i]), .log_ra(lra), .log_rd(lr[i]), .dbg_v(), .dbg_en(), .dbg_hit(), .dbg_prov()); end endgenerate
  // đọc: word 0..15 = từ 64 bit thứ word của bản ghi nhật ký; 16..31 = coverage; 32 = số chu kỳ; 33 = số bản ghi; 34 = mã nhận dạng
  reg [1023:0] m0, m1; always @(posedge clk) begin m0 <= lr[lane]; m1 <= cv[lane];
    prb <= {KEY[0], |busy, word < 16 ? m0[word[3:0]*64 +: 64] : word < 32 ? m1[word[3:0]*64 +: 64] : word == 32 ? {16'd0, nc[lane]} : word == 33 ? {54'd0, ln[lane]} : word == 34 ? 64'h4D31390000000001 : 64'd0}; end
  reg [25:0] hb; always @(posedge clk) hb <= hb + 1; assign LEDR = {hb[25], 7'd0, rst_n, |busy};
endmodule
