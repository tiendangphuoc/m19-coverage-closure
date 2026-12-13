# Kiểm định xác nhận 50 seed (5000–5049)

Thiết kế chốt trước trong docs/KIEM_DINH_XAC_NHAN.md. Thời gian tới 100% bin reachable; không đạt = ngân sách + 1.
Mann–Whitney U hai phía; A12 = P(Đề xuất nhanh hơn); p_Holm hiệu chỉnh trong từng họ so sánh.

## FIFO (ngân sách 600,000, 161 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 43/50 | 410k | 0.14 | 12.0 | 3.0 |
| Uniform-v3 | 33/50 | 540k | 0.42 | 12.0 | 3.0 |
| Abl-noDiff | 41/50 | 414k | 0.22 | 12.0 | 3.0 |
| Uniform | 24/50 | – | 0.84 | 12.0 | 3.0 |
| CRT-RandKnob | 31/50 | 549k | 0.42 | 12.0 | 3.0 |
| CRT | 0/50 | – | 10.84 | 9.76 | 1.2 |

## CACHE (ngân sách 600,000, 64 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 40/50 | 206k | 0.24 | 11.56 | 2.56 |
| Uniform-v3 | 42/50 | 214k | 0.2 | 11.66 | 2.66 |
| Abl-noDiff | 42/50 | 155k | 0.18 | 11.58 | 2.64 |
| Uniform | 46/50 | 224k | 0.08 | 11.6 | 2.6 |
| CRT-RandKnob | 28/50 | 467k | 0.44 | 11.48 | 2.48 |
| CRT | 0/50 | – | 3.88 | 10.0 | 1.0 |

## UART (ngân sách 600,000, 63 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 50/50 | 234k | 0.0 | 11.9 | 2.9 |
| Uniform-v3 | 49/50 | 280k | 0.02 | 11.9 | 2.9 |
| Abl-noDiff | 50/50 | 224k | 0.0 | 11.88 | 2.88 |
| Uniform | 48/50 | 299k | 0.06 | 11.98 | 2.98 |
| CRT-RandKnob | 50/50 | 232k | 0.0 | 11.9 | 2.9 |
| CRT | 0/50 | – | 3.0 | 9.0 | 2.0 |

## UART_OSS (ngân sách 3,000,000, 63 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 47/50 | 1178k | 0.06 | 10.66 | 2.44 |
| Uniform-v3 | 45/50 | 1378k | 0.14 | 10.42 | 2.44 |
| Abl-noDiff | 48/50 | 1020k | 0.04 | 10.68 | 2.48 |
| Uniform | 42/50 | 1361k | 0.18 | 10.48 | 2.48 |
| CRT-RandKnob | 50/50 | 867k | 0.0 | 10.54 | 2.32 |
| CRT | 0/50 | – | 17.74 | 6.9 | 0.9 |

## FIFO_OSS (ngân sách 600,000, 56 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 50/50 | 8k | 0.0 | 10.14 | 1.7 |
| Uniform-v3 | 50/50 | 11k | 0.0 | 10.24 | 1.72 |
| Abl-noDiff | 50/50 | 9k | 0.0 | 10.32 | 1.82 |
| Uniform | 50/50 | 10k | 0.0 | 10.16 | 1.74 |
| CRT-RandKnob | 50/50 | 10k | 0.0 | 10.12 | 1.78 |
| CRT | 0/50 | – | 4.0 | 8.0 | 2.0 |

## CACHE_OSS (ngân sách 600,000, 43 bin reachable)

| Phương pháp | Đạt 100% | Trung vị tới 100% | Bin thiếu (TB) | Lỗi bắt /12 | Lỗi sâu /3 |
|---|---|---|---|---|---|
| Proposed | 48/50 | 126k | 0.08 | 11.34 | 2.84 |
| Uniform-v3 | 45/50 | 135k | 0.16 | 11.0 | 2.7 |
| Abl-noDiff | 47/50 | 127k | 0.06 | 11.42 | 2.84 |
| Uniform | 50/50 | 139k | 0.0 | 11.26 | 2.78 |
| CRT-RandKnob | 50/50 | 127k | 0.0 | 11.14 | 2.8 |
| CRT | 0/50 | – | 4.38 | 10.0 | 3.0 |

