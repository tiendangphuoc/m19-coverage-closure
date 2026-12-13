// Chứng minh 2 bin "unreachable" của IP mã nguồn mở ibex_icache (lowRISC Ibex, RTL GỐC trong duts/cache_oss/upstream/):
//   busy_low_outstanding: busy_o = 0 trong khi bus lệnh còn yêu cầu đã grant mà chưa trả rvalid;
//   valid_drop: valid_o rơi khi chưa bắt tay (ready_i = 0), không có branch_i, và chưa trả lỗi nào kể từ branch gần nhất.
// Môi trường được mở rộng (over-approximation) so với wrapper cache_oss_top.sv để chứng minh mạnh hơn:
//   - mọi input của icache tự do (req, branch, addr, ready, enable, inval), địa chỉ chỉ cần căn 2 byte;
//   - dữ liệu đọc RAM tag/data tự do ở mọi chu kỳ (không mô hình RAM);
//   - dữ liệu và cờ lỗi của bus lệnh tự do; chỉ giữ giao thức bus của wrapper: grant khi còn < 8 yêu cầu chờ,
//     rvalid chỉ khi còn yêu cầu chờ (trả theo thứ tự).
// Tính chất đúng trên môi trường rộng hơn thì cũng đúng trên wrapper thật.
// Chuỗi công cụ: sv2v chuyển SystemVerilog của Ibex sang Verilog, yosys + PDR của ABC (formal/pdr.sh).
module cache_oss_unreach (
    input  logic        clk,
    input  logic        req, branch, ready, gnt_en, rv_en, enable, inval,
    input  logic [30:0] addr_hi,
    input  logic [31:0] bus_rdata, 
    input  logic        bus_err,
    input  logic [ibex_pkg::IC_TAG_SIZE-1:0]  t_rdata0, t_rdata1,
    input  logic [ibex_pkg::IC_LINE_SIZE-1:0] d_rdata0, d_rdata1
);
    import ibex_pkg::*;
    // reset 1 chu kỳ đầu (giống mỗi test trong môi trường mô phỏng), sau đó không reset nữa
    logic started = 1'b0;
    always_ff @(posedge clk) started <= 1'b1;
    wire rst_n = started;

    logic valid, err, err_plus2, busy, instr_req, ecc_err, scr_req, tag_we, data_we;
    logic [31:0] rdata, addr_o, instr_addr;
    logic [1:0] tag_req, data_req;
    logic [IC_INDEX_W-1:0] t_addr, d_addr;
    logic [IC_TAG_SIZE-1:0] t_wdata;
    logic [IC_LINE_SIZE-1:0] d_wdata;
    logic instr_gnt, instr_rvalid;
    logic [3:0] cnt;

    ibex_icache u_icache (
        .clk_i(clk), .rst_ni(rst_n), .req_i(req), .branch_i(branch), .addr_i({addr_hi, 1'b0}),
        .ready_i(ready), .valid_o(valid), .rdata_o(rdata), .addr_o(addr_o), .err_o(err), .err_plus2_o(err_plus2),
        .instr_req_o(instr_req), .instr_gnt_i(instr_gnt), .instr_addr_o(instr_addr), .instr_rdata_i(bus_rdata),
        .instr_err_i(bus_err && instr_rvalid), .instr_rvalid_i(instr_rvalid),
        .ic_tag_req_o(tag_req), .ic_tag_write_o(tag_we), .ic_tag_addr_o(t_addr), .ic_tag_wdata_o(t_wdata),
        .ic_tag_rdata_i('{t_rdata0, t_rdata1}), .ic_data_req_o(data_req), .ic_data_write_o(data_we),
        .ic_data_addr_o(d_addr), .ic_data_wdata_o(d_wdata), .ic_data_rdata_i('{d_rdata0, d_rdata1}),
        .ic_scr_key_valid_i(1'b1), .ic_scr_key_req_o(scr_req),
        .icache_enable_i(enable), .icache_inval_i(inval), .busy_o(busy), .ecc_error_o(ecc_err));

    // giao thức bus của wrapper: hàng đợi tối đa 8 yêu cầu, trả theo thứ tự
    assign instr_gnt    = instr_req && gnt_en && (cnt < 8);
    assign instr_rvalid = (cnt != 0) && rv_en;
    always_ff @(posedge clk) begin
        if (!rst_n) cnt <= 0;
        else cnt <= cnt + {3'd0, instr_gnt} - {3'd0, instr_rvalid};
    end

    // theo dõi giống hàm coverage() trong duts/cache_oss/dut.py
    wire hs = valid && ready && !branch;
    logic errseen_q, hold_q;
    wire errseen_now = branch ? 1'b0 : (errseen_q || (hs && err));
    always_ff @(posedge clk) begin
        if (!rst_n) begin errseen_q <= 1'b0; hold_q <= 1'b0; end
        else begin
            errseen_q <= errseen_now;
            hold_q    <= valid && !ready && !branch && !errseen_now;
        end
    end

    // Giả thiết giao thức của lõi Ibex (cũng là ràng buộc của bộ sinh: br[0] = 1 ở mỗi test):
    // chu kỳ đầu sau reset luôn có branch_i (lõi nhảy tới địa chỉ khởi động).
    logic first_q = 1'b1;
    always_ff @(posedge clk) if (rst_n) first_q <= 1'b0;
    always_comb if (rst_n && first_q) assume (branch);

    always_comb if (rst_n) begin
        assert (!(cnt != 0 && !busy));      // busy_low_outstanding
        assert (!(hold_q && !valid));       // valid_drop
    end
endmodule
