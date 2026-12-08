#!/bin/bash
# Chứng minh không giới hạn bằng PDR/IC3 của ABC (đi kèm yosys): tự tìm bất biến quy nạp khi k-induction thất bại.
# Dùng: bash formal/pdr.sh "<file .v>" <top> <thư mục ra>   -> in "Property proved" nếu mọi assert đúng.
# $1 = file list, $2 = top, $3 = outdir
set -e
mkdir -p $3
yosys -q -p "read_verilog -formal $1; prep -top $2; flatten; memory_map; opt -full -nosdff -nodffe; async2sync; chformal -assume -early; chformal -live -fair -cover -remove; opt_clean; setundef -anyseq; opt -keepdc -fast -nosdff -nodffe; dffunmap; techmap; opt -fast -nosdff -nodffe; dffunmap; abc -g AND -fast; opt_clean; write_aiger -I -B -zinit $3/m.aig" 2>&1 | grep -v Warning || true
timeout 600 yosys-abc -c "read_aiger $3/m.aig; fold; strash; pdr" | tail -3
