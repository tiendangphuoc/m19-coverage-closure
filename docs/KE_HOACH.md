# Đồ án M19 — Sinh stimulus hướng mục tiêu để đóng functional coverage

Hạn: 25/12/2026 (bắt đầu 06/12, ~19 ngày). Đây là **bản thu gọn** của lộ trình 18 tháng gốc.

## Câu hỏi nghiên cứu
Chọn mục tiêu (coverage bin còn thiếu) theo **độ khó đạt bin** và **quan hệ phụ thuộc trạng thái**, kết hợp **bandit** phân bổ ngân sách giữa các toán tử mutation/ràng buộc, có rút ngắn thời gian đóng coverage so với constrained-random, uniform target selection và phương pháp hướng mục tiêu kiểu DirectFuzz/RFUZZ không?

## Môi trường (toàn công cụ mở)
- DUT: Verilog, mô phỏng Verilator 5 (nhanh) / Icarus (kiểm tra chéo).
- Testbench: harness C++ + Python (scoreboard theo mô hình tham chiếu, coverage model định nghĩa bằng Python, cố định trước thí nghiệm) cho thí nghiệm chính; thêm môi trường SystemVerilog/UVM (`uvm/`) có scoreboard và covergroup SV, được Python điều khiển (bổ sung 07/12).
- Bin unreachable: chứng minh bằng formal (yosys-smtbmc, cover) hoặc lập luận, báo cáo riêng.

## 3 IP
1. FIFO đồng bộ có ngưỡng almost-full/empty, flush, đếm mức.
2. Cache controller (write-back, FSM miss/evict/refill, giao diện bộ nhớ có trễ).
3. IP giao tiếp UART (baud, parity, stop bit, lỗi frame/parity, FIFO RX).

## Phương pháp so sánh (cùng simulator, cùng ngân sách chu kỳ, 10 seed)
- B1: constrained-random (CRT).
- B2: uniform target selection (chọn bin thiếu ngẫu nhiên đều).
- B3: directed graybox fuzzing kiểu DirectFuzz/RFUZZ (corpus + mutation + năng lượng theo khoảng cách tới mục tiêu).
- Đề xuất: độ khó (posterior Beta) + đồ thị phụ thuộc bin (chỉ nhắm bin "biên" đã đủ tiền điều kiện) + bandit Thompson chọn toán tử.
- Ablation: bỏ độ khó / bỏ phụ thuộc / bỏ bandit.

## Đo
Thời gian (chu kỳ mô phỏng + wall-clock) đạt 90/95/100% bin reachable; bin hợp lệ còn thiếu; số lỗi cấy (held-out, có phân loại) phát hiện và time-to-bug; chi phí học/chọn stimulus.

## Mốc
| Mốc | Ngày | Nội dung |
|---|---|---|
| M0 | 06–07/12 | Harness Verilator+Python, IP1 FIFO + scoreboard + coverage; đọc DirectFuzz/RFUZZ |
| M1 | 08–10/12 | IP2 cache, IP3 UART; đóng băng coverage plan; bộ lỗi cấy ≥8/IP (giữ lại); kiểm tra bin unreachable |
| M2 | 11–14/12 | Cài 3 baseline + đề xuất; chạy thử trên FIFO |
| M3 | 15–18/12 | Thí nghiệm đầy đủ 3 IP × 4 PP × 10 seed + ablation, vẽ biểu đồ |
| M4 | 19–22/12 | Viết báo cáo |
| M5 | 23–25/12 | Slide, dự phòng |

## Cắt gọn so với đề gốc
- UVM chạy trên Verilator 5.054 (mã nguồn mở), chưa chạy trên simulator thương mại.
- IP tự viết, nhỏ, thay vì IP công nghiệp; lỗi cấy thủ công, không có lỗi thực.
- B3 là bản tái hiện rút gọn ý tưởng DirectFuzz (không dùng mã gốc FIRRTL/RFUZZ).
- Khảo sát tài liệu ở mức đủ đặt vị trí đóng góp, không survey đầy đủ.
