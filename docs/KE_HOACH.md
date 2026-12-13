# Đồ án M19 — Sinh stimulus hướng mục tiêu để đóng functional coverage

Hạn hoàn thành: **20/12/2026** (trước đây đặt 25/12). Làm đề tài M19 từ **06/12/2026**. Đây là **bản thu gọn** của lộ trình 18 tháng gốc.

_Cập nhật 08/12/2026: viết lại phần tiến độ cho đúng thực tế và lập lịch cho phần còn lại đến 20/12._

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

## Phương pháp so sánh (cùng simulator, cùng ngân sách chu kỳ)

Kế hoạch ban đầu là 10 seed; bản đã chạy dùng 20 seed đánh giá (2000–2019), 20 seed cho IP mã nguồn mở (3000–3019) và vòng xác nhận 50 seed (5000–5049), xem `results/` và `docs/KIEM_DINH_XAC_NHAN.md`.

- B1: constrained-random (CRT).
- B2: uniform target selection (chọn bin thiếu ngẫu nhiên đều).
- B3: directed graybox fuzzing kiểu DirectFuzz/RFUZZ (corpus + mutation + năng lượng theo khoảng cách tới mục tiêu).
- Đề xuất: độ khó (posterior Beta) + đồ thị phụ thuộc bin (chỉ nhắm bin "biên" đã đủ tiền điều kiện) + bandit Thompson chọn toán tử.
- Ablation: bỏ độ khó / bỏ phụ thuộc / bỏ bandit.

## Đo
Thời gian (chu kỳ mô phỏng + wall-clock) đạt 90/95/100% bin reachable; bin hợp lệ còn thiếu; số lỗi cấy (held-out, có phân loại) phát hiện và time-to-bug; chi phí học/chọn stimulus.

## Tiến độ thực tế

### Giai đoạn 20/9 đến trước 06/12: đề tài M17 (chỉ đọc tài liệu)
- Đăng ký và tìm hiểu đề tài **M17** (fuzzing giao tiếp DMA–accelerator).
- Trong giai đoạn này chỉ **đọc 3 tài liệu** của đề M17, **chưa viết code** và chưa có sản phẩm nào cho M17.
- Không có công việc nào của M19 được làm trong giai đoạn này.

### Từ 06/12: chuyển sang đề tài M19
- Ngày chuyển đề tài: **06/12/2026**. Mọi công việc M19 dưới đây bắt đầu từ ngày này.
- Cần xác nhận lại với GVHD về việc chuyển từ M17 sang M19 (xem M5).

### Các mốc đã xong (theo lịch sử commit, giờ Việt Nam)
Ngày ghi theo thời điểm commit trong repo; các mốc M0–M4 được làm dồn trong 06–08/12 chứ không trải đều như kế hoạch ban đầu.

| Mốc | Commit | Nội dung |
|---|---|---|
| M0 | 07/12 01:11 (commit đầu tiên `aa40734`) | Harness Verilator+Python, IP1 FIFO + scoreboard + coverage; đọc DirectFuzz/RFUZZ |
| M1 | 07/12 01:11 (`aa40734`) | IP2 cache, IP3 UART; đóng băng coverage plan; bộ lỗi cấy giữ lại; kiểm tra bin unreachable |
| M2 | 07/12 01:11–01:15 (`aa40734`, `41f3427`) | Cài baseline (CRT, Uniform, DirectFuzz, thêm RFUZZ) + phương pháp đề xuất |
| M3 | 07/12 01:11, chạy lại bản v3 lúc 07/12 09:38–09:47; vòng xác nhận 50 seed 08/12 09:37 | Thí nghiệm đầy đủ 3 IP + ablation, vẽ biểu đồ; bổ sung UVM (08/12 00:26–01:00), 3 IP mã nguồn mở (08/12 01:12–02:09), thư mục `sim/` (08/12 01:23–01:37) |
| M4 | 07/12 01:30 (bản đầu `f0f90c0`), sửa đến 08/12 10:04 (`996fd73`, merge PR #6 lúc 11:13) | Viết báo cáo Word + PDF theo mẫu của khoa; tài liệu hướng dẫn hiểu đồ án |

## Lịch còn lại (08/12 đến 20/12)

| Mốc | Ngày | Nội dung |
|---|---|---|
| M5 | 08–10/12 | Kéo bản `main` mới nhất (đã gồm PR #6) về máy; chạy `sim/` trên máy mình (`install.sh`, `make smoke`, `make full`) và so với `results/`; nếu trường có ModelSim/Questa thì chạy `tb/run_modelsim.do` và lưu log. Trao đổi với GVHD: xác nhận việc chuyển từ M17 sang M19, hỏi chạy UVM trên Verilator có đủ không |
| M6 | 10–11/12 | Điền bìa (họ tên, MSSV, GVHD), dán phiếu nhiệm vụ, sửa lời cảm ơn; dựng lại docx/pdf. **10/12: đã điền bìa, bỏ trang lời cảm ơn, dựng lại docx/pdf; 13/12: bỏ trang phiếu nhiệm vụ (không cần). Xong M6** |
| M7 | 11–15/12 | Đọc hiểu đồ án: `docs/HUONG_DAN_HIEU_DO_AN.md`, `methods/strategies.py`, các `duts/`, kết quả và thống kê; tự trả lời bộ câu hỏi bảo vệ |
| M8 | 16–17/12 | Làm slide bảo vệ |
| M9 | 18/12 | Thuyết trình thử, luyện vấn đáp, chỉnh slide và báo cáo theo chỗ còn vướng |
| M10 | 19–20/12 | Dự phòng; chốt và nộp bản cuối chậm nhất **20/12** |

## Cắt gọn so với đề gốc
- UVM chạy chính trên Verilator 5.054 (mã nguồn mở); đã kiểm chéo trên ModelSim SE-64 2020.4 ngày 12/12 (50 test mỗi IP, bản đúng; đóng coverage Proposed seed 2000 trên 3 IP, trùng luồng gốc; 39 biến thể đúng/lỗi cấy và % covergroup trùng Python). Chưa chạy trên Questa/VCS.
- IP tự viết, nhỏ, thay vì IP công nghiệp; lỗi cấy thủ công, không có lỗi thực.
- B3 là bản tái hiện rút gọn ý tưởng DirectFuzz (không dùng mã gốc FIRRTL/RFUZZ).
- Khảo sát tài liệu ở mức đủ đặt vị trí đóng góp, không survey đầy đủ.
