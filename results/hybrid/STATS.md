# HyCov: thử nghiệm sơ bộ (seed 7000-7029, chốt trước ở docs/THU_NGHIEM_LUAN_VAN.md)

## fifo (ngân sách 600,000, 161 bin reachable)

| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |
|---|---|---|---|---|---|
| CRT-RandKnob | 22/30 | 505k | 359k – 590k | 0.41 | 0.00 |
| Uniform-v3 | 16/30 | 594k | 492k – không đạt | 0.76 | 0.00 |
| Proposed | 25/30 | 451k | 323k – 552k | 0.59 | 0.00 |
| HyCov | 30/30 | 105k | 97k – 114k | 0.45 | 0.30 |
| HyCov-v3 | 30/30 | 119k | 101k – 134k | 0.52 | 0.30 |
| HyCov-TS | 30/30 | 109k | 101k – 118k | 0.43 | 0.29 |
| HyCov-RandState | 30/30 | 139k | 128k – 151k | 1.34 | 1.14 |
| HyCov-Reset | 27/30 | 284k | 187k – 419k | 3.89 | 3.60 |

## cache (ngân sách 600,000, 64 bin reachable)

| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |
|---|---|---|---|---|---|
| CRT-RandKnob | 14/30 | không đạt | 239k – không đạt | 1.19 | 0.00 |
| Uniform-v3 | 25/30 | 215k | 113k – 382k | 0.43 | 0.00 |
| Proposed | 24/30 | 259k | 148k – 458k | 0.73 | 0.00 |
| HyCov | 30/30 | 58k | 45k – 71k | 0.75 | 0.62 |
| HyCov-v3 | 30/30 | 57k | 50k – 77k | 0.96 | 0.80 |
| HyCov-TS | 30/30 | 69k | 50k – 105k | 1.11 | 1.00 |
| HyCov-RandState | 26/30 | 115k | 63k – 473k | 2.81 | 2.58 |
| HyCov-Reset | 18/30 | 462k | 207k – không đạt | 7.84 | 6.44 |

## uart (ngân sách 600,000, 63 bin reachable)

| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |
|---|---|---|---|---|---|
| CRT-RandKnob | 30/30 | 246k | 185k – 320k | 0.11 | 0.00 |
| Uniform-v3 | 28/30 | 261k | 221k – 331k | 0.15 | 0.00 |
| Proposed | 30/30 | 271k | 198k – 375k | 0.16 | 0.00 |
| HyCov | 30/30 | 180k | 148k – 224k | 3.13 | 2.98 |
| HyCov-v3 | 30/30 | 208k | 174k – 252k | 3.38 | 3.24 |
| HyCov-TS | 30/30 | 199k | 153k – 293k | 2.33 | 2.22 |
| HyCov-RandState | 30/30 | 214k | 162k – 302k | 3.25 | 3.10 |
| HyCov-Reset | 30/30 | 183k | 135k – 256k | 2.65 | 2.56 |

## uart_oss (ngân sách 3,000,000, 63 bin reachable)

| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |
|---|---|---|---|---|---|
| CRT-RandKnob | 30/30 | 930k | 576k – 1100k | 1.33 | 0.00 |
| Uniform-v3 | 30/30 | 1398k | 1027k – 1634k | 1.73 | 0.00 |
| Proposed | 29/30 | 1169k | 886k – 1519k | 1.57 | 0.00 |
| HyCov | 30/30 | 355k | 266k – 422k | 5.38 | 4.73 |
| HyCov-v3 | 30/30 | 387k | 313k – 522k | 6.03 | 5.29 |
| HyCov-TS | 30/30 | 284k | 235k – 394k | 1.25 | 0.93 |
| HyCov-RandState | 30/30 | 603k | 509k – 883k | 9.85 | 8.96 |
| HyCov-Reset | 30/30 | 710k | 545k – 907k | 16.68 | 15.74 |

## axi_cdma (ngân sách 600,000, 71 bin reachable)

