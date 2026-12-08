# Kiểm định xác nhận 50 seed (chốt trước khi chạy)

File này được commit **trước** khi chạy bất kỳ seed nào trong dải 5000–5049. Mục đích: trả lời câu hỏi cốt lõi
của M19 bằng một phép so sánh chính được khai báo trước, thay vì chọn p đẹp sau khi đã xem nhiều vòng kết quả.

## Câu hỏi

Trên cùng bộ máy v3 (cùng bộ toán tử, thống kê knob, cắt tiền tố), chọn mục tiêu theo độ khó và đồ thị phụ thuộc
kết hợp bandit (Proposed) có đóng coverage nhanh hơn chọn mục tiêu ngẫu nhiên đều, không bandit (Uniform-v3) không?

## Thiết lập (không đổi gì so với bản v3 đã chốt)

- Seed: 5000–5049 (50 seed), chưa dùng ở bất kỳ vòng nào (đã dùng: 0–9, 100–119, 1000–1019, 2000–2019, 3000–3019).
- IP: fifo, cache, uart (600k chu kỳ); fifo_oss, cache_oss (600k); uart_oss (3M). Ngân sách như các vòng trước.
- Phương pháp: Proposed, Uniform-v3, Abl-noDiff, Uniform, CRT, CRT-RandKnob.
- Không tinh chỉnh tham số nào của phương pháp. CRT-RandKnob được thêm sau khi chấm thử báo cáo, chỉ là baseline,
  không có tham số.

## Phép so sánh chính (primary)

- Đại lượng: số chu kỳ tới 100% bin reachable; lần chạy không đạt được gán ngân sách + 1.
- Kiểm định: Mann–Whitney U hai phía, Proposed so với Uniform-v3, trên từng IP (6 phép).
- Hiệu chỉnh: Holm–Bonferroni trên 6 phép này, α = 0,05.
- Hiệu ứng: Vargha–Delaney A12 = P(Proposed nhanh hơn).
- Kết luận "Proposed tốt hơn Uniform-v3" chỉ được phát biểu cho IP nào có p sau Holm < 0,05 **và** A12 > 0,5.

## Phép so sánh phụ (secondary, chỉ mô tả, hiệu chỉnh Holm trong từng họ)

1. Proposed so với Abl-noDiff (đóng góp riêng của điểm độ khó), 6 phép.
2. Proposed so với CRT-RandKnob và CRT, 12 phép.
3. Proposed so với Uniform (baseline cũ trên bộ máy v2), 6 phép.

Kết quả ghi vào `results/confirm50/` và `results/confirm50/STATS.md`, sinh bằng `core/stats_confirm.py`.
