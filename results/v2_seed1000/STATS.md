# Kiểm định thống kê: thời gian tới 100% coverage reachable
Không đạt trong ngân sách được tính là = ngân sách + 1 (xếp hạng cuối). Mann-Whitney U hai phía; A12 = P(Đề xuất nhanh hơn) (Vargha-Delaney, >0.71 là hiệu ứng lớn).

| IP | So với | p-value | A12 |
|---|---|---|---|
| FIFO | CRT | 2.57e-05 | 0.82 |
| FIFO | Uniform | 0.0833 | 0.65 |
| FIFO | RFUZZ | 2.57e-05 | 0.82 |
| FIFO | DirectFuzz | 2.57e-05 | 0.82 |
| FIFO | Abl-noDiff | 0.269 | 0.60 |
| FIFO | Abl-noDeps | 0.0342 | 0.30 |
| FIFO | Abl-noBandit | 0.539 | 0.56 |
| FIFO | Abl-noPrefix | 0.193 | 0.61 |
| CACHE | CRT | 2.99e-08 | 0.97 |
| CACHE | Uniform | 0.0114 | 0.73 |
| CACHE | RFUZZ | 2.99e-08 | 0.97 |
| CACHE | DirectFuzz | 2.99e-08 | 0.97 |
| CACHE | Abl-noDiff | 0.00555 | 0.76 |
| CACHE | Abl-noDeps | 0.291 | 0.60 |
| CACHE | Abl-noBandit | 0.176 | 0.63 |
| CACHE | Abl-noPrefix | 0.245 | 0.61 |
| UART | CRT | 1.05e-07 | 0.95 |
| UART | Uniform | 0.31 | 0.59 |
| UART | RFUZZ | 4.54e-07 | 0.93 |
| UART | DirectFuzz | 1.3e-06 | 0.92 |
| UART | Abl-noDiff | 0.31 | 0.41 |
| UART | Abl-noDeps | 0.0315 | 0.30 |
| UART | Abl-noBandit | 0.239 | 0.61 |
| UART | Abl-noPrefix | 0.107 | 0.65 |
