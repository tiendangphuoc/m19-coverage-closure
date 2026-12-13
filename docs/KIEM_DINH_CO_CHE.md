# Thí nghiệm cơ chế: chọn mục tiêu có tác dụng khi mục tiêu thật sự điều khiển việc sinh test không? (chốt trước khi chạy)

File này được commit **trước** khi chạy bất kỳ seed nào trong dải 6000–6019. Đây là thí nghiệm **bổ sung sau khi chấm
thử báo cáo**, không thuộc thiết kế chốt trong docs/KIEM_DINH_XAC_NHAN.md, nên kết quả được báo cáo là phân tích
thăm dò có khai báo trước, không thay kết luận của vòng xác nhận 50 seed.

## Lý do

Đọc lại mã bản v3 (`core/runner.py`: `P3 = dict(frontier=False, depth_w=0.5, mix=1.0)`; `methods/strategies.py`):
với `mix = 1.0`, cả `knobs_for(b)` lẫn `seed_for(b)` luôn lấy **bin hiếm nhất đã phủ** làm nguồn khi mục tiêu b chưa
được phủ. Mục tiêu b do `pick_target()` chọn luôn là bin chưa phủ (`hits[b] = 0`), nên b **không ảnh hưởng tới nội dung
test được sinh**: ràng buộc học được và tiền tố đều không phụ thuộc b. Mục tiêu chỉ còn ảnh hưởng tới sổ sách
(`tries`, `opp`) và tới dòng số ngẫu nhiên. Vì vậy, ở bản v3 đã đánh giá, điểm độ khó và đồ thị phụ thuộc không thể
tạo ra khác biệt về phân phối kết quả so với chọn mục tiêu đều ("Bỏ độ khó"); kết quả ngang nhau ở vòng 50 seed là hệ
quả của cấu hình, chưa phải phép thử của giả thuyết "chọn mục tiêu theo độ khó giúp đóng coverage nhanh hơn".
Giá trị `mix = 1.0` được chọn trên seed tinh chỉnh 100–111 (`core/tune_v3.py`), tức là chính quá trình tinh chỉnh đã
"tắt" đường đi từ mục tiêu tới test.

## Câu hỏi

Khi mục tiêu **thật sự** điều khiển việc sinh test (`mix = 0`: ràng buộc và tiền tố lấy từ tổ tiên đã phủ của mục tiêu
trên đồ thị phụ thuộc), chọn mục tiêu theo độ khó và đồ thị phụ thuộc có đóng coverage nhanh hơn chọn mục tiêu đều không?

## Thiết lập

- Seed: 6000–6019 (20 seed), chưa dùng ở bất kỳ vòng nào.
- IP và ngân sách như vòng xác nhận: fifo, cache, uart, fifo_oss, cache_oss (600k chu kỳ); uart_oss (3M).
- Phương pháp (không tinh chỉnh tham số nào):
  - `Coupled-Diff`: Targeted(frontier=False, depth_w=0.5, mix=0.0), chọn mục tiêu theo độ khó, bandit toán tử.
  - `Coupled-Uniform`: như trên nhưng chọn mục tiêu đều (target="uniform"), vẫn bandit toán tử.
  - `Proposed` (v3, mix=1.0) và `Abl-noDiff` (v3) chạy lại trên cùng seed để đối chiếu.
- Chỉ đo coverage (không chạy lại 12 lỗi cấy) để thí nghiệm ngắn.

## Phép so sánh chính

- Đại lượng: chu kỳ tới 100% bin reachable; không đạt = ngân sách + 1.
- Mann–Whitney U hai phía, `Coupled-Diff` so với `Coupled-Uniform`, từng IP (6 phép), Holm–Bonferroni, α = 0,05;
  A12 = P(Coupled-Diff nhanh hơn).
- Chỉ phát biểu "chọn mục tiêu theo độ khó có tác dụng" cho IP có p_Holm < 0,05 và A12 > 0,5.

## Phép so sánh phụ (mô tả, Holm trong từng họ)

1. `Coupled-Diff` so với `Proposed`: gắn mục tiêu vào việc sinh test có lợi hay hại so với bản v3.
2. `Proposed` so với `Abl-noDiff` (dự đoán từ phân tích mã: không khác biệt).

Kết quả ghi vào `results/mechanism/`, sinh bằng `core/exp_mechanism.py`.
