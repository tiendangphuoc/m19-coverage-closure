# Danh sách file cho testbench SV của IP uart (đường dẫn tính từ sim/).
# Dùng chung cho ModelSim/Questa (vlog -f) và Icarus (iverilog -c).
# Macro IP_UART (chọn io_uart.svh trong tb_top) và BUG_n (lỗi cấy) do Makefile truyền.
+incdir+../tb
../duts/uart/uart.v
../tb/tb_top.sv
