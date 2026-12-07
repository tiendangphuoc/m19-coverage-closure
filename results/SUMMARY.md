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
