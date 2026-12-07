# Danh sách file cho testbench SV của IP cache (đường dẫn tính từ sim/).
# Dùng chung cho ModelSim/Questa (vlog -f) và Icarus (iverilog -c).
# Macro IP_CACHE (chọn io_cache.svh trong tb_top) và BUG_n (lỗi cấy) do Makefile truyền.
+incdir+../tb
../duts/cache/cache.v
../tb/tb_top.sv
