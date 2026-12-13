# Mở waveform FIFO đã dump bằng "make wave IP=fifo":  vsim -view out/fifo/wave.wlf -do ../tb/wave_fifo.do
add wave -divider "Clock/reset"
add wave wave:/tb_top/clk wave:/tb_top/rst_n
add wave -divider "Input"
add wave wave:/tb_top/dut/push wave:/tb_top/dut/pop
add wave -radix hex wave:/tb_top/dut/din
add wave -radix unsigned wave:/tb_top/dut/cfg_af
add wave -divider "Output"
add wave -radix unsigned wave:/tb_top/dut/count
add wave wave:/tb_top/dut/almost_full wave:/tb_top/dut/full wave:/tb_top/dut/empty wave:/tb_top/dut/overflow
add wave -radix hex wave:/tb_top/dut/dout
wave zoom range 300ns 900ns
