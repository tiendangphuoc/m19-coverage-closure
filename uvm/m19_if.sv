// Interface dùng chung cho 3 IP. Input của DUT được gói thành một word 32 bit `v`
// (cùng cách gói với Python: duts/<ip>/dut.py: pack()), output gói thành o0..o2
// (cùng cách gói với tb/io_<ip>.svh). Nhờ vậy stimulus/trace trùng định dạng với luồng Python.
// in_test / last là tín hiệu phụ (sideband) driver đặt để monitor biết ranh giới test.
interface m19_if;
  logic        clk = 0;
  logic        smp = 0;       // xung lấy mẫu của monitor: trùng cạnh lên của clk, trừ mẫu kết thúc test
                              // (mẫu đó lấy KHÔNG kèm cạnh clock để DUT không đổi trạng thái, giống harness gốc)
  logic        rst_n = 0;
  logic [31:0] v = 0;
  logic        in_test = 0;   // 1 khi đang trong một test (sau reset)
  logic        last = 0;      // 1 ở mẫu cuối của test (sau chu kỳ cuối, v = 0)
  logic [31:0] test_id = 0;
  logic [31:0] o0, o1, o2;
  // Monitor lấy mẫu ngay trước cạnh lên (giá trị ổn định của chu kỳ hiện tại),
  // trùng thời điểm `dump` trong tb/tb_top.sv và harness Verilator.
  clocking mcb @(posedge smp);
    default input #1step;
    input v, in_test, last, test_id, o0, o1, o2;
  endclocking
endinterface
