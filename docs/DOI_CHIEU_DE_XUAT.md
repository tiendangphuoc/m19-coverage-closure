# Đối chiếu đề xuất của sinh viên (07/12) với bản v3

| # | Điểm trong đề xuất | Trước đó | Bản v3 (đã làm) |
|---|---|---|---|
| 1 | Verilator thường trú, nhận stimulus qua pipe, reset nhanh giữa các test | Mỗi lô một tiến trình, trao đổi qua file | `--server` trong `core/harness_main.cpp`, `sim.Server` trong `core/sim.py`. Phần mô phỏng nhanh 2–4 lần; tổng thời gian vốn đã vài phút vì Python (coverage, scoreboard) chiếm phần lớn |
| 2 | ModelSim chỉ để cross-check 1–2 seed | Có `tb/` + `crosscheck.py`, đã kiểm bằng Icarus | Không đổi. Cần bạn chạy `python tb/crosscheck.py modelsim 2` trên máy có ModelSim |
| 3 | Yosys + k-induction lọc bin unreachable, bảng riêng | Đã có (7 bin) | Không đổi |
| 4 | Đồ thị phụ thuộc trạng thái–bin | Có (DEPS), dùng để lọc cứng bin biên | Dùng để tính độ sâu d(b) và giá trị mở khóa trong điểm mục tiêu |
| 5 | Độ khó = độ sâu trên đồ thị + lịch sử near-miss | Chỉ near-miss (n_b) | n_b + phạt độ sâu 0,5^d(b) |
| 6 | Bandit UCB1 / Thompson | Thompson | Thompson (chính) + biến thể UCB1 (`Var-UCB1`) |
| 7 | Ràng buộc theo cấu trúc (tách trường điều khiển/dữ liệu) | Đã có: knob chỉnh trường điều khiển, havoc theo FIELD_MASKS | Không đổi, ghi rõ trong báo cáo |
| 8 | Reward: lớn khi bin mới, nhỏ khi tiến gần tiền điều kiện | Chỉ thưởng bin mới | Biến thể `Var-NearMiss` (η = 0,3 × tỉ lệ tiền điều kiện đạt được). Kết quả: không tốt hơn, trên seed tinh chỉnh còn chậm hơn ở FIFO, nên không đưa vào bản chính |
| 9 | Chạy nháp CRT để kiểm độ khó | Đã có | CRT không đạt 100% ở seed nào trên cả 3 IP (thiếu 10,6 / 4,2 / 3,0 bin), nên không cần tăng cross-bin |
| 10 | 9 lỗi đơn + 3 lỗi sâu/IP, tiêu chí chuỗi ≥ 3–5 chu kỳ + lan ra output | FIFO, cache 3 sâu; UART 4 sâu | UART bỏ nhãn sâu của BUG_10. Tiêu chí và chuỗi kích hoạt từng lỗi: `docs/LOI_SAU.md` |
| 11 | RFUZZ: hàng đợi FIFO, năng lượng đều | Chọn seed ngẫu nhiên đều | Hàng đợi FIFO, 20 đột biến/seed |
| 12 | DirectFuzz: hàng đợi ưu tiên, năng lượng theo khoảng cách, fallback ngẫu nhiên sau 10 lượt | Xác suất theo khoảng cách, không hàng đợi, không fallback | Đủ cả ba cơ chế |
| 13 | Ablation NoDep, NoBandit | Có, nhưng NoBandit chỉ bỏ bandit toán tử | NoDep bỏ độ sâu + giá trị mở khóa; NoBandit = chọn mục tiêu tham lam + toán tử đều. Giữ thêm noDiff, noPrefix, bản v2 |

Chạy lại toàn bộ 3 IP × 12 cấu hình × 20 seed mới (2000–2019); cấu hình v3 chốt trên seed tinh chỉnh 100–111 trước khi chạy.
Kết quả chính: xem `results/SUMMARY.md`, `results/STATS.md`.
