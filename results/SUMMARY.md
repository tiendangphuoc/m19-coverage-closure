# Kết quả thí nghiệm M3

### FIFO (164 bin, 3 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 10.6 | 9.8 | 1.3 | không bắt |
| Uniform | 8/20 | 174k | không đạt | 1.2 | 12.0 | 3.0 | 11k |
| RFUZZ | 0/20 | không đạt | không đạt | 27.3 | 9.9 | 1.0 | không bắt |
| DirectFuzz | 0/20 | không đạt | không đạt | 24.8 | 10.3 | 1.3 | không bắt |
| Proposed | 17/20 | 109k | 408k | 0.1 | 12.0 | 3.0 | 11k |
| Var-UCB1 | 17/20 | 103k | 468k | 0.1 | 12.0 | 3.0 | 10k |
| Var-NearMiss | 14/20 | 134k | 478k | 0.4 | 12.0 | 3.0 | 11k |
| Abl-noDiff | 20/20 | 103k | 396k | 0.0 | 12.0 | 3.0 | 10k |
| Abl-noDeps | 15/20 | 131k | 411k | 0.3 | 12.0 | 3.0 | 11k |
| Abl-noBandit | 11/20 | 153k | 596k | 0.6 | 12.0 | 3.0 | 10k |
| Abl-noPrefix | 14/20 | 122k | 505k | 0.3 | 12.0 | 3.0 | 11k |
| Proposed-v2 | 12/20 | 143k | 486k | 0.7 | 12.0 | 3.0 | 10k |
| Uniform-v3 | 8/20 | 137k | không đạt | 0.7 | 12.0 | 3.0 | 11k |
| CRT-RandKnob | 14/20 | 118k | 507k | 0.3 | 12.0 | 3.0 | 10k |

### CACHE (66 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 4.2 | 10.0 | 1.0 | không bắt |
| Uniform | 18/20 | 17k | 243k | 0.1 | 11.7 | 2.6 | 43k |
| RFUZZ | 0/20 | không đạt | không đạt | 4.0 | 10.0 | 1.1 | không bắt |
| DirectFuzz | 0/20 | không đạt | không đạt | 3.6 | 10.0 | 1.0 | không bắt |
| Proposed | 18/20 | 20k | 169k | 0.1 | 11.6 | 2.6 | 49k |
| Var-UCB1 | 19/20 | 15k | 176k | 0.1 | 11.8 | 2.8 | 57k |
| Var-NearMiss | 18/20 | 20k | 203k | 0.1 | 11.7 | 2.7 | 49k |
| Abl-noDiff | 17/20 | 18k | 170k | 0.1 | 11.7 | 2.7 | 33k |
| Abl-noDeps | 18/20 | 21k | 215k | 0.1 | 11.7 | 2.6 | 61k |
| Abl-noBandit | 15/20 | 15k | 203k | 0.3 | 11.5 | 2.5 | 44k |
| Abl-noPrefix | 10/20 | 20k | không đạt | 0.5 | 11.4 | 2.5 | 51k |
| Proposed-v2 | 19/20 | 20k | 152k | 0.1 | 11.6 | 2.5 | 53k |
| Uniform-v3 | 16/20 | 16k | 266k | 0.2 | 11.7 | 2.6 | 36k |
| CRT-RandKnob | 11/20 | 17k | 481k | 0.5 | 11.4 | 2.4 | 56k |

### UART (65 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | 85k | không đạt | 3.0 | 8.9 | 1.9 | 122k |
| Uniform | 18/20 | 160k | 309k | 0.1 | 11.9 | 2.9 | 38k |
| RFUZZ | 0/20 | không đạt | không đạt | 4.4 | 10.5 | 2.1 | 74k |
| DirectFuzz | 0/20 | không đạt | không đạt | 4.0 | 10.4 | 2.1 | 48k |
| Proposed | 20/20 | 125k | 270k | 0.0 | 11.8 | 2.9 | 36k |
| Var-UCB1 | 19/20 | 108k | 291k | 0.1 | 11.8 | 2.9 | 25k |
| Var-NearMiss | 20/20 | 145k | 253k | 0.0 | 11.9 | 2.9 | 36k |
| Abl-noDiff | 19/20 | 149k | 245k | 0.1 | 12.0 | 3.0 | 39k |
| Abl-noDeps | 19/20 | 139k | 259k | 0.1 | 11.8 | 2.9 | 35k |
| Abl-noBandit | 20/20 | 137k | 281k | 0.0 | 11.9 | 2.9 | 50k |
| Abl-noPrefix | 20/20 | 143k | 248k | 0.0 | 11.9 | 3.0 | 36k |
| Proposed-v2 | 19/20 | 143k | 317k | 0.1 | 11.9 | 3.0 | 40k |
| Uniform-v3 | 19/20 | 170k | 351k | 0.1 | 12.0 | 3.0 | 55k |
| CRT-RandKnob | 20/20 | 134k | 212k | 0.0 | 11.7 | 2.7 | 25k |

