# Ba IP mã nguồn mở trong đồ án M19

Tài liệu này viết bằng lời đơn giản. Nó trả lời bốn câu: lấy IP ở đâu, làm theo thứ tự nào,
chỗ nào cần nói thật với thầy, và kết quả ra sao.

## 1. Vì sao thêm IP mã nguồn mở

Ba IP tự viết (FIFO, cache, UART) vẫn giữ nguyên làm **bộ đối chứng**. Điểm yếu của IP tự viết là
người viết RTL cũng là người viết coverage plan và lỗi cấy, nên dễ bị nghi là "đề do mình ra, mình tự
giải". Vì vậy mỗi loại IP mà M19 yêu cầu có thêm một IP mã nguồn mở do người khác viết, có giấy phép rõ ràng.

| Thư mục | Nguồn (commit) | Giấy phép | Loại theo M19 | Số bin (unreachable) |
|---|---|---|---|---|
| `duts/uart_oss` | github.com/alexforencich/verilog-uart (`1b867e5`): `uart.v`, `uart_tx.v`, `uart_rx.v` | MIT | IP giao tiếp | 64 (1, chứng minh bằng k-induction) |
| `duts/fifo_oss` | github.com/alexforencich/verilog-axis (`48ff7a7`): `axis_fifo.v` | MIT | FIFO / IP điều khiển khung | 60 (4, chứng minh bằng PDR) |
| `duts/cache_oss` | github.com/lowRISC/ibex (`743aa1a`): `ibex_icache.sv` + `ibex_pkg.sv` + các file `prim_*` | Apache-2.0 | cache controller | 45 (2, theo đặc tả, **chưa** chứng minh formal) |

- Bản gốc chưa sửa nằm trong `duts/<ip>/upstream/`. File giấy phép gốc nằm ở `duts/<ip>/LICENSE_UPSTREAM`.
- Lỗi được cấy bằng khối `ifdef BUG_n ... else ... endif`.
- Lệnh `python duts/<ip>/strip_bugs.py` bỏ hết các khối lỗi rồi so sánh từng byte với bản gốc. Lệnh này
  chứng minh rằng khi không bật lỗi nào, RTL chạy thử đúng là RTL gốc.

Mỗi IP được cấu hình qua một wrapper (file `*_top.v` hoặc `*_top.sv`):

- `uart_oss`:
  - có bộ giữ dữ liệu theo luật AXI cho đầu vào;
  - có chế độ loopback (`rxd = txd`);
  - prescale chạy từ 1 đến 8.
- `fifo_oss`:
  - DEPTH = 16;
  - bật FRAME_FIFO, DROP_OVERSIZE_FRAME, DROP_BAD_FRAME và PAUSE.
- `cache_oss`:
  - wrapper cung cấp RAM tag/data;
  - wrapper cung cấp bộ nhớ lệnh có dữ liệu sinh bằng hàm băm;
  - vùng 0xF000–0xFFFF trả lỗi bus;
  - không có ECC.

## 2. Thứ tự làm (kiểm tra được bằng `git log`)

| Giờ (07/12) | Commit | Việc |
|---|---|---|
| 18:12 | `7f284b6` | Chốt coverage plan uart_oss (64 bin + đồ thị phụ thuộc), **trước** khi đọc RTL |
| 18:27 | `aad1250` | Thêm RTL gốc uart_oss, 12 lỗi cấy, scoreboard, formal |
| 18:29 | `018e6cb` | Chốt coverage plan fifo_oss, **trước** khi đọc thân RTL |
| 18:42 | `1172954` | Thêm RTL gốc fifo_oss, 12 lỗi, scoreboard, chứng minh PDR |
| 18:44 | `19ba786` | Chốt coverage plan cache_oss, **trước** khi đọc RTL |
| 18:50 | `acc3c9e` | Thêm RTL gốc cache_oss, 12 lỗi, scoreboard |
| sau đó | (commit này) | Chạy 20 seed đánh giá 3000–3019 cho 10 phương pháp; UVM cho fifo_oss; tài liệu, báo cáo |

## 3. Những điều cần nói thật

1. **Coverage plan được viết sau khi đã đọc tài liệu, nhưng trước khi đọc RTL.** Trước khi viết plan, mình đã
   đọc README, chú thích tham số, danh sách cổng (với Ibex là `icache.rst`). Plan được commit trước file RTL
   (xem bảng trên). Như vậy plan "chốt trước thí nghiệm" nhưng không "mù" hoàn toàn về IP.
2. **Lỗi cấy và scoreboard được viết sau khi đọc RTL.** Muốn cấy lỗi vào đúng chỗ thì phải đọc code. Vì vậy
   độ khó của lỗi là do mình chọn, không phải lỗi thật của tác giả IP.
