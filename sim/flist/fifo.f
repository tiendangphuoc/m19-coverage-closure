# Danh sách file cho testbench SV của IP fifo (đường dẫn tính từ sim/).
# Dùng chung cho ModelSim/Questa (vlog -f) và Icarus (iverilog -c).
# Macro IP_FIFO (chọn io_fifo.svh trong tb_top) và BUG_n (lỗi cấy) do Makefile truyền.
+incdir+../tb
../duts/fifo/fifo.v
../tb/tb_top.sv