| Phương pháp | Đạt 100% | Trung vị chu kỳ tới 100% | Tứ phân vị | Thời gian thật (s) | Thời gian giải (s) |
|---|---|---|---|---|---|
| CRT-RandKnob | 13/30 | không đạt | 439k – không đạt | 0.25 | 0.00 |
| Uniform-v3 | 16/30 | 569k | 370k – không đạt | 0.36 | 0.00 |
| Proposed | 14/30 | không đạt | 283k – không đạt | 0.29 | 0.00 |
| HyCov | 30/30 | 92k | 72k – 123k | 0.99 | 0.92 |
| HyCov-v3 | 30/30 | 94k | 65k – 130k | 0.65 | 0.58 |
| HyCov-TS | 30/30 | 88k | 65k – 114k | 0.95 | 0.89 |
| HyCov-RandState | 30/30 | 99k | 81k – 123k | 1.72 | 1.66 |
| HyCov-Reset | 30/30 | 79k | 60k – 92k | 0.28 | 0.25 |

| Họ | IP | A so với B | p | p_Holm | A12 = P(A nhỏ hơn) |
|---|---|---|---|---|---|
| primary | fifo | HyCov so với Proposed | 3e-11 | 2.9e-10 | 1.00 |
| primary | fifo | HyCov so với CRT-RandKnob | 2.9e-11 | 2.9e-10 | 1.00 |
| primary | cache | HyCov so với Proposed | 1.8e-09 | 9.1e-09 | 0.95 |
| primary | cache | HyCov so với CRT-RandKnob | 1.1e-10 | 8.6e-10 | 0.98 |
| primary | uart | HyCov so với Proposed | 0.00047 | 0.00094 | 0.76 |
| primary | uart | HyCov so với CRT-RandKnob | 0.0026 | 0.0026 | 0.73 |
| primary | uart_oss | HyCov so với Proposed | 9.8e-10 | 6.8e-09 | 0.96 |
| primary | uart_oss | HyCov so với CRT-RandKnob | 8.5e-09 | 2.5e-08 | 0.93 |
| primary | axi_cdma | HyCov so với Proposed | 3e-09 | 1.2e-08 | 0.94 |
| primary | axi_cdma | HyCov so với CRT-RandKnob | 1e-09 | 6.8e-09 | 0.95 |
| ablation | fifo | HyCov so với HyCov-RandState | 1.3e-07 | 8.8e-07 | 0.90 |
| ablation | fifo | HyCov so với HyCov-Reset | 3.3e-11 | 3.3e-10 | 1.00 |
| ablation | cache | HyCov so với HyCov-RandState | 0.00081 | 0.0041 | 0.75 |
| ablation | cache | HyCov so với HyCov-Reset | 2.7e-07 | 1.6e-06 | 0.89 |
| ablation | uart | HyCov so với HyCov-RandState | 0.14 | 0.42 | 0.61 |
| ablation | uart | HyCov so với HyCov-Reset | 1 | 1 | 0.50 |
| ablation | uart_oss | HyCov so với HyCov-RandState | 4.3e-08 | 3.9e-07 | 0.91 |
| ablation | uart_oss | HyCov so với HyCov-Reset | 4.7e-08 | 3.9e-07 | 0.91 |
| ablation | axi_cdma | HyCov so với HyCov-RandState | 0.63 | 1 | 0.54 |
| ablation | axi_cdma | HyCov so với HyCov-Reset | 0.011 | 0.046 | 0.31 |
| ts_cycles | fifo | HyCov-TS so với HyCov | 0.43 | 1 | 0.44 |
| ts_cycles | cache | HyCov-TS so với HyCov | 0.085 | 0.42 | 0.37 |
| ts_cycles | uart | HyCov-TS so với HyCov | 0.27 | 1 | 0.42 |
| ts_cycles | uart_oss | HyCov-TS so với HyCov | 0.34 | 1 | 0.57 |
| ts_cycles | axi_cdma | HyCov-TS so với HyCov | 0.37 | 1 | 0.57 |
| ts_formal | fifo | HyCov-TS so với HyCov | 0.51 | 1 | 0.45 |
| ts_formal | cache | HyCov-TS so với HyCov | 0.2 | 0.8 | 0.40 |
| ts_formal | uart | HyCov-TS so với HyCov | 0.33 | 0.98 | 0.57 |
| ts_formal | uart_oss | HyCov-TS so với HyCov | 5.9e-06 | 2.9e-05 | 0.84 |
| ts_formal | axi_cdma | HyCov-TS so với HyCov | 0.67 | 1 | 0.53 |

