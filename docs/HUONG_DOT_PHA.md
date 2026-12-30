# Chọn hướng đột phá cho đề cương luận văn

Ngày 31/12/2026. Bản này để chọn hướng. Đề cương HyCov 25 trang vẫn giữ nguyên làm phương án dự phòng.

## 1. Khuyến nghị

Chọn **hướng A: tìm điểm mù của môi trường kiểm chứng**. Câu hỏi của nó dễ hiểu với mọi phản biện: *coverage đã 100% thì còn lỗi nào bộ kiểm chứng này không thể thấy, và phải sửa gì để thấy?*

Hướng này vẫn nằm trong đề tài M19. File đề tài của Thầy có ghi: "coverage tăng không tự động chứng minh tìm lỗi tốt hơn". Đồ án 2 và HyCov trở thành phần nền, không phải bỏ đi.

## 2. Bằng chứng đã có cho hướng A

Tôi lấy một lỗi thật trong lịch sử của AXI DMA mã nguồn mở (tác giả sửa ngày 17/02/2021, commit 0afd441: bộ đếm số lệnh đang chờ bị trừ nhầm), đưa lại vào IP rồi chạy bộ kiểm chứng đang dùng trong đề cương, 4 seed:

| Seed | Số chu kỳ | Số test | Test có trạng thái sai, testbench gốc | Test thấy lỗi, testbench gốc | Test thấy lỗi, testbench đã nới |
|---|---|---|---|---|---|
| 21 | 2.021.000 | 720 | 337 (47%) | **0** | 33 |
| 22 | 339.500 | 140 | 52 (37%) | **0** | 6 |
| 23 | 1.005.500 | 340 | 138 (41%) | **0** | 9 |
| 24 | 2.543.500 | 880 | 368 (42%) | **0** | 35 |

- Với testbench hiện tại, coverage đạt 71/71 bin. Lỗi làm sai trạng thái bên trong ở 37% đến 47% số test, nhưng **không test nào thấy gì ở output**.
- Nguyên nhân nằm ở testbench: nó chỉ cho tối đa 7 đáp ứng ghi chờ, còn theo mã nguồn, bộ đếm sai chỉ gây hậu quả khi số đáp ứng chờ vượt bộ đệm sâu 32.
- Chỉ nới giới hạn đó, không sửa IP, thì lỗi lộ ra ở cả 4 seed.

**Giới hạn của bằng chứng:** mới một lỗi thật trên một IP, việc so sánh dựa vào bản đã sửa, và chỗ cần nới do tôi tìm bằng tay. Luận văn phải tự động hóa đúng bước này, và bước đó chưa được chứng minh.

## 3. Các hướng đã xét

| | A. Tìm điểm mù của môi trường kiểm chứng | B. FPGA kết hợp bộ giải | C. Săn lỗi DMA (gần M17) | HyCov (dự phòng) |
|---|---|---|---|---|
| Ý chính | Tìm lỗi giả lập đã làm sai bên trong mà không lộ ra, giải thích vì sao, đề xuất chỗ cần sửa trong testbench và coverage plan | DE10 chạy hàng chục triệu chu kỳ mỗi giây, bộ giải lo phần hiếm | Coverage theo giao dịch đang chờ, sinh nghẽn và chen lệnh hợp lệ | Ghép mô phỏng và BMC để đủ coverage nhanh |
| Đã có người làm | Certitude (thương mại) và MCY đo chất lượng testbench bằng lỗi giả lập; Mohan 12/2026 sinh bin theo lỗi giả lập nhưng cho không gian cấu hình | TurboFuzz 2025, HWFuzz 2025 fuzz vi xử lý trên FPGA | Nhiều fuzzer phần cứng; file của Thầy ghi chỉ chuyển fuzzer CPU sang DMA là chưa đủ mới | Từ năm 2000; Gradus 12/2026 rất gần |
| Phần có thể mới | Tự chỉ ra *ràng buộc nào của testbench* che lỗi, dùng formal làm bằng chứng, kiểm trên lỗi thật | Ghép FPGA với BMC cho functional coverage | Coverage giao dịch cho DMA | Chọn điểm xuất phát, điều phối |
| Rủi ro | Vừa đến cao: bước tự chẩn đoán chưa làm | Vừa: các IP hiện tại quá nhỏ, chạy ngẫu nhiên trên FPGA là đủ, nên phải có IP lớn | Vừa đến cao: cần accelerator thứ hai | Thấp, đã có số |
| Tận dụng Đồ án 2 | Nhiều: IP, coverage, lỗi cấy, BMC | Vừa | Vừa | Nhiều |
| Output trong một tuần | Có: thêm lỗi thật và bản chẩn đoán đơn giản | Có, nếu bro build và nạp được bằng Quartus | Khó | Đã xong |

