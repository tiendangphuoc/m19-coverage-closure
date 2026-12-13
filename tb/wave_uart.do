# Mở waveform UART đã dump bằng "make wave IP=uart":  vsim -view out/uart/wave.wlf -do ../tb/wave_uart.do
add wave wave:/tb_top/clk
add wave wave:/tb_top/dut/tx_wr
add wave -radix hex wave:/tb_top/dut/tx_data
add wave wave:/tb_top/dut/tx_line wave:/tb_top/dut/rx_line wave:/tb_top/dut/rx_valid
add wave -radix hex wave:/tb_top/dut/rx_data
add wave wave:/tb_top/dut/perr wave:/tb_top/dut/ferr wave:/tb_top/dut/ovr
wave zoom full