## Kiểm định

| Họ | IP | Đề xuất so với | p | p_Holm | A12 |
|---|---|---|---|---|---|
| primary | FIFO | Uniform-v3 | 0.00192 | 0.0115 | 0.68 |
| noDiff | FIFO | Abl-noDiff | 0.629 | 1 | 0.47 |
| crt | FIFO | CRT-RandKnob | 0.00668 | 0.0334 | 0.66 |
| crt | FIFO | CRT | 2.29e-16 | 1.83e-15 | 0.93 |
| uniform_v2 | FIFO | Uniform | 4.62e-06 | 2.77e-05 | 0.76 |
| primary | CACHE | Uniform-v3 | 0.753 | 1 | 0.52 |
| noDiff | CACHE | Abl-noDiff | 0.621 | 1 | 0.47 |
| crt | CACHE | CRT-RandKnob | 0.000395 | 0.00237 | 0.70 |
| crt | CACHE | CRT | 7.16e-15 | 5.01e-14 | 0.90 |
| uniform_v2 | CACHE | Uniform | 0.909 | 1 | 0.51 |
| primary | UART | Uniform-v3 | 0.0115 | 0.0576 | 0.65 |
| noDiff | UART | Abl-noDiff | 0.647 | 1 | 0.47 |
| crt | UART | CRT-RandKnob | 0.78 | 1 | 0.48 |
| crt | UART | CRT | 3.31e-20 | 3.96e-19 | 1.00 |
| uniform_v2 | UART | Uniform | 0.0137 | 0.0686 | 0.64 |
| primary | UART_OSS | Uniform-v3 | 0.207 | 0.621 | 0.57 |
| noDiff | UART_OSS | Abl-noDiff | 0.484 | 1 | 0.46 |
| crt | UART_OSS | CRT-RandKnob | 0.00837 | 0.0335 | 0.35 |
| crt | UART_OSS | CRT | 1.69e-18 | 1.52e-17 | 0.97 |
| uniform_v2 | UART_OSS | Uniform | 0.251 | 0.752 | 0.57 |
| primary | FIFO_OSS | Uniform-v3 | 0.0441 | 0.176 | 0.62 |
| noDiff | FIFO_OSS | Abl-noDiff | 0.418 | 1 | 0.55 |
| crt | FIFO_OSS | CRT-RandKnob | 0.0841 | 0.252 | 0.60 |
| crt | FIFO_OSS | CRT | 3.3e-20 | 3.96e-19 | 1.00 |
| uniform_v2 | FIFO_OSS | Uniform | 0.0952 | 0.381 | 0.60 |
| primary | CACHE_OSS | Uniform-v3 | 0.615 | 1 | 0.53 |
| noDiff | CACHE_OSS | Abl-noDiff | 0.508 | 1 | 0.54 |
| crt | CACHE_OSS | CRT-RandKnob | 0.877 | 1 | 0.49 |
| crt | CACHE_OSS | CRT | 4.67e-19 | 4.67e-18 | 0.98 |
| uniform_v2 | CACHE_OSS | Uniform | 0.997 | 1 | 0.50 |

## Bổ sung sau khi chấm thử (không chốt trước): Bỏ độ khó so với Uniform v3 (chỉ khác bandit toán tử)

A12 = P(Bỏ độ khó nhanh hơn); Holm trên 6 IP.

| IP | p | p_Holm | A12 |
|---|---|---|---|
| FIFO | 0.00171 | 0.0102 | 0.68 |
| CACHE | 0.262 | 0.77 | 0.57 |
| UART | 0.00335 | 0.0168 | 0.67 |
| UART_OSS | 0.0317 | 0.127 | 0.62 |
| FIFO_OSS | 0.257 | 0.77 | 0.57 |
| CACHE_OSS | 0.901 | 0.901 | 0.49 |