Lời gọi BMC (tổng 30 seed): {"fifo": {"HyCov": {"calls": 387, "sat": 331, "unsat": 0, "limit": 56, "confirmed": 331}, "HyCov-v3": {"calls": 430, "sat": 347, "unsat": 0, "limit": 83, "confirmed": 347}, "HyCov-TS": {"calls": 389, "sat": 323, "unsat": 0, "limit": 66, "confirmed": 323}, "HyCov-RandState": {"calls": 578, "sat": 278, "unsat": 0, "limit": 300, "confirmed": 278}, "HyCov-Reset": {"calls": 849, "sat": 202, "unsat": 0, "limit": 647, "confirmed": 202}}, "cache": {"HyCov": {"calls": 132, "sat": 56, "unsat": 3, "limit": 73, "confirmed": 56}, "HyCov-v3": {"calls": 127, "sat": 45, "unsat": 2, "limit": 80, "confirmed": 45}, "HyCov-TS": {"calls": 179, "sat": 53, "unsat": 3, "limit": 123, "confirmed": 53}, "HyCov-RandState": {"calls": 212, "sat": 40, "unsat": 1, "limit": 171, "confirmed": 40}, "HyCov-Reset": {"calls": 302, "sat": 20, "unsat": 0, "limit": 282, "confirmed": 20}}, "uart": {"HyCov": {"calls": 295, "sat": 40, "unsat": 97, "limit": 158, "confirmed": 40}, "HyCov-v3": {"calls": 336, "sat": 31, "unsat": 109, "limit": 196, "confirmed": 31}, "HyCov-TS": {"calls": 363, "sat": 34, "unsat": 210, "limit": 119, "confirmed": 34}, "HyCov-RandState": {"calls": 397, "sat": 23, "unsat": 170, "limit": 204, "confirmed": 23}, "HyCov-Reset": {"calls": 330, "sat": 30, "unsat": 94, "limit": 206, "confirmed": 30}}, "uart_oss": {"HyCov": {"calls": 734, "sat": 140, "unsat": 503, "limit": 91, "confirmed": 140}, "HyCov-v3": {"calls": 720, "sat": 166, "unsat": 474, "limit": 80, "confirmed": 166}, "HyCov-TS": {"calls": 614, "sat": 144, "unsat": 429, "limit": 41, "confirmed": 144}, "HyCov-RandState": {"calls": 1034, "sat": 40, "unsat": 965, "limit": 29, "confirmed": 40}, "HyCov-Reset": {"calls": 1092, "sat": 4, "unsat": 987, "limit": 101, "confirmed": 4}}, "axi_cdma": {"HyCov": {"calls": 155, "sat": 70, "unsat": 0, "limit": 85, "confirmed": 70}, "HyCov-v3": {"calls": 123, "sat": 67, "unsat": 0, "limit": 56, "confirmed": 67}, "HyCov-TS": {"calls": 135, "sat": 78, "unsat": 0, "limit": 57, "confirmed": 78}, "HyCov-RandState": {"calls": 150, "sat": 66, "unsat": 0, "limit": 84, "confirmed": 66}, "HyCov-Reset": {"calls": 103, "sat": 80, "unsat": 0, "limit": 23, "confirmed": 80}}}

Điểm hòa vốn (chu kỳ/giây): {"fifo": {"CRT-RandKnob": 1288249.551693135, "Proposed": 1122018.4543019629}, "cache": {"CRT-RandKnob": 881048.8730080146, "Proposed": 331131.12148259074}, "uart": {"CRT-RandKnob": 15667.5107010815, "Proposed": 23442.288153199228}, "uart_oss": {"CRT-RandKnob": 96605.0878989812, "Proposed": 146217.71744567182}, "axi_cdma": {"CRT-RandKnob": 543250.3314924325, "Proposed": 543250.3314924325}}
