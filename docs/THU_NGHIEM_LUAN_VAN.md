# Thử nghiệm sơ bộ cho proposal Luận văn: HyCov (chốt trước khi chạy)

File này và mã `hybrid/` được commit **trước** khi chạy bất kỳ seed nào trong dải 7000–7029.

## Câu hỏi
Khi mô phỏng ngẫu nhiên không còn tăng coverage, giao bin còn thiếu cho bộ giải SAT (BMC), xuất phát từ một trạng thái RTL đã đạt
được trong mô phỏng, có đóng coverage với ít chu kỳ mô phỏng hơn phương pháp của Đồ án 2 không?

## Phương pháp
| Tên | Bộ sinh nền | Trạng thái xuất phát của BMC | Lịch (K, δ) |
|---|---|---|---|
| CRT-RandKnob, Uniform-v3, Proposed | nguyên bản Đồ án 2 | không dùng BMC | – |
| HyCov (chính) | CRT-RandKnob | tổ tiên đã phủ gần nhất trên đồ thị phụ thuộc | bảng cố định theo số lần thất bại |
| HyCov-v3 | Abl-noDiff của Đồ án 2 | như HyCov | như HyCov |
| HyCov-RandState | CRT-RandKnob | một bin đã phủ bất kỳ (bỏ đồ thị) | như HyCov |
| HyCov-Reset | CRT-RandKnob | trạng thái reset (bỏ gieo) | như HyCov |
| HyCov-TS | CRT-RandKnob | như HyCov | Thompson sampling trên 12 nhánh |

Tham số (STALL = 10.000 chu kỳ, MAXT = 8, LEVELS, BACK, lô 5 test) đã chỉnh trên seed 100–107 và không đổi nữa.
Các phương pháp Đồ án 2 giữ lô 20 test. Bin đã có chứng minh unreachable ở Đồ án 2 không được đưa cho bộ giải.
Mọi chuỗi input do bộ giải sinh đều mô phỏng lại; coverage chỉ tính bằng `dut.coverage()`. Chu kỳ mô phỏng lại để đọc trạng thái có tính vào ngân sách.

## IP, seed, ngân sách
fifo, cache, uart, axi_cdma: 600.000 chu kỳ; uart_oss: 3.000.000. 30 seed 7000–7029.
axi_cdma là IP mới (AXI DMA mã nguồn mở, 798 dòng), chưa có scoreboard và lỗi cấy. fifo_oss không chọn vì mọi phương pháp đã đóng ở
khoảng 10 nghìn chu kỳ; cache_oss chưa làm vì cần chuyển SystemVerilog qua sv2v.

## So sánh chính
Chu kỳ tới 100% bin reachable (không đạt = ngân sách + 1); HyCov so với Proposed và với CRT-RandKnob trên 5 IP: 10 phép Mann–Whitney hai
phía, Holm, α = 0,05, kèm A12. Trên seed thử, UART tự viết chưa thấy cải thiện; dự đoán là không khác biệt.

## So sánh phụ
1. HyCov so với HyCov-RandState và HyCov-Reset (đóng góp của đồ thị phụ thuộc và của việc gieo trạng thái), Holm trên 10 phép.
2. HyCov-TS so với HyCov: thời gian giải và chu kỳ (mô tả, Holm trên 5 phép mỗi đại lượng).
3. Thời gian thật tới 100%, gồm cả thời gian giải. IP nhỏ mô phỏng rất nhanh nên HyCov có thể chậm hơn về thời gian thật; báo cáo cả hai.
4. Số lỗi cấy bắt được bằng các test đã chạy tới lúc đóng coverage (seed 7000–7019, 4 IP có lỗi cấy).

---
# Bổ sung sau khi chạy (không sửa phần trên)
- Kết quả: `results/hybrid/STATS.md`, `bugs_summary.json`. Dự đoán "không khác biệt trên UART" đã sai: HyCov nhanh hơn khoảng 1,4 lần.
- Lỗi cấy: chạy lại 240 lần với `hybrid/bugs.py`, `t100` phải trùng lần chạy gốc.
- **Thăm dò, không chốt trước:** `hybrid/bugs_extra.py` với `HYTAIL=512` (test chạy tiếp 512 chu kỳ sau khi chạm bin thay vì 32),
  thêm vào sau khi thấy HyCov bắt ít lỗi hơn trên CACHE. Dùng lại seed 7000–7019 nên chỉ là gợi ý; cần kiểm lại trên seed mới.
- Chạy lại: `python hybrid/exp.py results/hybrid 7000 30 3 fifo,axi_cdma,cache,uart,uart_oss`, `python hybrid/stats.py`,
  `python docs/proposal/make_figs.py`, `node docs/proposal/build_proposal.js <out.docx>`.
