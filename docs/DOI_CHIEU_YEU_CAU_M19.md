# Đối chiếu yêu cầu M19 với những gì đã làm

Đề tài M19: Sinh stimulus hướng mục tiêu để đóng functional coverage.
Ký hiệu: ✅ đạt · ⚠️ đạt một phần · ❌ chưa làm

| # | Yêu cầu trong M19 | Trạng thái | Bằng chứng / chỗ còn thiếu |
|---|---|---|---|
| 1 | Câu hỏi nghiên cứu: sinh stimulus hướng mục tiêu có đóng coverage nhanh hơn CRT không | ✅ | Chương 1 báo cáo; `docs/KE_HOACH.md` |
| 2 | Giải thuật chọn bin mục tiêu theo độ khó và phụ thuộc trạng thái, kết hợp bandit/mutation | ✅ | `methods/strategies.py` (Thompson sampling theo độ khó, DEPS, frontier, mutation, prefix reuse) |
| 3 | Thử trên nhiều loại IP điều khiển phức tạp | ⚠️ | Có 3 loại: FIFO, cache controller, UART. Nhưng đây là IP nhỏ tự viết (khoảng 100–175 dòng Verilog), chưa phải IP công nghiệp/mã nguồn mở lớn |
| 4 | Môi trường SystemVerilog/UVM hoặc tương đương mở | ✅ (UVM chạy trên Verilator) | Có môi trường UVM `uvm/` (agent, scoreboard SV, covergroup SV cho 3 IP), thuật toán Python điều khiển stimulus vào UVM. Đã chạy thật trên Verilator 5.054 + UVM 2020-3.1: trùng Python trên 3 IP, bản đúng + 36 bản lỗi; phương pháp đề xuất đóng 100% coverage qua UVM. Chưa chạy trên Questa/VCS; thí nghiệm 20 seed chính vẫn chạy trên luồng Python + Verilator (nhanh hơn) |
| 5 | Baseline: CRT, chọn mục tiêu đều (uniform), DirectFuzz | ⚠️ | Có đủ CRT, Uniform, DirectFuzz, thêm RFUZZ. Bản v3: RFUZZ có hàng đợi FIFO + năng lượng đều; DirectFuzz có hàng đợi ưu tiên, năng lượng theo khoảng cách, fallback ngẫu nhiên sau 10 lượt. Vẫn là bản chuyển thể (phản hồi functional coverage, không dùng mã gốc) |
| 6 | Cùng simulator, cùng ngân sách, nhiều seed | ✅ | 20 seed đánh giá mới (2000–2019) tách khỏi seed tinh chỉnh (100–119); hai vòng trước (0–9, 1000–1019) đã thành seed đã xem và được ghi rõ trong báo cáo |
| 7 | Đo thời gian/số chu kỳ đạt ngưỡng coverage | ✅ | `results/SUMMARY.md`, `coverage_curves.png` |
| 8 | Đo số bin còn thiếu cuối ngân sách | ✅ | `results/SUMMARY.md` |
| 9 | Đo số lỗi phân biệt phát hiện được | ⚠️ | 36 lỗi cấy (12/IP) giữ kín khi tinh chỉnh, có scoreboard. Nhưng lỗi do chính mình thiết kế nên có thể thiên vị; không có lỗi thật |
| 10 | Đo chi phí học/tính toán của giải thuật | ⚠️ | Chỉ có wall-time, chưa phân tích chi phí chi tiết |
| 11 | Coverage model cố định trước khi chạy | ✅ | Bins định nghĩa trong `duts/*/dut.py` trước thí nghiệm |
| 12 | Bin không đạt được phải chứng minh và báo cáo riêng | ✅ | 7 bin unreachable chứng minh bằng BMC + k-induction (`formal/run_formal.sh`) |
| 13 | Đánh giá lỗi tách khỏi coverage | ✅ | `core/bugeval.py` |
| 14 | Ablation từng thành phần | ⚠️ | noDiff, noDeps, noBandit, noPrefix + 2 biến thể (UCB1, near-miss) + bản v2 + Uniform-v3 (bổ sung sau). Bandit toán tử (FIFO, p=0,016) và cắt tiền tố (cache, p=0,024) có đóng góp; chọn mục tiêu theo độ khó và đồ thị phụ thuộc chưa cho thấy đóng góp riêng (noDiff ngang Đề xuất) |
| 15 | Kiểm định thống kê | ✅ | Mann–Whitney U, Vargha–Delaney A12 (`results/STATS.md`) |
| 16 | Kiểm tra tính mới so với công bố gần nhất | ⚠️ | Mới đọc kỹ R64–R66 và vài bài liên quan, chưa khảo sát đầy đủ |
| 17 | Kết quả chính | ⚠️ | Thắng rõ CRT/RFUZZ/DirectFuzz trên cả 3 IP (p<10⁻⁶). So với Uniform có ý nghĩa trên FIFO (p=0,0015; Holm 0,0044); cache p=0,15, UART p=0,16. Uniform cũ chạy trên bộ máy v2; so với Uniform-v3 (bổ sung sau): FIFO p=0,002, UART p=0,021 |

## Vì sao làm nhanh
Phạm vi đã được thu gọn: IP nhỏ nên mỗi lần mô phỏng chỉ mất vài ms, toàn bộ pipeline chạy tự động. Phần tốn thời gian thật sự còn lại là bạn kiểm tra, hiểu và chạy lại.

## Nên làm thêm trước 25/12
1. Nếu trường có Questa: biên dịch `uvm/` trên Questa (lệnh ở `uvm/README.md`) để có thêm một simulator thương mại.
2. Hỏi GVHD: chạy UVM trên Verilator (mã nguồn mở) có đủ không, hay cần chạy trên Questa.
3. Tùy chọn: thêm một IP mã nguồn mở lớn hơn, hoặc tăng số seed lên 30–50 để kiểm định so với Uniform mạnh hơn.
4. Ghi rõ các giới hạn trên trong mục "Hạn chế" của báo cáo (báo cáo hiện đã nêu phần lớn).
