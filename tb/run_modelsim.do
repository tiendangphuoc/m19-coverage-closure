# Chạy trong ModelSim:  vsim -c -do "do tb/run_modelsim.do fifo stim.txt trace.txt"
# Tham số: $1 = fifo|cache|uart, $2 = file stimulus, $3 = file trace. Thêm +define+BUG_n để chạy mutant.
set ip $1
set stim $2
set trace $3
set IP [string toupper $ip]
if {[file exists work]} { vdel -lib work -all }
vlib work
vlog -sv +define+IP_$IP +incdir+tb duts/$ip/$ip.v tb/tb_top.sv
vsim -c -quiet work.tb_top +STIM=$stim +TRACE=$trace
run -all
quit -f