3. **Có sửa lỗi cấy trước khi chạy seed đánh giá.** Tất cả các thay đổi dưới đây đều được làm trước khi chạy
   seed 3000–3019:
   - uart_oss:
     - BUG_1 lúc đầu là đột biến tương đương (không đổi hành vi), nên đã được thay.
     - Các thanh ghi trạng thái của lỗi được reset trong `rst`. Nếu không reset, BUG_4 không bao giờ kích hoạt
       khi chạy nhiều test liên tiếp.
   - fifo_oss:
     - BUG_5 và BUG_8 là đột biến tương đương, nên đã được thay.
     - BUG_9, BUG_10 và BUG_11 được làm "sâu" hơn.
   - cache_oss: BUG_7 được sửa để dùng bit tag 11 và 12, vì `lookup_addr_ic1` chỉ giữ các bit tag.
4. **Có tinh chỉnh trên seed thử 100–102.** Các seed này không dùng để báo cáo.
   - uart_oss:
     - Ngân sách được tăng lên 3.000.000 chu kỳ.
     - Bộ sinh có thêm núm `tx_mode=periodic`, vì với ngân sách 600k không phương pháp nào đạt 100%.
   - Tín hiệu `s_tvalid` được đưa vào trace để scoreboard thấy đủ giao dịch.
   - Mọi tinh chỉnh đều áp dụng chung cho tất cả phương pháp.
5. **Commit `018e6cb` ghi "61 bin" là gõ nhầm.** Plan thật có 60 bin. Có thể kiểm bằng
   `len(BINS)` trong `duts/fifo_oss/dut.py`.
6. **cache_oss chưa có chứng minh formal không giới hạn.**
   - Hai bin `busy_low_outstanding` và `valid_drop` được coi là unreachable vì đặc tả Ibex bảo đảm như vậy.
   - Cập nhật 14/12/2026: đã chuyển RTL gốc sang Verilog bằng sv2v 0.0.13 và viết `formal/cache_oss_unreach.sv`
     (môi trường rộng hơn wrapper: input, dữ liệu RAM và bus tự do; FF không reset khởi tạo tùy ý), chạy `formal/cache_oss.sh`.
   - Không có giả thiết về lõi: BMC tìm được phản ví dụ 4 chu kỳ cho `valid_drop` (req khi chưa từng branch sau reset).
     Cần giả thiết "chu kỳ đầu sau reset có branch_i", cũng là ràng buộc br[0] = 1 của bộ sinh.
   - Có giả thiết: PDR của ABC không hội tụ trong 40 phút mỗi tính chất. Đã loại mọi phản ví dụ dài tới 100 chu kỳ
     (`busy_low_outstanding`) và 11 chu kỳ (`valid_drop`). Đây là kết quả giới hạn độ sâu, không phải chứng minh đầy đủ.
7. **Có diễn giải đặc tả.** Có những chỗ tài liệu không nói rõ, ví dụ:
   - UART đọc và nhận cùng chu kỳ;
   - Ibex không so `rdata` khi `err=1`.
   Scoreboard chọn cách hiểu ghi trong chú thích của `check()` trong từng `dut.py`.

## 4. Một phát hiện thật trên RTL gốc

Trong `uart_rx.v` gốc, xét trường hợp byte cũ được đọc (`m_axis_tready=1`) đúng vào chu kỳ byte mới hoàn tất.
Khi đó cờ `overrun_error` vẫn bật (ví dụ: byte sẵn sàng ở chu kỳ 176, overrun ở chu kỳ 177), dù không có byte nào bị mất.

- Đây không phải lỗi cấy. Hành vi này có ở RTL gốc.
- Scoreboard chấp nhận hành vi này (cách hiểu (d) trong `duts/uart_oss/dut.py`) và ghi lại như một phát hiện.
- Nên nói với thầy rằng đây là "hành vi bảo thủ", chưa chắc là lỗi. Tác giả có thể cố ý như vậy.

## 5. Kết quả (20 seed mới 3000–3019, 10 phương pháp)

Bảng đầy đủ nằm trong `results/SUMMARY.md`. Thống kê nằm trong `results/STATS.md`. Biểu đồ nằm ở `results/coverage_curves_oss.png`.

| IP | Ngân sách | Proposed đạt 100% | Uniform đạt 100% | CRT / RFUZZ / DirectFuzz | Proposed so với Uniform (p, A12) |
|---|---|---|---|---|---|
| UART_OSS | 3M | 19/20 (trung vị 966k) | 18/20 (958k) | 0/20 | p = 0,90, A12 = 0,51 |
| FIFO_OSS | 600k | 20/20 (8k) | 20/20 (7k) | 0/20 | p = 0,21, A12 = 0,38 |
| CACHE_OSS | 600k | 18/20 (113k) | 20/20 (113k) | 0/20 | p = 0,72, A12 = 0,47 |

Đọc bảng này một cách trung thực:

