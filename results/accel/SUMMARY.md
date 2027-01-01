# Kết quả FPGA kết hợp bộ giải (RTL chạy bằng Verilator, thời gian FPGA suy từ 50 MHz)

| Cách | Bộ sinh | Seed | Bin (trên 429) | Kế hoạch gốc (trên 173) | Triệu chu kỳ | Giây FPGA suy ra | Giây giải | Gọi | Tìm được | Xác nhận |
|---|---|---|---|---|---|---|---|---|---|---|
| ngẫu nhiên | tuned | 11 | 277 | 173 | 400 | 8.00 | | | | |
| ngẫu nhiên | tuned | 12 | 276 | 172 | 400 | 8.01 | | | | |
| ngẫu nhiên | tuned | 13 | 281 | 172 | 401 | 8.02 | | | | |
| ngẫu nhiên | tuned | 14 | 277 | 173 | 401 | 8.01 | | | | |
| ngẫu nhiên | tuned | 15 | 286 | 173 | 400 | 8.00 | | | | |
| ngẫu nhiên | uniform | 11 | 202 | 161 | 300 | 6.00 | | | | |
| ngẫu nhiên | uniform | 12 | 209 | 166 | 300 | 6.00 | | | | |
| full | tuned | 1 | 393 | 173 | 143.4 | 2.87 | 31.5 | 306 | 187 | 187 |
| full | tuned | 2 | 394 | 173 | 138.1 | 2.76 | 32.0 | 297 | 180 | 180 |
| full | tuned | 3 | 390 | 173 | 143.0 | 2.86 | 30.8 | 306 | 179 | 179 |
| full | tuned | 4 | 390 | 173 | 327.6 | 6.55 | 36.6 | 373 | 187 | 187 |
| nosteer | tuned | 1 | 191 | 168 | 61.4 | 1.23 | 0.0 | 1 | 1 | 1 |
| nosteer | tuned | 2 | 191 | 167 | 42.4 | 0.85 | 0.0 | 0 | 0 | 0 |
| reset | tuned | 1 | 190 | 167 | 3.4 | 0.07 | 151.1 | 16 | 0 | 0 |
| reset | tuned | 2 | 191 | 167 | 3.4 | 0.07 | 168.4 | 16 | 0 | 0 |
| steeronly | tuned | 1 | 339 | 172 | 168.0 | 3.36 | 0.0 | 0 | 0 | 0 |
| steeronly | tuned | 2 | 328 | 170 | 158.4 | 3.17 | 0.0 | 0 | 0 | 0 |
| steeronly | tuned | 3 | 364 | 173 | 343.1 | 6.86 | 0.0 | 0 | 0 | 0 |
| steeronly | tuned | 4 | 363 | 173 | 344.4 | 6.89 | 0.0 | 0 | 0 | 0 |
| wide | tuned | 1 | 314 | 172 | 49.0 | 0.98 | 26.4 | 279 | 113 | 113 |
| wide | tuned | 2 | 322 | 173 | 40.2 | 0.80 | 28.9 | 269 | 117 | 117 |
| full | uniform | 1 | 366 | 168 | 152.5 | 3.05 | 25.8 | 284 | 178 | 178 |
| full | uniform | 2 | 374 | 165 | 150.7 | 3.01 | 28.9 | 273 | 183 | 183 |
| steeronly | uniform | 1 | 225 | 157 | 81.4 | 1.63 | 0.0 | 0 | 0 | 0 |
| steeronly | uniform | 2 | 223 | 155 | 138.9 | 2.78 | 0.0 | 0 | 0 | 0 |
| steeronly | uniform | 3 | 221 | 155 | 140.2 | 2.80 | 0.0 | 0 | 0 | 0 |

Gộp 5 lần chạy ngẫu nhiên tuned: 312/429 bin, 173/173 bin gốc, 2.00 tỉ chu kỳ.

Gộp 2 lần chạy ngẫu nhiên uniform: 217/429 bin, 166/173 bin gốc, 0.60 tỉ chu kỳ.