## 4. So với các đề tài DV Thầy gửi

| Đề tài | Tính mới | Rủi ro | Tận dụng Đồ án 2 | Output trong một tuần |
|---|---|---|---|---|
| M17 Fuzzing DMA–accelerator | Khá, nhưng nhiều nhóm mạnh đang làm fuzzing | Vừa đến cao, cần ít nhất hai IP độc lập | Vừa, đã có AXI DMA | Khó |
| M18 Kiểm chứng luồng thông tin | Khá, thiên về bảo mật | Cao, cần chứng minh hình thức nhiều | Ít | Khó |
| **M19 Đóng functional coverage** | HyCov: vừa. Hướng A: khá | HyCov: thấp. Hướng A: vừa đến cao | Nhiều nhất | HyCov đã có. Hướng A có kết quả đầu |
| M20 Kiểm chứng CDC | Vừa, công cụ thương mại đã mạnh | Vừa | Ít | Có thể có bản nhỏ |

Cột tính mới và rủi ro là đánh giá của tôi sau khảo sát nhanh, chưa phải khảo sát hệ thống.

## 5. Những gì đã thử mà không có lợi

Tôi cũng thử dùng bộ giải để *ép* lỗi lộ ra, và không cách nào tốt hơn chạy ngẫu nhiên:

- Lỗi giả lập đơn giản: sau khi coverage đủ, chạy ngẫu nhiên thêm cũng không bắt thêm được lỗi nào, và bộ giải cũng vậy (FIFO, UART_OSS, một seed).
- Lỗi giả lập kích hoạt hiếm: bộ giải không tìm được chuỗi nào trong 207 lần gọi trên hai IP; nhiều cặp trạng thái có vẻ không thể xảy ra.
- Coverage theo cặp bin: ba seed trên UART_OSS, bắt lỗi ngang ngẫu nhiên và phủ được ít cặp hơn.
- Với lỗi thật ở trên, bộ giải gieo từ chỗ đã lệch cũng không nhanh hơn ngẫu nhiên (ba seed).

Vì vậy hướng A không hứa "bắt lỗi nhanh hơn". Nó hứa chỉ ra chỗ mà chạy bao lâu cũng không thấy.

## 6. Nếu chọn hướng A

**Cam kết trong đề cương:** (1) công cụ phân loại lỗi giả lập thành bị bắt, sai ngầm, chưa bị kích hoạt; (2) với lỗi sai ngầm, dùng formal phân biệt "không bao giờ gây hại" với "bị testbench che", và chỉ ra ràng buộc cần nới; (3) đánh giá trên lỗi thật từ lịch sử các IP mã nguồn mở, so với việc chỉ chạy thêm test ngẫu nhiên.

**Phần mở rộng, không cam kết:** chạy trên DE10, và mô hình ngôn ngữ viết giúp bin mới.

**Việc trong tuần tới:** thêm 3 đến 5 lỗi thật, làm bản chẩn đoán đơn giản, rồi viết lại đề cương. Nếu bản chẩn đoán không chạy được trên ít nhất hai lỗi, quay về HyCov.

## 7. File của trường nói gì về đề cương

File 16 trang này hướng dẫn trình bày luận văn và luận án, **không có mẫu đề cương**. Đề cương chỉ được nhắc một lần, ở phần thứ tự các trang: "Toàn bộ nội dung luận văn (thực hiện theo đề cương đã bảo vệ)". Vì vậy chỉ nên cam kết phần chắc làm được.

Phần áp dụng cho luận văn thạc sĩ: Times New Roman 13, giãn dòng 1,5, lề trên và dưới 3 cm, trái 3,5 cm, phải 2 cm, số trang ở giữa phía trên, tối đa 100 trang không kể phụ lục, trích dẫn kiểu IEEE. Đề cương hiện tại theo định dạng Đồ án 2 nên khác về lề và giãn dòng; bản viết lại sẽ theo quy định này. Bro nên hỏi Khoa hoặc Phòng Đào tạo Sau đại học xin mẫu đề cương riêng.

## Nguồn

- Mohan, arXiv 2612.14358. Gradus, arXiv 2612.03410. TurboFuzz, arXiv 2509.10400. HWFuzz, RISC-V Summit Europe 2025.
- MCY: https://github.com/YosysHQ/mcy. Đánh giá môi trường kiểm chứng bằng lỗi giả lập: "Who's Watching the Watchmen?", DVCon.
- Lỗi thật: https://github.com/alexforencich/verilog-axi, commit 0afd441. Chạy lại: `python expose/real_bug.py orig 21`.
- File đề tài ICSLab 2026 và file hướng dẫn trình bày luận văn bro gửi.
