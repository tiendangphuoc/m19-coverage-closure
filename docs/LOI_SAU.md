# Tiêu chí và danh sách lỗi sâu (3 lỗi / IP)

Mỗi IP có 12 lỗi cấy: 9 lỗi đơn (sai cờ, sai giải mã, sai điều kiện biên, lộ ra sau 1–2 chu kỳ ở trạng thái
bình thường) và 3 lỗi sâu. Một lỗi được xếp là **sâu** khi thỏa cả hai tiêu chí:

1. **Chuỗi kích hoạt dài**: chỉ kích hoạt sau một chuỗi kích thích ≥ 3–5 chu kỳ liên tiếp ở trạng thái góc
   (hoặc phải tích lũy trạng thái qua nhiều giao dịch rồi mới gặp điều kiện góc).
2. **Lan truyền ra ngõ ra**: sai lệch đi tới ngõ ra quan sát được để scoreboard (mô hình tham chiếu) phát hiện.
   Kiểm chứng thực nghiệm: mỗi lỗi sâu đều bị scoreboard bắt ở ít nhất một lần chạy (xem results/*.json).

| IP | Lỗi | Chuỗi kích hoạt (theo RTL) | Đường lan truyền tới ngõ ra |
|---|---|---|---|
| FIFO | BUG_9 ngưỡng almost-full tối đa | cfg_af = 31 được giữ trong khi đẩy ròng ≥ 31 phần tử (≥ 31 chu kỳ push) | cờ almost_full bật sớm một mức |
| FIFO | BUG_10 push+pop dài khi đầy | FIFO đầy, rồi ≥ 8 chu kỳ **liên tiếp** push và pop cùng lúc | ghi sai ô kế tiếp, dout sai ở lần đọc sau |
| FIFO | BUG_12 ngưỡng almost-empty cao | cfg_ae ≥ 28 và mức đầy đúng bằng cfg_ae (≥ 28 chu kỳ push ròng) | cờ almost_empty sai |
| Cache | BUG_9 watchdog ack | đang write-back line dirty và bộ nhớ không ack ≥ 8 chu kỳ **liên tiếp** (backpressure) | bỏ qua một word khi ghi về bộ nhớ, đọc lại sau khi line bị thay sai dữ liệu |
| Cache | BUG_10 flush khi mọi line dirty | cả 16 line đều valid và dirty (≥ 16 lần ghi miss, mỗi lần ≥ 5 chu kỳ refill) rồi flush | line cuối không được ghi về, đọc lại địa chỉ đó sai |
| Cache | BUG_12 forwarding sau refill | miss → refill 4 word (≥ 5 chu kỳ) → ngay chu kỳ kế tiếp đọc hit word 3 | rdata trả word cũ |
| UART | BUG_9 stop bit thứ 2 | cấu hình 2 stop bit, nhận trọn một khung (≥ 10 bit × chu kỳ baud) với stop bit thứ 2 = 0 | cờ ferr không bật |
| UART | BUG_11 cấu hình trong cửa sổ start | RX bắt cạnh xuống, trong nửa bit start (≥ 1 chu kỳ, cửa sổ D/2) ghi cấu hình | cấu hình bị đổi giữa khung, dữ liệu nhận sai và cfg_err không bật |
| UART | BUG_12 xóa cờ trùng lỗi mới | nhận trọn một khung lỗi framing, clr_err rơi đúng chu kỳ lấy mẫu stop bit | ferr bị giữ thay vì bị xóa |

Thay đổi so với bản trước: UART BUG_10 (start bit ngắn khi truyền liên tiếp ở baud cao nhất) bị **bỏ nhãn sâu**,
vì điều kiện kích hoạt chỉ là "có 2 byte trong TX FIFO ở div = 2", là kiểu lưu lượng phổ biến nhất chứ không phải
trạng thái góc (CRT bắt được ở 20/20 seed).

Lưu ý trung thực: FIFO BUG_12 và UART BUG_9, BUG_12 thỏa tiêu chí về chuỗi kích hoạt nhưng CRT vẫn bắt được ở hầu
hết seed vì CRT với knob mặc định thường xuyên đi qua các chuỗi đó. "Sâu" theo tiêu chí cấu trúc không đồng nghĩa
với khó tìm bằng ngẫu nhiên; báo cáo trình bày cả số seed phát hiện của từng phương pháp.
