# Phân tích bin đuôi (chạy lại 50 seed 5000-5049, trùng confirm50 ở mọi lần chạy)

## FIFO (ngân sách 600,000)

| Bin | Tiền điều kiện | Proposed | Abl-noDiff | Uniform-v3 | CRT-RandKnob | Còn chưa phủ khi chạm (Đề xuất) | Chờ sau tiền điều kiện (Đề xuất) |
|---|---|---|---|---|---|---|---|
| af_rise_cfg_22 | af_cfg_22 | 156k (48/50) | 140k (47/50) | 168k (47/50) | 156k (49/50) | 7.0 | 145k |
| af_rise_cfg_21 | af_cfg_21 | 113k (50/50) | 160k (49/50) | 124k (49/50) | 133k (47/50) | 7.0 | 106k |
| af_rise_cfg_23 | af_cfg_23 | 125k (49/50) | 130k (50/50) | 140k (49/50) | 164k (44/50) | 7.0 | 115k |
| af_rise_cfg_19 | af_cfg_19 | 114k (50/50) | 123k (50/50) | 134k (47/50) | 132k (48/50) | 9.0 | 100k |
| af_rise_cfg_17 | af_cfg_17 | 144k (49/50) | 102k (48/50) | 100k (48/50) | 107k (47/50) | 6.0 | 140k |

Số bin chưa phủ (trung vị) ở 10% / 25% ngân sách: Proposed 15 / 6; Abl-noDiff 15 / 7; Uniform-v3 16 / 7; CRT-RandKnob 14 / 6

## CACHE (ngân sách 600,000)

| Bin | Tiền điều kiện | Proposed | Abl-noDiff | Uniform-v3 | CRT-RandKnob | Còn chưa phủ khi chạm (Đề xuất) | Chờ sau tiền điều kiện (Đề xuất) |
|---|---|---|---|---|---|---|---|
| flush_dirty_16 | all_dirty, flush_dirty_8-15 | 169k (40/50) | 128k (42/50) | 214k (42/50) | 467k (28/50) | 0.0 | 46k |
| all_dirty | all_valid | 48k (48/50) | 48k (49/50) | 102k (47/50) | 51k (50/50) | 2.0 | 46k |
| flush_and_inv | – | 48k (50/50) | 33k (50/50) | 24k (50/50) | 62k (50/50) | 2.0 | 48k |
| flush_dirty_8-15 | flush_dirty_4-7 | 14k (50/50) | 12k (50/50) | 14k (50/50) | 14k (50/50) | 4.0 | 8k |
| wb_gap_8+ | wb_gap_4-7 | 8k (50/50) | 10k (50/50) | 8k (50/50) | 8k (50/50) | 6.0 | 0k |

Số bin chưa phủ (trung vị) ở 10% / 25% ngân sách: Proposed 2 / 1; Abl-noDiff 2 / 1; Uniform-v3 2 / 1; CRT-RandKnob 2 / 1

