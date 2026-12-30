# Thí nghiệm nhiều seed với UVM làm simulator (uvm-modelsim)

Seed 2000..2019, ngân sách 600,000 chu kỳ. Mỗi lô 20 test là một lần chạy UVM; coverage lấy từ coverage collector SV. Cột "== Verilator": số seed mà TOÀN BỘ đường coverage (chu kỳ, số bin phủ sau từng test) trùng hệt luồng Verilator gốc cùng seed. Cột "== báo cáo": số seed có số chu kỳ tới 100% và số bin phủ cuối trùng results/<ip>.json. Chu kỳ tới 100%: trung bình ± độ lệch chuẩn trên các seed đạt 100%.


### FIFO

| Phương pháp | Seed đã chạy | Đạt 100% | Chu kỳ tới 100% (TB ± ĐLC) | Trung vị | Bin phủ cuối (TB ± ĐLC) | == Verilator | == báo cáo | Thời gian/seed (s, TB) |
|---|---|---|---|---|---|---|---|---|
| Proposed | 20/20 | 17/20 | 383k ± 112k | 371k | 160.8 ± 0.4 / 161 | 20/20 | 20/20 | 177 |
| CRT | 20/20 | 0/20 | không đạt | không đạt | 150.4 ± 3.6 / 161 | 20/20 | 20/20 | 457 |
| CRT-RandKnob | 20/20 | 14/20 | 441k ± 104k | 433k | 160.7 ± 0.6 / 161 | 20/20 | 20/20 | 227 |
| Uniform | 20/20 | 8/20 | 439k ± 74k | 430k | 159.8 ± 1.6 / 161 | 20/20 | 20/20 | 190 |
| RFUZZ | 20/20 | 0/20 | không đạt | không đạt | 133.7 ± 3.7 / 161 | 20/20 | 20/20 | 416 |
| DirectFuzz | 20/20 | 0/20 | không đạt | không đạt | 136.2 ± 3.3 / 161 | 20/20 | 20/20 | 387 |
| Uniform-v3 | 20/20 | 8/20 | 435k ± 72k | 428k | 160.3 ± 0.7 / 161 | 20/20 | 20/20 | 570 |

### CACHE

| Phương pháp | Seed đã chạy | Đạt 100% | Chu kỳ tới 100% (TB ± ĐLC) | Trung vị | Bin phủ cuối (TB ± ĐLC) | == Verilator | == báo cáo | Thời gian/seed (s, TB) |
|---|---|---|---|---|---|---|---|---|
| Proposed | 20/20 | 18/20 | 152k ± 69k | 154k | 63.9 ± 0.3 / 64 | 20/20 | 20/20 | 158 |
| CRT | 20/20 | 0/20 | không đạt | không đạt | 59.9 ± 0.7 / 64 | 20/20 | 20/20 | 700 |
| CRT-RandKnob | 20/20 | 11/20 | 260k ± 159k | 263k | 63.5 ± 0.5 / 64 | 20/20 | 20/20 | 397 |
| Uniform | 20/20 | 18/20 | 277k ± 200k | 220k | 63.9 ± 0.5 / 64 | 20/20 | 20/20 | 218 |
| RFUZZ | 20/20 | 0/20 | không đạt | không đạt | 60.0 ± 0.8 / 64 | 20/20 | 20/20 | 11767 |
| DirectFuzz | 20/20 | 0/20 | không đạt | không đạt | 60.4 ± 0.7 / 64 | 20/20 | 20/20 | 277 |
| Uniform-v3 | 20/20 | 16/20 | 227k ± 165k | 202k | 63.8 ± 0.6 / 64 | 20/20 | 20/20 | 259 |

### UART

| Phương pháp | Seed đã chạy | Đạt 100% | Chu kỳ tới 100% (TB ± ĐLC) | Trung vị | Bin phủ cuối (TB ± ĐLC) | == Verilator | == báo cáo | Thời gian/seed (s, TB) |
|---|---|---|---|---|---|---|---|---|
| Proposed | 20/20 | 20/20 | 271k ± 96k | 270k | 63.0 ± 0.0 / 63 | 20/20 | 20/20 | 45 |
| CRT | 20/20 | 0/20 | không đạt | không đạt | 60.0 ± 0.0 / 63 | 20/20 | 20/20 | 105 |
| CRT-RandKnob | 20/20 | 20/20 | 223k ± 96k | 212k | 63.0 ± 0.0 / 63 | 20/20 | 20/20 | 34 |
| Uniform | 20/20 | 18/20 | 307k ± 100k | 277k | 62.9 ± 0.5 / 63 | 20/20 | 20/20 | 48 |
| RFUZZ | 20/20 | 0/20 | không đạt | không đạt | 58.6 ± 2.3 / 63 | 20/20 | 20/20 | 123 |
| DirectFuzz | 20/20 | 0/20 | không đạt | không đạt | 59.0 ± 2.3 / 63 | 20/20 | 20/20 | 131 |
| Uniform-v3 | 20/20 | 19/20 | 353k ± 128k | 338k | 63.0 ± 0.2 / 63 | 20/20 | 20/20 | 3256 |

**Tổng: 420 lần chạy; đường coverage trùng Verilator 420/420; chu kỳ tới 100% + bin cuối trùng báo cáo 420/420.**


Tổng thời gian mô phỏng UVM: 110.78 giờ.
