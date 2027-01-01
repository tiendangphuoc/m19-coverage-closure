# Chạy bản FPGA trên DE10-Standard

Cần: Quartus Prime Lite (có Cyclone V), board DE10-Standard, cáp USB-Blaster. Chưa cần Linux trên HPS.

1. Mở `accel/quartus/m19_de10.qpf` bằng Quartus, bấm **Start Compilation**.
2. Xem ba con số trong báo cáo và ghi lại: số ALM (Fitter), số khối M10K (Fitter), Fmax của `CLOCK_50` (Timing Analyzer). Cần Fmax trên 50 MHz. Nếu thấp hơn, gửi tôi đường trễ nhất.
3. Mở **Programmer**, chọn `output_files/m19_de10.sof`, nạp vào chip 5CSXFC6D6. Đèn LEDR9 nháy, LEDR1 sáng là thiết kế đang chạy. LEDR0 sáng khi đang phát test. KEY0 là reset.
4. Mở terminal ở thư mục `accel/quartus` rồi chạy:

```
quartus_stp -t m19.tcl check
quartus_stp -t m19.tcl rand 60
quartus_stp -t m19.tcl play
```

- `check` chạy 2.000 phiên và so với `expect.txt` lấy từ mô phỏng. Kết quả phải là TRÙNG KHỚP.
- `rand 60` chạy ngẫu nhiên khoảng 60 giây, in số bin và số chu kỳ mỗi giây đo thật.
- `play` nạp 24 chuỗi do bộ giải tìm được và đếm số bin chạm trên board.

Cả ba lệnh đã chạy đúng khi thay board bằng mô phỏng (`python accel/sim_top.py check`). Trên board thật thì chưa ai chạy. Chụp lại màn hình của ba lệnh là có ngay minh chứng cho buổi bảo vệ đề cương.

Muốn chạy nhiều lõi song song: tăng `LANES` trong `m19_de10.qsf`, chỉ khi báo cáo Fitter và Timing còn dư.
