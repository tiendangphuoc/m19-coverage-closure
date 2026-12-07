# Kiểm định thống kê: thời gian tới 100% coverage reachable
Không đạt trong ngân sách được tính là = ngân sách + 1 (xếp hạng cuối). Mann-Whitney U hai phía; A12 = P(Đề xuất nhanh hơn) (Vargha-Delaney, >0.71 là hiệu ứng lớn).

| IP | So với | p-value | A12 |
|---|---|---|---|
| FIFO | CRT | 3.51e-07 | 0.93 |
| FIFO | Uniform | 0.00146 | 0.79 |
| FIFO | RFUZZ | 3.51e-07 | 0.93 |
| FIFO | DirectFuzz | 3.51e-07 | 0.93 |
| FIFO | Var-UCB1 | 0.203 | 0.62 |
| FIFO | Var-NearMiss | 0.259 | 0.60 |
| FIFO | Abl-noDiff | 0.507 | 0.44 |
| FIFO | Abl-noDeps | 0.587 | 0.55 |
| FIFO | Abl-noBandit | 0.0158 | 0.72 |
| FIFO | Abl-noPrefix | 0.0518 | 0.68 |
| FIFO | Proposed-v2 | 0.0876 | 0.66 |
| FIFO | Uniform-v3 | 0.00213 | 0.78 |
| CACHE | CRT | 1.05e-07 | 0.95 |
| CACHE | Uniform | 0.148 | 0.64 |
| CACHE | RFUZZ | 1.05e-07 | 0.95 |
| CACHE | DirectFuzz | 1.05e-07 | 0.95 |
| CACHE | Var-UCB1 | 0.882 | 0.48 |
| CACHE | Var-NearMiss | 0.279 | 0.60 |
| CACHE | Abl-noDiff | 0.655 | 0.54 |
| CACHE | Abl-noDeps | 0.273 | 0.60 |
| CACHE | Abl-noBandit | 0.542 | 0.56 |
| CACHE | Abl-noPrefix | 0.0237 | 0.71 |
| CACHE | Proposed-v2 | 0.882 | 0.48 |
| CACHE | Uniform-v3 | 0.155 | 0.63 |
| UART | CRT | 8.01e-09 | 1.00 |
| UART | Uniform | 0.156 | 0.63 |
| UART | RFUZZ | 8.01e-09 | 1.00 |
| UART | DirectFuzz | 8.01e-09 | 1.00 |
| UART | Var-UCB1 | 0.715 | 0.54 |
| UART | Var-NearMiss | 0.797 | 0.53 |
| UART | Abl-noDiff | 0.598 | 0.45 |
| UART | Abl-noDeps | 0.86 | 0.48 |
| UART | Abl-noBandit | 0.598 | 0.55 |
| UART | Abl-noPrefix | 0.473 | 0.43 |
| UART | Proposed-v2 | 0.473 | 0.57 |
| UART | Uniform-v3 | 0.0207 | 0.71 |
