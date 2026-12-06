# Kết quả thí nghiệm M3

### FIFO (164 bin, 3 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 10.6 | 9.6 | 1.0 | không bắt |
| Uniform | 8/20 | 187k | không đạt | 1.4 | 11.9 | 3.0 | 9k |
| DirectFuzz | 0/20 | không đạt | không đạt | 28.4 | 10.1 | 1.1 | không bắt |
| Proposed | 13/20 | 141k | 484k | 0.8 | 12.0 | 3.0 | 13k |
| Abl-noDiff | 9/20 | 133k | không đạt | 0.8 | 11.9 | 3.0 | 14k |
| Abl-noDeps | 16/20 | 112k | 479k | 0.2 | 12.0 | 3.0 | 11k |
| Abl-noBandit | 11/20 | 178k | 573k | 0.9 | 12.0 | 3.0 | 13k |
| Abl-noPrefix | 8/20 | 172k | không đạt | 1.1 | 11.9 | 2.9 | 13k |
| RFUZZ | 0/20 | không đạt | không đạt | 29.2 | 9.8 | 0.9 | không bắt |

### CACHE (66 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /3 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | không đạt | không đạt | 4.1 | 10.0 | 1.0 | không bắt |
| Uniform | 17/20 | 18k | 244k | 0.2 | 11.7 | 2.7 | 55k |
| DirectFuzz | 0/20 | không đạt | không đạt | 3.9 | 9.9 | 1.0 | không bắt |
| Proposed | 19/20 | 18k | 144k | 0.1 | 11.6 | 2.6 | 60k |
| Abl-noDiff | 18/20 | 20k | 243k | 0.1 | 11.7 | 2.7 | 53k |
| Abl-noDeps | 15/20 | 16k | 222k | 0.2 | 11.6 | 2.6 | 40k |
| Abl-noBandit | 19/20 | 18k | 183k | 0.1 | 11.6 | 2.6 | 59k |
| Abl-noPrefix | 18/20 | 18k | 203k | 0.1 | 11.5 | 2.6 | 72k |
| RFUZZ | 0/20 | không đạt | không đạt | 3.6 | 10.1 | 1.1 | không bắt |

### UART (65 bin, 2 unreachable đã chứng minh; ngân sách 600,000 chu kỳ)

| Phương pháp | Đạt 100% (seed) | Chu kỳ tới 95% (trung vị) | Chu kỳ tới 100% (trung vị) | Bin còn thiếu (TB) | Lỗi bắt được /12 | Lỗi sâu /4 | Chu kỳ tới lỗi sâu (trung vị) |
|---|---|---|---|---|---|---|---|
| CRT | 0/20 | 73k | không đạt | 3.0 | 9.0 | 3.0 | 25k |
| Uniform | 16/20 | 176k | 334k | 0.2 | 11.9 | 3.9 | 24k |
| DirectFuzz | 1/20 | không đạt | không đạt | 4.8 | 10.4 | 3.1 | 25k |
| Proposed | 18/20 | 128k | 243k | 0.2 | 11.9 | 3.9 | 23k |
| Abl-noDiff | 19/20 | 126k | 221k | 0.1 | 12.0 | 4.0 | 34k |
| Abl-noDeps | 19/20 | 151k | 243k | 0.1 | 11.9 | 4.0 | 31k |
| Abl-noBandit | 19/20 | 161k | 402k | 0.1 | 11.9 | 4.0 | 28k |
| Abl-noPrefix | 17/20 | 190k | 388k | 0.3 | 11.8 | 3.9 | 23k |
| RFUZZ | 1/20 | không đạt | không đạt | 5.0 | 10.3 | 3.0 | 25k |
