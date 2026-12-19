# Thí nghiệm cơ chế (seed 6000-6019, chốt trước ở docs/KIEM_DINH_CO_CHE.md)

| IP | Coupled-Diff | Coupled-Uniform | Proposed | Abl-noDiff |
|---|---|---|---|---|
| FIFO | 6/20, – | 11/20, 524k | 15/20, 454k | 17/20, 413k |
| CACHE | 19/20, 199k | 20/20, 242k | 16/20, 182k | 19/20, 214k |
| UART | 19/20, 283k | 19/20, 285k | 20/20, 235k | 20/20, 318k |
| FIFO_OSS | 20/20, 9k | 20/20, 8k | 20/20, 8k | 20/20, 9k |
| CACHE_OSS | 19/20, 137k | 19/20, 100k | 19/20, 156k | 19/20, 103k |
| UART_OSS | 17/20, 1077k | 18/20, 902k | 20/20, 1346k | 20/20, 1067k |

Ô: số seed đạt 100% / 20, trung vị chu kỳ tới 100% (– nếu quá nửa không đạt).

| Họ | IP | A so với B | p | p_Holm | A12 = P(A nhanh hơn) |
|---|---|---|---|---|---|
| primary | FIFO | Coupled-Diff so với Coupled-Uniform | 0.0913 | 0.548 | 0.36 |
| coupled_vs_v3 | FIFO | Coupled-Diff so với Proposed | 0.00592 | 0.0355 | 0.26 |
| v3_vs_noDiff | FIFO | Proposed so với Abl-noDiff | 0.55 | 1 | 0.44 |
| primary | CACHE | Coupled-Diff so với Coupled-Uniform | 0.86 | 1 | 0.52 |
| coupled_vs_v3 | CACHE | Coupled-Diff so với Proposed | 0.44 | 1 | 0.43 |
| v3_vs_noDiff | CACHE | Proposed so với Abl-noDiff | 0.86 | 1 | 0.52 |
| primary | UART | Coupled-Diff so với Coupled-Uniform | 0.914 | 1 | 0.51 |
| coupled_vs_v3 | UART | Coupled-Diff so với Proposed | 0.337 | 1 | 0.41 |
| v3_vs_noDiff | UART | Proposed so với Abl-noDiff | 0.081 | 0.486 | 0.66 |
| primary | FIFO_OSS | Coupled-Diff so với Coupled-Uniform | 0.534 | 1 | 0.44 |
| coupled_vs_v3 | FIFO_OSS | Coupled-Diff so với Proposed | 0.715 | 1 | 0.47 |
| v3_vs_noDiff | FIFO_OSS | Proposed so với Abl-noDiff | 0.588 | 1 | 0.55 |
| primary | CACHE_OSS | Coupled-Diff so với Coupled-Uniform | 0.402 | 1 | 0.42 |
| coupled_vs_v3 | CACHE_OSS | Coupled-Diff so với Proposed | 0.829 | 1 | 0.52 |
| v3_vs_noDiff | CACHE_OSS | Proposed so với Abl-noDiff | 0.234 | 1 | 0.39 |
| primary | UART_OSS | Coupled-Diff so với Coupled-Uniform | 0.285 | 1 | 0.40 |
| coupled_vs_v3 | UART_OSS | Coupled-Diff so với Proposed | 0.425 | 1 | 0.57 |
| v3_vs_noDiff | UART_OSS | Proposed so với Abl-noDiff | 0.457 | 1 | 0.43 |
