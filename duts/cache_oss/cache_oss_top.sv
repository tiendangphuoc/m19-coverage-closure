// Wrapper môi trường kiểm chứng cho IP mã nguồn mở ibex_icache (lowRISC Ibex, Apache-2.0).
// KHÔNG thuộc IP: (1) RAM tag/data 1 cổng đọc đồng bộ cho 2 way, (2) bộ nhớ lệnh trên bus instr_*:
// dữ liệu = hàm băm cố định của địa chỉ, vùng 0xF000-0xFFFF trả lỗi bus, grant/rvalid do stimulus cho phép,
// trả theo thứ tự, tối đa 8 yêu cầu chờ.
module cache_oss_top import ibex_pkg::*; (
    input  logic        clk,
    input  logic        rst_n,
    input  logic        req, branch, ready, gnt_en, rv_en, enable, inval,
    input  logic [14:0] addr_hw,
    output logic        valid, err, err_plus2, busy,
    output logic [31:0] rdata, addr_o,
    output logic        instr_req, instr_gnt, instr_rvalid, instr_err,
    output logic [31:0] instr_addr,
    output logic [1:0]  tag_req, data_req,
    output logic        tag_we, data_we, ecc_err,
    output logic [7:0]  tag_addr
);
    function automatic logic [31:0] mem_word(input logic [31:0] a);
        logic [31:0] x;
        x = {a[31:2], 2'b00} ^ 32'h9e3779b9;
        x = x ^ (x << 13); x = x ^ (x >> 17); x = x ^ (x << 5);
        x = x * 32'h2545F491;
        return x ^ (x >> 15);
    endfunction

    logic [IC_INDEX_W-1:0] t_addr, d_addr;
    logic [IC_TAG_SIZE-1:0] t_wdata, t_rdata [IC_NUM_WAYS];
    logic [IC_LINE_SIZE-1:0] d_wdata, d_rdata [IC_NUM_WAYS];
    logic err_p2, scr_req;
    logic [31:0] bus_rdata;

    ibex_icache u_icache (
        .clk_i(clk), .rst_ni(rst_n), .req_i(req), .branch_i(branch), .addr_i({16'd0, addr_hw, 1'b0}),
        .ready_i(ready), .valid_o(valid), .rdata_o(rdata), .addr_o(addr_o), .err_o(err), .err_plus2_o(err_plus2),
        .instr_req_o(instr_req), .instr_gnt_i(instr_gnt), .instr_addr_o(instr_addr), .instr_rdata_i(bus_rdata),
        .instr_err_i(instr_err), .instr_rvalid_i(instr_rvalid),
        .ic_tag_req_o(tag_req), .ic_tag_write_o(tag_we), .ic_tag_addr_o(t_addr), .ic_tag_wdata_o(t_wdata),
        .ic_tag_rdata_i(t_rdata), .ic_data_req_o(data_req), .ic_data_write_o(data_we), .ic_data_addr_o(d_addr),
        .ic_data_wdata_o(d_wdata), .ic_data_rdata_i(d_rdata), .ic_scr_key_valid_i(1'b1), .ic_scr_key_req_o(scr_req),
        .icache_enable_i(enable), .icache_inval_i(inval), .busy_o(busy), .ecc_error_o(ecc_err));
    assign tag_addr = t_addr;

    // RAM tag/data (đọc đồng bộ)
    logic [IC_TAG_SIZE-1:0] tmem [IC_NUM_WAYS][2**IC_INDEX_W];
    logic [IC_LINE_SIZE-1:0] dmem [IC_NUM_WAYS][2**IC_INDEX_W];
    for (genvar w = 0; w < IC_NUM_WAYS; w++) begin : g_ram
        always_ff @(posedge clk) begin
            if (tag_req[w]) begin
                if (tag_we) tmem[w][t_addr] <= t_wdata;
                t_rdata[w] <= tmem[w][t_addr];
            end
            if (data_req[w]) begin
                if (data_we) dmem[w][d_addr] <= d_wdata;
                d_rdata[w] <= dmem[w][d_addr];
            end
        end
    end

    // bộ nhớ lệnh: hàng đợi yêu cầu đã grant, trả theo thứ tự
    logic [31:0] q [8];
    logic [2:0] wp, rp; logic [3:0] cnt;
    assign instr_gnt = instr_req && gnt_en && (cnt < 8);
    assign instr_rvalid = (cnt != 0) && rv_en;
    assign bus_rdata = mem_word(q[rp]);
    assign instr_err = instr_rvalid && (q[rp][15:12] == 4'hF) && (q[rp][31:16] == 16'd0);
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            wp <= 0; rp <= 0; cnt <= 0;
        end else begin
            if (instr_gnt) begin q[wp] <= instr_addr; wp <= wp + 1; end
            if (instr_rvalid) rp <= rp + 1;
            cnt <= cnt + {3'd0, instr_gnt} - {3'd0, instr_rvalid};
        end
    end
endmodule