### UART_OSS (64 bin, 1 unreachable đã chứng minh; ngân sách 3,000,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 17.4 | 6.9 | 0.9 | không bắt |
| Uniform | 18/20 | 373k | 958k | 0.1 | 10.1 | 2.3 | 103k |
| RFUZZ | 0/20 | không đạt | không đạt | 21.1 | 5.8 | 1.0 | không bắt |
| DirectFuzz | 0/20 | không đạt | không đạt | 20.3 | 5.6 | 1.0 | không bắt |
| Proposed | 19/20 | 357k | 966k | 0.1 | 10.5 | 2.4 | 135k |
| Abl-noDiff | 18/20 | 284k | 941k | 0.1 | 9.9 | 2.2 | 133k |
| Abl-noDeps | 20/20 | 355k | 1001k | 0.0 | 10.6 | 2.4 | 90k |
| Abl-noBandit | 16/20 | 486k | 1531k | 0.2 | 10.6 | 2.5 | 53k |
| Abl-noPrefix | 18/20 | 382k | 1349k | 0.1 | 11.1 | 2.7 | 143k |
| Uniform-v3 | 18/20 | 442k | 1500k | 0.1 | 10.8 | 2.5 | 105k |
| CRT-RandKnob | 20/20 | 300k | 895k | 0.0 | 10.6 | 2.2 | 74k |

### FIFO_OSS (60 bin, 4 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 4.0 | 8.1 | 2.0 | 26k |
| Uniform | 20/20 | 4k | 7k | 0.0 | 10.2 | 1.8 | 14k |
| RFUZZ | 0/20 | 23k | không đạt | 1.3 | 9.9 | 2.0 | 21k |
| DirectFuzz | 0/20 | 22k | không đạt | 1.2 | 9.8 | 2.0 | 19k |
| Proposed | 20/20 | 4k | 8k | 0.0 | 10.2 | 1.8 | 12k |
| Abl-noDiff | 20/20 | 4k | 8k | 0.0 | 10.2 | 1.9 | 15k |
| Abl-noDeps | 20/20 | 4k | 7k | 0.0 | 10.2 | 1.8 | 11k |
| Abl-noBandit | 20/20 | 6k | 10k | 0.0 | 10.4 | 1.9 | 20k |
| Abl-noPrefix | 20/20 | 4k | 8k | 0.0 | 10.2 | 1.8 | 12k |
| Uniform-v3 | 20/20 | 5k | 8k | 0.0 | 10.3 | 1.8 | 14k |
| CRT-RandKnob | 20/20 | 4k | 7k | 0.0 | 10.4 | 1.8 | 13k |

### CACHE_OSS (45 bin, 2 unreachable theo đặc tả, formal chỉ giới hạn độ sâu; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 4.5 | 10.0 | 3.0 | 2k |
| Uniform | 20/20 | 49k | 113k | 0.0 | 11.2 | 2.7 | 22k |
| RFUZZ | 0/20 | 276k | không đạt | 2.6 | 10.9 | 3.0 | 2k |
| DirectFuzz | 0/20 | 364k | không đạt | 2.6 | 10.9 | 3.0 | 2k |
| Proposed | 18/20 | 69k | 113k | 0.1 | 11.0 | 2.7 | 13k |
| Abl-noDiff | 20/20 | 63k | 122k | 0.0 | 11.3 | 2.7 | 17k |
| Abl-noDeps | 20/20 | 42k | 124k | 0.0 | 11.2 | 2.7 | 21k |
| Abl-noBandit | 19/20 | 55k | 108k | 0.1 | 11.2 | 2.9 | 13k |
| Abl-noPrefix | 18/20 | 85k | 203k | 0.2 | 11.4 | 2.8 | 13k |
| Uniform-v3 | 20/20 | 64k | 115k | 0.0 | 11.6 | 2.9 | 13k |
| CRT-RandKnob | 20/20 | 40k | 182k | 0.0 | 11.3 | 2.8 | 14k |
