# Đối chiếu yêu cầu M19 với những gì đã làm

Đề tài M19: Sinh stimulus hướng mục tiêu để đóng functional coverage.
Ký hiệu: ✅ đạt · ⚠️ đạt một phần · ❌ chưa làm

| # | Yêu cầu trong M19 | Trạng thái | Bằng chứng / chỗ còn thiếu |
|---|---|---|---|
| 1 | Câu hỏi nghiên cứu: sinh stimulus hướng mục tiêu có đóng coverage nhanh hơn CRT không | ✅ | Chương 1 báo cáo; `docs/KE_HOACH.md` |
| 2 | Giải thuật chọn bin mục tiêu theo độ khó và phụ thuộc trạng thái, kết hợp bandit/mutation | ✅ | `methods/strategies.py` (Thompson sampling theo độ khó, DEPS, frontier, mutation, prefix reuse) |
| 3 | Thử trên nhiều loại IP điều khiển phức tạp | ⚠️ | 6 IP thuộc 3 loại: 3 IP tự viết (100–175 dòng) và 3 IP mã nguồn mở (verilog-uart, axis_fifo, icache Ibex; 420–1.860 dòng). Vẫn là IP nhỏ so với IP công nghiệp |
| 4 | Môi trường SystemVerilog/UVM hoặc tương đương mở | ✅ (UVM chạy trên Verilator) | Có môi trường UVM `uvm/` (agent, scoreboard SV, covergroup SV cho 3 IP), thuật toán Python điều khiển stimulus vào UVM. Đã chạy thật trên Verilator 5.054 + UVM 2020-3.1: trùng Python trên 3 IP, bản đúng + 36 bản lỗi; phương pháp đề xuất đóng 100% coverage qua UVM. Đã chạy lại trên ModelSim SE-64 2020.4 (12/12/2026, 50 test mỗi IP, bản đúng: scoreboard, bin coverage và trace trùng Python/Verilator); và phương pháp đề xuất (seed 2000, ngân sách 600.000 chu kỳ) điều khiển UVM trên ModelSim đóng 100% bin reachable trên cả 3 IP, đường coverage trùng hệt luồng Verilator cùng seed; và kiểm chéo lỗi cấy trên ModelSim (`make uvm-msim-bugs`, 30 test, 3 IP × (bản đúng + 12 lỗi) = 39 biến thể): trace, scoreboard và danh sách bin đều trùng Python/Verilator ở cả 39 biến thể, và % covergroup SV bằng giá trị tính từ bin Python ở bản đúng. Chưa chạy trên Questa/VCS; thí nghiệm 20 seed chính vẫn chạy trên luồng Python + Verilator (nhanh hơn) |
| 5 | Baseline: CRT, chọn mục tiêu đều (uniform), DirectFuzz | ✅ (có giới hạn) | CRT knob cố định, **CRT knob ngẫu nhiên** (thêm sau chấm thử, baseline CRT mạnh), Uniform v2, **Uniform v3 = baseline chính** (cùng bộ máy, chỉ khác chọn mục tiêu và bandit), bản **rút gọn** của RFUZZ và DirectFuzz (phản hồi functional coverage, không dùng mã gốc, không đại diện công cụ gốc) |
| 6 | Cùng simulator, cùng ngân sách, nhiều seed | ✅ | 20 seed 2000–2019 (IP tự viết), 20 seed 3000–3019 (IP mở), **50 seed xác nhận 5000–5049 cho cả 6 IP, thiết kế chốt trước trong `docs/KIEM_DINH_XAC_NHAN.md`**; seed tinh chỉnh 100–119 tách riêng |
| 7 | Đo thời gian/số chu kỳ đạt ngưỡng coverage | ✅ | `results/SUMMARY.md`, `coverage_curves.png` |
| 8 | Đo số bin còn thiếu cuối ngân sách | ✅ | `results/SUMMARY.md` |
| 9 | Đo số lỗi phân biệt phát hiện được | ⚠️ | 36 lỗi cấy (12/IP) giữ kín khi tinh chỉnh, có scoreboard. Nhưng lỗi do chính mình thiết kế nên có thể thiên vị; không có lỗi thật |
| 10 | Đo chi phí học/tính toán của giải thuật | ⚠️ | Chỉ có wall-time, chưa phân tích chi phí chi tiết |
| 11 | Coverage model cố định trước khi chạy | ✅ | Bins định nghĩa trong `duts/*/dut.py` trước thí nghiệm |
| 12 | Bin không đạt được phải chứng minh và báo cáo riêng | ⚠️ | 12/14 bin unreachable chứng minh hình thức (k-induction, PDR); 2 bin của cache_oss chỉ dựa trên đặc tả |
| 13 | Đánh giá lỗi tách khỏi coverage | ✅ | `core/bugeval.py` |
| 14 | Ablation từng thành phần | ⚠️ | noDiff, noDeps, noBandit, noPrefix + 2 biến thể (UCB1, near-miss) + bản v2 + Uniform-v3 (bổ sung sau). Bandit toán tử (FIFO, p=0,016) và cắt tiền tố (cache, p=0,024) có đóng góp; chọn mục tiêu theo độ khó và đồ thị phụ thuộc chưa cho thấy đóng góp riêng (noDiff ngang Đề xuất) |
| 15 | Kiểm định thống kê | ✅ | Mann–Whitney U, A12, Holm trong từng họ so sánh (`results/STATS.md`, `results/confirm50/STATS.md`) |
| 16 | Kiểm tra tính mới so với công bố gần nhất | ⚠️ | Đã bổ sung tổng quan CDG dùng học máy (Ioannides & Eder 2012, Bennett & Eder 2025, Gal et al. 2020, Hughes et al. 2019, LLM4DV, HyPFuzz). Bandit cho chọn ràng buộc đã có tiền lệ; chưa phải khảo sát hệ thống |
| 17 | Kết quả chính | ⚠️ | Vòng xác nhận 50 seed: so với Uniform v3 chỉ tốt hơn có ý nghĩa trên FIFO (Holm 0,012); so với CRT knob ngẫu nhiên tốt hơn trên FIFO, cache, **kém hơn trên UART_OSS**, ngang trên UART, FIFO_OSS, CACHE_OSS; so với "Bỏ độ khó" ngang trên cả 6 IP. Giả thuyết cốt lõi (chọn mục tiêu theo độ khó/phụ thuộc) **không được xác nhận**; bandit toán tử và cắt tiền tố có đóng góp |

