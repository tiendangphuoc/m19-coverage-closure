# Kết quả thí nghiệm M3

### FIFO (164 bin, 3 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/10 | không đạt | không đạt | 11.9 | 9.9 | 1.3 | không bắt |
| Uniform | 3/10 | 182k | không đạt | 1.2 | 12.0 | 3.0 | 15k |
| DirectFuzz | 0/10 | không đạt | không đạt | 29.3 | 9.7 | 0.8 | không bắt |
| Proposed | 3/10 | 168k | không đạt | 1.1 | 12.0 | 3.0 | 8k |
| Abl-noDiff | 6/10 | 172k | 484k | 1.0 | 12.0 | 3.0 | 9k |
| Abl-noDeps | 9/10 | 101k | 447k | 0.1 | 12.0 | 3.0 | 12k |
| Abl-noBandit | 4/10 | 169k | không đạt | 2.0 | 12.0 | 3.0 | 12k |
| Abl-noPrefix | 5/10 | 169k | không đạt | 1.2 | 12.0 | 3.0 | 8k |

### CACHE (66 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/10 | không đạt | không đạt | 3.8 | 10.0 | 1.0 | không bắt |
| Uniform | 10/10 | 16k | 255k | 0.0 | 11.8 | 2.8 | 48k |
| DirectFuzz | 0/10 | không đạt | không đạt | 4.1 | 9.9 | 1.0 | không bắt |
| Proposed | 6/10 | 16k | 390k | 0.6 | 11.4 | 2.4 | 63k |
| Abl-noDiff | 10/10 | 19k | 210k | 0.0 | 11.9 | 2.9 | 65k |
| Abl-noDeps | 9/10 | 17k | 227k | 0.1 | 11.8 | 2.8 | 57k |
| Abl-noBandit | 8/10 | 15k | 217k | 0.3 | 11.7 | 2.7 | 23k |
| Abl-noPrefix | 10/10 | 16k | 276k | 0.0 | 11.5 | 2.5 | 75k |

### UART (65 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /4 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/10 | 95k | không đạt | 3.0 | 9.0 | 3.0 | 20k |
| Uniform | 10/10 | 141k | 294k | 0.0 | 12.0 | 4.0 | 31k |
| DirectFuzz | 2/10 | không đạt | không đạt | 3.8 | 10.5 | 3.2 | 20k |
| Proposed | 10/10 | 110k | 196k | 0.0 | 12.0 | 4.0 | 23k |
| Abl-noDiff | 10/10 | 147k | 218k | 0.0 | 12.0 | 4.0 | 39k |
| Abl-noDeps | 10/10 | 181k | 277k | 0.0 | 11.9 | 3.9 | 39k |
| Abl-noBandit | 10/10 | 147k | 329k | 0.0 | 12.0 | 4.0 | 34k |
| Abl-noPrefix | 10/10 | 150k | 349k | 0.0 | 11.9 | 3.9 | 23k |
