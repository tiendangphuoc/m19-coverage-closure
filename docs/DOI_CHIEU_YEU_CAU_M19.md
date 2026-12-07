# Đối chiếu yêu cầu M19 với những gì đã làm

Đề tài M19: Sinh stimulus hướng mục tiêu để đóng functional coverage.
Ký hiệu: ✅ đạt · ⚠️ đạt một phần · ❌ chưa làm

| # | Yêu cầu trong M19 | Trạng thái | Bằng chứng / chỗ còn thiếu |
|---|---|---|---|
| 1 | Câu hỏi nghiên cứu: sinh stimulus hướng mục tiêu có đóng coverage nhanh hơn CRT không | ✅ | Chương 1 báo cáo; `docs/KE_HOACH.md` |
| 2 | Giải thuật chọn bin mục tiêu theo độ khó và phụ thuộc trạng thái, kết hợp bandit/mutation | ✅ | `methods/strategies.py` (Thompson sampling theo độ khó, DEPS, frontier, mutation, prefix reuse) |
| 3 | Thử trên nhiều loại IP điều khiển phức tạp | ⚠️ | Có 3 loại: FIFO, cache controller, UART. Nhưng đây là IP nhỏ tự viết (khoảng 100–175 dòng Verilog), chưa phải IP công nghiệp/mã nguồn mở lớn |
| 4 | Môi trường SystemVerilog/UVM hoặc tương đương mở | ⚠️ | Dùng Python + Verilator/Icarus, coverage định nghĩa bằng Python. Có testbench SV cho ModelSim (`tb/`) nhưng mới kiểm bằng Icarus (trace trùng bit với Verilator), chưa chạy trên ModelSim thật. Không có UVM/covergroup |
| 5 | Baseline: CRT, chọn mục tiêu đều (uniform), DirectFuzz | ⚠️ | Có đủ CRT, Uniform, DirectFuzz, thêm RFUZZ. DirectFuzz là bản tái hiện rút gọn (feedback bằng functional coverage, không có hàng đợi ưu tiên như bài gốc) |
| 6 | Cùng simulator, cùng ngân sách, nhiều seed | ✅ | 20 seed đánh giá (1000–1019) tách khỏi seed tinh chỉnh (100+) |
| 7 | Đo thời gian/số chu kỳ đạt ngưỡng coverage | ✅ | `results/SUMMARY.md`, `coverage_curves.png` |
| 8 | Đo số bin còn thiếu cuối ngân sách | ✅ | `results/SUMMARY.md` |
| 9 | Đo số lỗi phân biệt phát hiện được | ⚠️ | 36 lỗi cấy (12/IP) giữ kín khi tinh chỉnh, có scoreboard. Nhưng lỗi do chính mình thiết kế nên có thể thiên vị; không có lỗi thật |
| 10 | Đo chi phí học/tính toán của giải thuật | ⚠️ | Chỉ có wall-time, chưa phân tích chi phí chi tiết |
| 11 | Coverage model cố định trước khi chạy | ✅ | Bins định nghĩa trong `duts/*/dut.py` trước thí nghiệm |
| 12 | Bin không đạt được phải chứng minh và báo cáo riêng | ✅ | 7 bin unreachable chứng minh bằng BMC + k-induction (`formal/run_formal.sh`) |
| 13 | Đánh giá lỗi tách khỏi coverage | ✅ | `core/bugeval.py` |
| 14 | Ablation từng thành phần | ⚠️ | noDeps, noBandit, noPrefix…; kết quả phần lớn không có ý nghĩa thống kê, phụ thuộc IP. Bản bỏ đồ thị phụ thuộc (noDeps) còn tốt hơn Đề xuất trên FIFO và UART (p ≈ 0,03) |
| 15 | Kiểm định thống kê | ✅ | Mann–Whitney U, Vargha–Delaney A12 (`results/STATS.md`) |
| 16 | Kiểm tra tính mới so với công bố gần nhất | ⚠️ | Mới đọc kỹ R64–R66 và vài bài liên quan, chưa khảo sát đầy đủ |
| 17 | Kết quả chính | ⚠️ | Thắng rõ CRT/RFUZZ/DirectFuzz trên cả 3 IP. So với Uniform chỉ có ý nghĩa trên cache (p=0.011); FIFO p=0.083, UART p=0.31 |

## Vì sao làm nhanh
Phạm vi đã được thu gọn: IP nhỏ nên mỗi lần mô phỏng chỉ mất vài ms, toàn bộ pipeline chạy tự động. Phần tốn thời gian thật sự còn lại là bạn kiểm tra, hiểu và chạy lại.

## Nên làm thêm trước 25/12
1. Chạy `tb/run_modelsim.do` trên ModelSim của bạn để xác nhận yêu cầu 4.
2. Hỏi GVHD: Python + Verilator/ModelSim có được tính là "môi trường tương đương mở" không, hay bắt buộc UVM.
3. Tùy chọn: thêm một IP mã nguồn mở lớn hơn, hoặc tăng số seed lên 30–50 để kiểm định so với Uniform mạnh hơn.
4. Ghi rõ các giới hạn trên trong mục "Hạn chế" của báo cáo (báo cáo hiện đã nêu phần lớn).
