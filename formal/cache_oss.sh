#!/bin/bash
# 2 bin "unreachable" của CACHE_OSS (ibex_icache gốc): busy_low_outstanding, valid_drop.
# Cần sv2v (https://github.com/zachjs/sv2v, đã dùng bản v0.0.13) trong PATH hoặc biến SV2V; yosys, yosys-abc.
# Dùng: bash formal/cache_oss.sh [giây cho mỗi tính chất, mặc định 2400]
# Kết quả (14/12/2026, 4 lõi): PDR KHÔNG hội tụ trong thời gian cho phép với cả hai tính chất; chỉ có kết quả
# giới hạn độ sâu (PDR đã loại mọi phản ví dụ dài tới số khung cuối cùng in ra). Xem báo cáo Mục 3.9.
cd "$(dirname "$0")/.."
SV2V=${SV2V:-sv2v}; T=${1:-2400}; out=formal/out_cache_oss; mkdir -p $out
U=duts/cache_oss/upstream
$SV2V -E Assert -DSYNTHESIS -I $U $U/ibex_pkg.sv $U/prim_secded_inv_28_22_dec.sv $U/prim_secded_inv_28_22_enc.sv \
  $U/prim_secded_inv_39_32_dec.sv $U/prim_secded_inv_39_32_enc.sv $U/ibex_icache.sv formal/cache_oss_unreach.sv > $out/co.v || exit 1
# AIGER: FF không reset được khởi tạo tùy ý (write_aiger -zinit thêm input tự do), giả thiết thành ràng buộc
yosys -q -p "read_verilog -formal $out/co.v; prep -top cache_oss_unreach; flatten; memory_map; opt -full -nosdff -nodffe; async2sync; chformal -assume -early; chformal -live -fair -cover -remove; opt_clean; setundef -anyseq; opt -keepdc -fast -nosdff -nodffe; dffunmap; techmap; opt -fast -nosdff -nodffe; dffunmap; abc -g AND -fast; opt_clean; write_aiger -I -B -zinit $out/m.aig" 2>&1 | grep -iv warning
yosys-abc -c "read_aiger $out/m.aig; fold; strash; scorr; dc2; write_aiger $out/m2.aig" > /dev/null
for k in 0 1; do
  name=$([ $k = 0 ] && echo busy_low_outstanding || echo valid_drop)
  echo "== cache_oss: PDR $name (tối đa $T s)"
  timeout $((T + 30)) yosys-abc -c "read_aiger $out/m2.aig; cone -O $k -s; pdr -v -T $T" 2>&1 | grep -v "^\s*$" | tail -n 2
done
# Không có giả thiết "branch_i ở chu kỳ đầu sau reset", BMC tìm được phản ví dụ 4 chu kỳ cho valid_drop:
# lõi gửi req mà chưa branch, icache trả valid rồi hạ xuống. Bộ sinh stimulus luôn đặt br[0] = 1.