## Vì sao làm nhanh
Phạm vi đã được thu gọn: IP nhỏ nên mỗi lần mô phỏng chỉ mất vài ms, toàn bộ pipeline chạy tự động. Phần tốn thời gian thật sự còn lại là bạn kiểm tra, hiểu và chạy lại.

## Nên làm thêm trước 20/12
1. Dán phiếu nhiệm vụ có chữ ký vào trang 2 của báo cáo (trang đã chừa sẵn). Bìa (họ tên, MSSV, GVHD) đã điền và trang lời cảm ơn đã bỏ ngày 10/12.
2. ~~Chạy `uvm/` trên ModelSim~~: đã chạy 12/12 trên ModelSim SE-64 2020.4 (`make uvm-msim-all`, 3 IP PASS). Còn có thể chạy thêm `make tb-all` (testbench SV thường) và các bản lỗi cấy (`make uvm-msim IP=.. BUG=BUG_n`).
3. Hỏi GVHD: chạy UVM trên Verilator (mã nguồn mở) có đủ không.
4. Chuẩn bị trả lời khi bảo vệ: vì sao kết quả âm (độ khó/phụ thuộc không giúp) vẫn là đóng góp; vì sao CRT knob ngẫu nhiên là baseline đúng; vì sao phải chốt trước vòng 50 seed.
