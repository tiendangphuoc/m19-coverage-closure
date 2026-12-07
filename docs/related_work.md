# Chương 2 (nháp): Các nghiên cứu liên quan

## 2.1 RFUZZ: fuzzing RTL có hướng coverage (R65)

Laeufer, Koenig, Kim, Bachrach và Sen (UC Berkeley) giới thiệu RFUZZ tại ICCAD 2018 [R65]. Đây là một trong những
công trình đầu tiên áp dụng coverage-guided fuzzing kiểu AFL cho RTL:

- **Đầu vào** là chuỗi bit, nối các chân input của DUT theo từng chu kỳ. Không có cấu trúc giao dịch.
- **Phản hồi** là *mux control coverage*: mỗi tín hiệu select của bộ mux 2:1 là một điểm phủ, phủ khi select nhận cả 0 và 1
  trong cùng một test. Metric này tự động, không cần người viết coverage plan.
- **Mutation** theo AFL: lật bit, số học 8/16/32 bit, giá trị "thú vị", rồi havoc (xóa, nhân bản, ghi đè khối).
- **Meta-reset** đưa mọi thanh ghi về 0 trước mỗi test để chạy tất định. Bộ nhớ được thay bằng bản thưa để reset nhanh.
- Mô phỏng có thể tăng tốc trên **FPGA** (nhanh hơn Verilator 4,9 đến 212 lần tùy thiết kế).
- **Mã nguồn** (https://github.com/ekiwi/rfuzz, giấy phép BSD-3): thiết kế ở dạng FIRRTL được chèn điểm đo rồi biên dịch bằng
  Verilator thành một "fuzz server"; bộ fuzzer `kfuzz` kiểu AFL viết bằng Rust, không phụ thuộc thiết kế, trao đổi với server
  qua bộ nhớ dùng chung. Fuzzer có giai đoạn mutation tất định và giai đoạn không tất định. Luồng FPGA chỉ còn ở nhánh `iccad18`.
- Đánh giá trên I2C, SPI, FFT, các lõi Sodor RISC-V và Rocket Chip. Kết quả: fuzzing có phản hồi coverage vượt random testing.

**Quan hệ với đồ án:** RFUZZ là baseline coverage-guided. Đồ án cài lại *ý tưởng* RFUZZ (corpus, chọn seed đều,
các toán tử mutation mức bit và trường input), nhưng dùng **functional coverage do người dùng định nghĩa** làm phản hồi,
thay cho mux toggle coverage, để so sánh cùng metric với các phương pháp khác. Không dùng mã gốc (FIRRTL/Chisel) và không tăng tốc FPGA.
Bản tái hiện chỉ có 5 toán tử mutation ngẫu nhiên (lật bit, ghi đè khối, nhân bản khối, xóa khối, ghép hai test), không có
giai đoạn mutation tất định của AFL, và corpus được khởi tạo bằng 20 test constrained-random. Vì vậy kết quả của nó không đại
diện cho công cụ RFUZZ gốc.

## 2.2 DirectFuzz: fuzzing graybox có hướng mục tiêu (R64)

Canakci, Delshadtehrani, Eris, Taylor, Egele và Joshi (Boston University, University of Washington) công bố
DirectFuzz tại DAC 2021 [R64]. DirectFuzz xây trên RFUZZ và thêm tính "có hướng" (directed), theo tinh thần AFLGo:

- **Mục tiêu** là một *module instance* do kỹ sư chọn, hoặc chọn tự động từ phần RTL vừa thay đổi (git diff).
  Điểm phủ mục tiêu là các mux select bên trong instance đó.
- **Khoảng cách** được tính trên đồ thị kết nối instance (cha-con, anh em). Khoảng cách của một input là trung bình
  khoảng cách của các mux nó phủ.
- **Năng lượng (power schedule):** input càng gần mục tiêu càng được nhiều lần mutation, nội suy tuyến tính giữa ngưỡng
  min và max. Input phủ được mux mục tiêu vào **hàng đợi ưu tiên**. Sau 10 input liên tiếp không tăng coverage mục tiêu,
  thuật toán xen một input ngẫu nhiên để thoát cực trị địa phương.
- Đánh giá 12 instance trên 8 thiết kế (UART, SPI, PWM, FFT, I2C, Sodor 1/3/5 tầng). Kết quả: phủ mục tiêu nhanh hơn RFUZZ
  trung bình 2,23 lần, tối đa 17,5 lần (UART Tx).

**Quan hệ với đồ án:** DirectFuzz là baseline "phương pháp hướng mục tiêu tái hiện được" mà đề M19 yêu cầu. Bản tái hiện
rút gọn trong đồ án:

- giữ corpus, toán tử mutation kiểu RFUZZ và năng lượng theo khoảng cách có annealing;
- thay đồ thị instance bằng **đồ thị phụ thuộc giữa các coverage bin**, vì mục tiêu ở đây là bin chức năng chứ không phải module;
- **chưa cài** hàng đợi ưu tiên và cơ chế xen input ngẫu nhiên sau 10 lần không tiến triển.

Báo cáo phải nêu rõ các điểm khác này. Ở cùng ngân sách 600k chu kỳ, cả RFUZZ lẫn DirectFuzz (bản tái hiện) đều không
đóng được functional coverage trên cả 3 IP: chỉ 1/20 seed đạt 100% trên UART, 0/20 trên FIFO và cache. Nguyên nhân chính
là mutation mức bit trên chân input phá cấu trúc giao dịch. Ví dụ, trong khối bị ghi đè ngẫu nhiên, bit `flush` hoặc `inv`
bật khoảng 50% số chu kỳ, nên DUT bị xóa trạng thái nhiều lần. DirectFuzz chỉ nhỉnh hơn RFUZZ chút ít, khác biệt không
đáng kể. Điều này khớp với nhận xét của chính các tác giả: mức tăng tốc phụ thuộc mạnh vào thiết kế (từ 1,08 đến 17,5 lần).

## 2.3 Fuzzing dựa trên văn phạm cho RTL vi xử lý (R66)

Luo, Li, Chen, Zou và Shi (Đại học Quốc phòng Công nghệ, Trung Quốc) công bố trên *Integration, the VLSI Journal*,
tập 86 (2022), trang 64–73 [R66]. Bài đề xuất công cụ **MPFuzz** sinh test cho RTL vi xử lý viết bằng PyRTL:

- **Bài toán:** RFUZZ mutation mức bit nên gần như không tạo được lệnh hợp lệ cho vi xử lý có định dạng lệnh cố định.
- **Coverage:** định nghĩa *Full Multiplexer Toggle Coverage* (FMTC), chặt hơn mux toggle của RFUZZ. Một mux đạt FMTC
  khi tín hiệu điều khiển đổi theo một chuỗi cụ thể, ví dụ "0-1-0" hoặc "1-0-1".
- **Phương pháp lai, hai pha xen kẽ:**
  1. Mô phỏng ký hiệu theo chu kỳ (cycle-based symbolic simulation), rồi dùng bộ giải SMT Z3 để sinh test lái một mux
     mục tiêu chưa phủ theo chuỗi mong muốn.
  2. *Grammar-based fuzzing* (GBF): lời giải SMT được mutation theo **văn phạm lệnh trích từ DUT** (trường opcode và
     toán hạng), dùng một phần toán tử của AFL và RFUZZ. Nhờ vậy mutation không phá định dạng lệnh.
- **Nén test:** bỏ các lệnh dư thừa nhưng giữ trạng thái mạch, ví dụ 12 lệnh còn 7 lệnh mà vẫn phủ đủ 4 mux.
- **Đánh giá:** 4 thiết kế (Simple ALU, OpenCore ALU, một lõi RISC-V, OpenCore), 8 đến 654 mux, cùng số chu kỳ mô phỏng.
  - GBF so với fuzzing thuần: trên OpenCore phủ 44,5% so với 10,2% (hơn 4 lần); trên Simple ALU đạt 100% so với 0%.
  - Kết hợp GBF với mô phỏng ký hiệu: 98,2% (OpenCore ALU), 100% (RISC-V), 96,3% (OpenCore). Mỗi kỹ thuật dùng riêng
    chỉ đạt 44–73%.
  - Tác giả nhận xét: thiết kế càng phức tạp thì coverage của GBF càng thấp.

**Quan hệ với đồ án:** đề M19 ghi rõ hướng này "khác functional coverage do người dùng định nghĩa". Thật vậy, FMTC vẫn là
coverage cấu trúc, sinh tự động từ mux. Đồ án không dùng R66 làm baseline vì hai lý do: 3 IP không phải vi xử lý nên
không có văn phạm lệnh, và MPFuzz cần mô phỏng ký hiệu trên PyRTL IR. Tuy vậy, ý tưởng "sinh có cấu trúc thay vì mutation
mức bit" có mặt trong đồ án ở hai chỗ:

- bộ sinh có ràng buộc (knob) của từng IP: giao dịch cache, khung UART có cấy lỗi parity/frame, pha nạp/xả của FIFO;
- toán tử *mut_suffix*: giữ tiền tố hợp lệ rồi nối hậu tố sinh theo ràng buộc.

Kết quả thí nghiệm của đồ án ủng hộ cùng kết luận với R66: các phương pháp sinh có cấu trúc (Uniform, Đề xuất) vượt xa
RFUZZ và DirectFuzz mutation mức bit. Khác biệt là R66 dùng SMT để "giải" mục tiêu khó, còn đồ án tiếp cận mục tiêu khó bằng
cách tái dùng tiền tố đã đạt trạng thái tiền điều kiện, không cần solver. Kết hợp hai hướng (dùng BMC/SMT sinh tiền tố cho
bin khó, vì đồ án đã có sẵn mô hình formal ở `formal/`) là một hướng mở rộng hợp lý.

## 2.4 Vị trí của đồ án

| | RFUZZ [R65] | DirectFuzz [R64] | Grammar-based [R66] | Đồ án (Đề xuất) |
|---|---|---|---|---|
| Phản hồi | mux toggle (tự động) | mux toggle trong instance mục tiêu | FMTC: chuỗi toggle của mux (tự động) | functional coverage do người dùng định nghĩa |
| Mục tiêu | toàn thiết kế | một module instance | từng mux chưa phủ (giải bằng SMT) | từng bin còn thiếu, chọn động |
| Sinh đầu vào | mutation mức bit | mutation mức bit + năng lượng theo khoảng cách | mô phỏng ký hiệu + SMT, rồi mutation theo văn phạm lệnh | ràng buộc học được + mutation + tái dùng tiền tố theo trạng thái |
| Phân bổ ngân sách | đều | theo khoảng cách | xen kẽ hai pha | Thompson sampling (độ khó × giá trị mở khóa) + bandit toán tử |
| Bin unreachable | không xét | không xét | không xét | chứng minh bằng formal, báo cáo riêng, tự hạ ưu tiên |

Điểm mới cần kiểm lại với các công bố gần nhất trước khi chốt đề cương (yêu cầu của danh mục đề tài):

- chọn mục tiêu theo xác suất đạt bin *khi đã ở trạng thái tiền điều kiện*, nhân với số bin được mở khóa;
- tái dùng tiền tố test cắt đúng tại chu kỳ đạt tiền điều kiện, tìm bằng tìm kiếm nhị phân trên trace có sẵn;
- đánh giá trên functional coverage cố định trước và bộ lỗi cấy giữ lại.

Các hướng liên quan nên khảo sát thêm: coverage-directed test generation (CDG) dùng mạng Bayes hoặc học máy, và các fuzzer RTL
mới hơn như DifuzzRTL và "Fuzzing Hardware Like Software".

## Tài liệu tham khảo
- [R64] S. Canakci, L. Delshadtehrani, F. Eris, M. B. Taylor, M. Egele, A. Joshi, "DirectFuzz: Automated Test Generation for RTL Designs using Directed Graybox Fuzzing," DAC 2021. https://seclab.bu.edu/papers/targeted-hw-fuzzer.pdf
- [R65] K. Laeufer, J. Koenig, D. Kim, J. Bachrach, K. Sen, "RFUZZ: Coverage-Directed Fuzz Testing of RTL on FPGAs," ICCAD 2018. https://people.eecs.berkeley.edu/~ksen/papers/rfuzz.pdf ; mã: https://github.com/ekiwi/rfuzz
- [R66] D. Luo, T. Li, L. Chen, H. Zou, M. Shi, "Grammar-based fuzz testing for microprocessor RTL design," Integration, the VLSI Journal, vol. 86, pp. 64–73, 2022. doi:10.1016/j.vlsi.2022.05.001