- **Các phương pháp có hướng** (Proposed, Uniform, các bản ablation) thắng rõ CRT, RFUZZ và DirectFuzz trên cả
  3 IP (p ≤ 1,1e-7 chưa hiệu chỉnh; nhân với số phép so sánh vẫn rất nhỏ).
- **Proposed không thắng Uniform** trên IP mã nguồn mở. Khác biệt không có ý nghĩa thống kê. Trên cache_oss,
  Uniform còn đạt 100% ở nhiều seed hơn (20 so với 18).
- Trên UART_OSS, Proposed nhanh hơn Abl-noBandit (p = 0,038) và Uniform-v3 (p = 0,047).
  Đây là p chưa hiệu chỉnh. Nếu hiệu chỉnh cho nhiều phép so sánh thì cả hai **không còn** ý nghĩa,
  nên chỉ nên nói là "có xu hướng".

**Số lần bắt lỗi** (số seed trên 20 bắt được lỗi, phương pháp Proposed):

- uart_oss:
  - 9 lỗi bắt được ở hầu hết hoặc tất cả seed.
  - BUG_8 (đọc và nhận cùng chu kỳ) chỉ bắt được 6/20.
  - BUG_10 (sâu) chỉ bắt được 8/20.
- fifo_oss:
  - BUG_10 (sâu: ≥ 3 khung trong FIFO và FIFO đầy) **không phương pháp nào bắt được** (0/20).
  - BUG_5 chỉ bắt được 9/20.
- cache_oss:
  - Các lỗi gắn nhãn "sâu" thật ra **không sâu**: CRT bắt được BUG_9/10/11 ở mọi seed, trung vị 1,5k–6k chu kỳ.
  - Lỗi khó nhất là BUG_7, với 10/20 seed.

Ý nghĩa: nhãn "sâu" là do mình đặt khi đọc RTL. Thí nghiệm cho thấy cách đặt đó chưa chính xác với cache_oss.
Đây là điểm nên nêu trong phần hạn chế.

## 6. UVM

Môi trường UVM trong `uvm/` có thêm nhánh `IP_FIFO_OSS`, gồm:

- `tb/io_fifo_oss.svh`;
- `uvm/fifo_oss_sb.svh` (scoreboard SV);
- `uvm/fifo_oss_cov.svh` (covergroup SV).

Lệnh `python uvm/crosscheck_uvm.py 30 fifo_oss --bugs` so sánh trace, kết quả scoreboard và coverage giữa UVM và
luồng Python cho bản golden và 12 bản lỗi: **tất cả trùng khớp** (13/13 biến thể, `results/uvm/crosscheck_uvm_fifo_oss.log`).
Chạy phương pháp đề xuất qua UVM (seed 3000) đạt 100% bin reachable tại 6.400 chu kỳ, đường coverage trùng hệt luồng gốc
(`results/uvm/closure_uvm_fifo_oss.log`).

UART và cache mã nguồn mở chưa có nhánh UVM. Luồng chính của chúng là Verilator + Python.

## 7. Cách tự chạy lại

```
python duts/uart_oss/strip_bugs.py            # kiểm RTL = bản gốc (tương tự cho fifo_oss, cache_oss)
bash formal/run_formal.sh                     # k-induction cho uart_oss, PDR cho fifo_oss
python core/exp_full.py 20 3000000 uart_oss 3000
python core/exp_full.py 20 600000 fifo_oss,cache_oss 3000
python core/summarize.py && python core/plots.py
```

Hai bin của cache_oss: `SV2V=<đường dẫn sv2v> bash formal/cache_oss.sh [giây mỗi tính chất]` (sv2v + yosys + PDR của ABC).
Hiện PDR chưa hội tụ; muốn chứng minh đầy đủ cần thêm bất biến phụ trợ về bộ đệm nạp của icache.

## 8. Cập nhật sau chấm thử: baseline CRT knob ngẫu nhiên và vòng xác nhận 50 seed

- Baseline **CRT knob ngẫu nhiên** (mỗi test rút một bộ knob ngẫu nhiên, không phản hồi coverage) được chạy thêm trên seed 3000–3019.
  Nó đóng coverage ở 20/20 seed trên cả ba IP mở. So với Proposed: UART_OSS p = 0,60; FIFO_OSS p = 0,24; CACHE_OSS p = 0,24
  (không khác biệt có ý nghĩa). Nghĩa là trên IP mở, chỉ cần đa dạng hóa ràng buộc là đã đủ.
- Vòng xác nhận 50 seed 5000–5049 (thiết kế chốt trước trong `docs/KIEM_DINH_XAC_NHAN.md`, kết quả ở `results/confirm50/STATS.md`):
  trên UART_OSS, CRT knob ngẫu nhiên **nhanh hơn** Proposed có ý nghĩa (p Holm = 0,033, A12 = 0,35); FIFO_OSS và CACHE_OSS ngang.
  So với Uniform v3, Proposed không khác biệt có ý nghĩa trên IP mở nào sau hiệu chỉnh Holm.
