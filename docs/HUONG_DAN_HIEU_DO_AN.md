# Hướng dẫn hiểu đồ án M19: từ nền tảng đến bảo vệ

> **Cập nhật 07/12:** tài liệu đã được viết lại theo bản v3 (seed đánh giá 2000–2019). Bản v2 (seed 1000–1019) chỉ còn được nhắc như lịch sử.

Tài liệu này giúp bro hiểu đồ án từ gốc để tự trình bày và trả lời câu hỏi. Nên đọc theo thứ tự, mất khoảng 2–3 buổi.
Phần 1–4 là kiến thức nền, phần 5–9 là đồ án của mình, phần 10 là câu hỏi có thể gặp khi bảo vệ.
Mỗi thuật ngữ in đậm lần đầu đều có trong bảng thuật ngữ ở cuối.

---

## 1. Design Verification (DV) là gì?

Người thiết kế viết RTL (Verilog/VHDL). Người DV trả lời câu hỏi: **"RTL này có làm đúng như đặc tả không?"**
Không chạy thử thì không biết, mà chế tạo chip xong mới phát hiện lỗi thì tốn hàng triệu đô. Vì vậy DV chiếm khoảng
một nửa công sức làm chip.

Có hai cách kiểm chứng chính:

| | Mô phỏng (simulation) | Hình thức (formal) |
|---|---|---|
| Cách làm | Cho DUT chạy với đầu vào cụ thể, so đầu ra với kết quả mong đợi | Dùng toán học (SAT/SMT) chứng minh một tính chất đúng với **mọi** đầu vào |
| Ưu | Chạy được thiết kế lớn, dễ hiểu | Chắc chắn 100% khi chứng minh xong |
| Nhược | Chỉ biết những gì đã thử, không bao giờ thử hết | Bùng nổ trạng thái, chỉ hợp khối nhỏ |

Đồ án chủ yếu dùng **mô phỏng**, và dùng formal ở một chỗ nhỏ: chứng minh một số bin không thể đạt (phần 6.5).

### 1.1 Một testbench gồm những gì?

Hình dung kiểm tra một cái máy bán nước:

```
  [Bộ sinh stimulus] --> [DUT: máy bán nước] --> [Monitor: ghi lại máy làm gì]
         |                                            |
         |                                            v
         +------> [Mô hình tham chiếu] --------> [Scoreboard: so sánh]  --> ĐÚNG / SAI
                                                      |
                                                      v
                                             [Coverage: đã thử những tình huống nào?]
```

- **DUT** (Design Under Test): khối RTL cần kiểm tra.
- **Stimulus**: chuỗi tín hiệu đầu vào theo từng chu kỳ clock, ví dụ "bỏ tiền, bấm nút, bỏ tiền, rút tiền".
- **Mô hình tham chiếu (reference model)**: một bản mô tả hành vi đúng, viết đơn giản (thường bằng Python/C/SystemVerilog),
  không quan tâm cách cài đặt phần cứng.
- **Scoreboard**: so đầu ra của DUT với mô hình tham chiếu. Khác nhau nghĩa là có lỗi (hoặc mô hình sai).
- **Coverage**: đo xem ta **đã thử những tình huống nào**. Đây là trọng tâm của M19.

> Scoreboard trả lời "cái đã thử có đúng không?". Coverage trả lời "đã thử đủ chưa?".
> Một testbench chạy 1 triệu chu kỳ mà không báo lỗi chẳng có nghĩa gì nếu nó chưa bao giờ thử trường hợp FIFO đầy.

---

## 2. Coverage: đo "đã thử đủ chưa"

### 2.1 Code coverage và functional coverage

- **Code coverage**: tự động, đo dòng code, nhánh `if`, hoặc tín hiệu đã chạy/đã lật hay chưa. Dễ lấy, nhưng không nói gì về ý nghĩa.
  Ví dụ: dòng `if (full)` đã chạy, nhưng có thể chưa bao giờ chạy *khi đồng thời có push và pop*.
- **Functional coverage**: kỹ sư DV **tự định nghĩa** từ đặc tả: "những tình huống nào phải được thử". Viết thành một
  **coverage plan** gồm nhiều **bin**. Mỗi bin là một tình huống, đạt được ít nhất 1 lần thì coi như đã phủ.

Ví dụ một vài bin của FIFO 32 phần tử trong đồ án:

| Bin | Nghĩa | Dễ hay khó? |
|---|---|---|
| `cnt_0` | FIFO rỗng | rất dễ (ngay sau reset) |
| `cnt_32` | FIFO đầy | khó: phải push nhiều hơn pop liên tục |
| `op_pushpop@full` | push và pop cùng lúc khi FIFO đầy | khó hơn: phải đầy trước |
| `pushpop_full_x8` | 8 chu kỳ liên tiếp push+pop khi đầy | rất khó |
| `af_rise_cfg_31` | cờ almost-full bật lên khi ngưỡng cấu hình là 31 | khó: cần đúng cấu hình và đúng mức đầy |

Trong SystemVerilog, bin được viết bằng `covergroup`/`coverpoint`/`cross`. Đồ án có hai bản coverage giống hệt nhau:
bản Python (`duts/<ip>/dut.py`, dùng cho thí nghiệm chính vì nhanh) và bản SystemVerilog trong môi trường UVM
(`uvm/<ip>_cov.svh`, có covergroup thật). Hai bản được kiểm là cho cùng kết quả (phần 6.1b).

### 2.2 Coverage closure và "đuôi dài"

**Coverage closure** (đóng coverage) là đạt 100% các bin có thể đạt. Đây thường là việc mất thời gian nhất của DV,
vì có hiện tượng **đuôi dài**: 90% bin đạt rất nhanh, 10% cuối mất nhiều thời gian hơn tất cả phần trước cộng lại.

Hình dung sưu tầm thẻ trong gói mì: mấy thẻ đầu có ngay, nhưng thẻ hiếm cuối cùng có thể phải mua thêm hàng trăm gói.
Trong toán gọi là bài toán *coupon collector*.

### 2.3 Bin unreachable

Một số bin **không thể đạt** vì thiết kế không cho phép. Ví dụ `full_and_empty` (FIFO vừa đầy vừa rỗng) là vô lý.
Nếu không loại các bin này ra, coverage không bao giờ tới 100% và người ta chạy mô phỏng mãi vô ích. Đề M19 yêu cầu
**xác minh và báo cáo riêng** các bin này. Đồ án chứng minh bằng formal (phần 6.5).

---

## 3. Sinh stimulus: từ ngẫu nhiên đến có hướng

### 3.1 Directed test

Kỹ sư tự viết từng test cho từng tình huống ("push 32 lần rồi pop 1 lần"). Chính xác nhưng không mở rộng được khi có hàng nghìn bin.

### 3.2 Constrained-random (CRT): baseline B1

Cách phổ biến nhất trong công nghiệp (UVM). Kỹ sư không viết test cụ thể mà viết **ràng buộc** (constraint), rồi để
máy tung xúc xắc. Ví dụ "mỗi chu kỳ push với xác suất 0,5, pop với xác suất 0,5, flush với xác suất 0,01".

Trong đồ án, các ràng buộc này gọi là **knob** (núm vặn). Mỗi IP có khoảng 7–10 knob, mỗi knob có vài mức.
Ví dụ FIFO: `p_push ∈ {0.1, 0.3, 0.5, 0.7, 0.9}`, `p_flush ∈ {0, 0.002, 0.01, 0.05}`, `len ∈ {100, 400, 1600}` chu kỳ.

**Điểm yếu:** knob cố định thì có những bin gần như không bao giờ đạt. Với `p_push = p_pop = 0.5`, mức đầy của FIFO là
"bước ngẫu nhiên" quanh 0 nên rất khó lên tới 32. Lại thêm flush thỉnh thoảng xóa sạch. Kết quả trong đồ án: CRT dừng ở
khoảng 150/161 bin của FIFO dù chạy bao lâu.

### 3.3 Coverage-directed generation (CDG)

Ý tưởng: **nhìn coverage hiện tại để quyết định test tiếp theo**. Bin nào còn thiếu thì chỉnh knob hoặc chỉnh test để nhắm vào nó.
Đây chính là chủ đề M19: "chọn test và thay đổi ràng buộc stimulus theo các coverage bin còn thiếu".

Hai câu hỏi cốt lõi của CDG:
1. **Nhắm bin nào trước?** (chọn mục tiêu, *target selection*)
2. **Làm sao sinh test để chạm bin đó?** (sinh stimulus)

### 3.4 Fuzzing

Fuzzing xuất phát từ bảo mật phần mềm. Công cụ nổi tiếng nhất là AFL:
- Giữ một **corpus**: tập test "thú vị", tức là test từng làm tăng coverage.
- Lấy một test trong corpus, **đột biến (mutation)** nó (lật vài bit, chép khối, ghép hai test...), chạy thử.
  Nếu test mới tăng coverage thì thêm vào corpus.
- Lặp lại hàng triệu lần.

Áp dụng cho phần cứng:
- **RFUZZ** (ICCAD 2018, bài R65): coi chuỗi input mỗi chu kỳ là một dãy bit rồi fuzz như AFL. Coverage là *mux toggle*:
  mỗi bộ mux 2:1 trong mạch là một điểm, phủ khi tín hiệu chọn của nó lật cả 0 và 1. Ưu điểm: tự động, không cần coverage plan.
- **DirectFuzz** (DAC 2021, bài R64): RFUZZ có **hướng**. Kỹ sư chọn một module mục tiêu, fuzzer ưu tiên test "gần" mục tiêu
  (tính khoảng cách trên đồ thị kết nối các module), cho chúng nhiều lượt đột biến hơn. Nhanh hơn RFUZZ trung bình 2,23 lần trên module mục tiêu.
- **Grammar-based / MPFuzz** (Integration 2022, bài R66): cho vi xử lý. Đột biến theo **văn phạm lệnh** để không phá định dạng
  lệnh, kết hợp mô phỏng ký hiệu và SMT để giải các mux khó.

Điều cần nhớ: RFUZZ/DirectFuzz đột biến **mức bit**, nên dễ phá cấu trúc giao dịch. Ví dụ ghi đè ngẫu nhiên làm bit `flush`
của FIFO bật khoảng 50% số chu kỳ, khiến FIFO không bao giờ đầy. Đây là lý do chúng thua trong thí nghiệm của mình.

---

## 4. Bốn đề tài DV trong danh mục (M17–M20) và vì sao chọn M19

| Đề | Ý chính bằng lời thường | Kỹ thuật cần | Vì sao không/có chọn |
|---|---|---|---|
| **M17** Fuzzing DMA–accelerator | Fuzz giao tiếp giữa bộ DMA và accelerator, coverage theo "giao dịch đang chờ" để tìm lỗi khi có backpressure, reset, xen kẽ | fuzzing, mô hình giao thức, cần ≥2 IP DMA thật | Phải dựng hệ DMA–accelerator đủ phức tạp, khó trong 19 ngày |
| **M18** Information-flow cho SRAM dùng chung | Chứng minh dữ liệu của tác vụ A không "rò" sang tác vụ B qua SRAM dùng chung (noninterference), dùng taint và assume–guarantee | formal nặng, lý thuyết bảo mật | Cần nền formal sâu, rủi ro chứng minh không hội tụ |
| **M19** Đóng functional coverage có hướng | Chọn bin còn thiếu và chỉnh stimulus để đạt 100% coverage nhanh hơn | mô phỏng, scripting, xác suất | **Chọn**: làm được hoàn toàn bằng công cụ mở, đo đạc rõ ràng, gần việc DV hằng ngày |
| **M20** CDC với trễ bất định | Kiểm tra tín hiệu đi qua hai miền clock khác nhau (metastability, reconvergence), phân loại cảnh báo thật/giả | formal, SVA, CDC | Cần công cụ CDC/formal chuyên dụng và nhiều cấu trúc CDC mẫu |

---

## 5. Đồ án của mình nói gì (tóm tắt 30 giây)

> "Em xây một khung kiểm chứng cho 3 IP (FIFO, cache controller, UART). Mỗi IP có scoreboard, coverage plan cố định và
> 12 lỗi cấy (9 lỗi đơn, 3 lỗi sâu). Em đề xuất một phương pháp sinh stimulus có hướng, gồm 3 ý: (1) chọn bin mục tiêu theo
> độ khó (lịch sử near-miss và độ sâu trên đồ thị phụ thuộc) nhân số bin nó mở khóa, (2) tái dùng phần đầu của test cũ,
> (3) bandit phân bổ ngân sách giữa các cách sinh test. So với constrained-random, RFUZZ và DirectFuzz, phương pháp đóng được
> coverage còn ba baseline đó thì không. So với chọn mục tiêu đều, phương pháp nhanh hơn có ý nghĩa trên FIFO (p = 0,0015).
> Ablation cho thấy phần có ích là bandit và cắt tiền tố; riêng việc chọn mục tiêu theo độ khó thì em chưa chứng minh được
> là tốt hơn chọn đều. Em kiểm tra lại trên 3 IP mã nguồn mở (UART và axis_fifo của Alex Forencich, icache của Ibex)
> với 20 seed mới: phương pháp có hướng vẫn thắng CRT, RFUZZ và DirectFuzz, nhưng đề xuất **không** thắng chọn đều."

---

## 6. Khung kiểm chứng

### 6.1 Kiến trúc

```
 Python: phương pháp sinh test ──► file stimulus ──► Simulator (Verilator | ModelSim | Icarus) ──► trace (output mỗi chu kỳ)
         ▲                                                                                            │
         │                                                                                            ▼
         └──────── coverage mới, thống kê ◄──── Python: coverage(trace) + scoreboard(trace) ◄──────────┘
```

- Một **test** là một dãy số 32 bit, mỗi số là giá trị các chân input trong một chu kỳ. Ví dụ với FIFO: bit 0 là push,
  bit 1 là pop, bit 2 là flush, bit 4–11 là dữ liệu...
- Simulator chạy test và ghi **trace**: giá trị output (và vài tín hiệu nội bộ như trạng thái FSM) ở mỗi chu kỳ.
- Python đọc trace để tính coverage và chạy scoreboard. Vì coverage và scoreboard đều nằm ở Python, **cùng một test cho
  kết quả giống hệt nhau trên Verilator, Icarus và ModelSim**. Đã kiểm chéo Verilator với Icarus: trace khớp từng bit trên 3 IP và 36 bản lỗi và Verilator với ModelSim (31/12/2026): cũng trùng trên 3 IP và 36 bản lỗi.
- Vì sao không dùng `covergroup` SystemVerilog? ModelSim bản Intel/Starter thường không hỗ trợ covergroup (cần Questa).
  Viết coverage một lần bằng Python thì mọi simulator dùng chung. **Điều này cần nói rõ khi báo cáo.**
- Verilator rất nhanh (khoảng 100 nghìn chu kỳ trong 10 ms cho FIFO), nên chạy được hàng trăm lần thí nghiệm.

### 6.1b Môi trường UVM (thư mục `uvm/`)

UVM là "bộ khung" chuẩn công nghiệp để viết testbench bằng SystemVerilog. Thay vì một file testbench to, UVM chia
thành các khối nhỏ, mỗi khối một việc:

| Khối UVM | Việc của nó | Trong đồ án |
|---|---|---|
| sequence | quyết định áp input gì | `m19_file_seq` đọc file stimulus mà thuật toán Python sinh ra |
| driver | đưa input vào chân DUT theo đúng nhịp clock | tự tạo clock, reset DUT trước mỗi test |
| monitor | "nhìn" chân DUT mỗi chu kỳ, đóng gói thành transaction | lấy mẫu input + output trước cạnh lên |
| scoreboard | so DUT với mô hình tham chiếu | viết lại mô hình tham chiếu Python bằng SV |
| coverage collector | đếm bin đã phủ | covergroup SV + danh sách bin đúng tên coverage plan |

Nói gọn: **thuật toán (bộ não) vẫn ở Python, còn "tay chân" kiểm chứng (áp input, kiểm tra, đo coverage) nằm trong UVM.**
Python ghi stimulus ra file, UVM chạy, rồi UVM trả lại danh sách bin đã phủ cho Python chọn mục tiêu tiếp.

Đã chạy thật trên Verilator 5.054 (bản mới, hỗ trợ UVM và covergroup) với thư viện UVM 2020:
- cùng một bộ test, UVM và luồng Python cho trace giống từng bit, scoreboard báo lỗi ở đúng cùng chu kỳ, và cùng danh sách bin
  (3 IP, bản đúng + 36 bản lỗi cấy);
- cho phương pháp đề xuất điều khiển UVM: cả 3 IP đạt 100% coverage, đường coverage giống hệt khi chạy luồng gốc cùng seed;
- UVM chậm hơn khoảng 15–70 lần, nên thí nghiệm 20 seed vẫn chạy trên luồng Python + Verilator.

Ba yêu cầu tối thiểu đều có trong UVM:
1. **Scoreboard**: `uvm/<ip>_sb.svh`, so từng chu kỳ với mô hình tham chiếu.
2. **Coverage cố định trước thí nghiệm**: covergroup SV là bản dịch của coverage plan đã đóng băng trong `duts/<ip>/dut.py`,
   không đổi bin nào (script kiểm hai bản trùng nhau). Lưu ý trung thực: mã SV viết sau thí nghiệm, nhưng bin thì không đổi.
3. **Lỗi cấy giữ lại**: dùng đúng 36 lỗi `BUG_1..BUG_12`, chỉ để đánh giá.

Ngày 12/12 đã chạy UVM trên ModelSim SE-64 2020.4 (12/12/2026, 50 test mỗi IP, bản đúng: scoreboard, bin coverage và trace trùng Python/Verilator). Chỉ là kiểm chéo bản đúng, không phải thí nghiệm 20 seed. Chưa chạy trên Questa/VCS. **Khi bảo vệ, nói đúng như vậy.**

### 6.2 IP1: FIFO đồng bộ 32 phần tử

- **Hình dung:** hàng đợi ở quầy thu ngân, vào trước ra trước, tối đa 32 người.
- **Chân:** push (thêm), pop (lấy ra), flush (xóa hết), clr_err (xóa cờ lỗi), cfg_af/cfg_ae (ngưỡng "gần đầy"/"gần rỗng"
  có thể cấu hình). Cờ: full, empty, almost_full, almost_empty, overflow (push khi đầy), underflow (pop khi rỗng).
- **Coverage:** 164 bin, gồm mức đầy 0–32, tổ hợp thao tác × vùng (rỗng/thấp/cao/đầy), cạnh lên/xuống của các cờ,
  cờ theo từng giá trị cấu hình, và các chuỗi đặc biệt (đầy rồi rút cạn, 8 lần push+pop liên tiếp khi đầy, con trỏ quay vòng 3 lần...).
  3 bin unreachable.
- **Vì sao khó:** nhiều bin là *tổ hợp* giữa cấu hình và trạng thái (ví dụ cờ almost-full bật khi ngưỡng = 28 cần cấu hình 28 *và*
  đầy tới 29). CRT không bao giờ đạt hết.

### 6.3 IP2: Cache controller 2-way write-back

- **Hình dung:** cache là "tủ lạnh nhỏ" cạnh bếp, bộ nhớ chính là "siêu thị". Lấy đồ trong tủ lạnh (**hit**) thì nhanh. Không có
  (**miss**) thì phải đi siêu thị mang về (**refill**). Tủ đầy thì phải bỏ bớt một món (**evict**). Món đã bị sửa (**dirty**)
  thì phải mang trả siêu thị trước (**write-back**).
- **Cấu hình:** 8 set × 2 way, mỗi line 4 word, thay thế LRU. Lệnh flush (ghi lại mọi line dirty) và inv (vô hiệu hóa, bỏ dữ liệu dirty).
  Bộ nhớ trả lời bằng tín hiệu ack do testbench điều khiển, nên tạo được **backpressure** (bộ nhớ chậm).
- **FSM:** IDLE → WB (ghi lại) → REFILL (nạp) → IDLE, và IDLE → FLUSH ⇄ FWB → IDLE.
- **Coverage:** 66 bin, gồm trạng thái/chuyển trạng thái, hit/miss × đọc/ghi × way, loại nạn nhân (rỗng/sạch/dirty),
  độ dài chờ ack, số line dirty lúc flush, mọi line đều dirty... 2 bin unreachable.
- **Bin khó nhất:** `flush_dirty_16`, tức flush khi cả 16 line đều dirty. Phải ghi vào đủ 16 line khác nhau mà không bị flush/inv
  xen giữa, rồi mới flush.
- **Scoreboard:** nhớ "giá trị kiến trúc" (lần ghi gần nhất của CPU) và "bộ nhớ thật" (quan sát trên bus). Mỗi lần đọc phải trả đúng
  giá trị kiến trúc. Sau flush, bộ nhớ thật phải bằng giá trị kiến trúc. Sau inv, giá trị kiến trúc quay về bộ nhớ thật.

### 6.4 IP3: UART

- **Hình dung:** hai người nói chuyện qua một sợi dây, mỗi bit giữ một khoảng thời gian cố định (baud). Mỗi **khung (frame)** gồm:
  bit start (0), 7 hoặc 8 bit dữ liệu, bit parity (tùy chọn chẵn/lẻ), 1 hoặc 2 bit stop (1).
- **Cấu hình:** tốc độ 2/4/8/16 chu kỳ mỗi bit, parity none/even/odd, 1–2 stop, 7–8 bit dữ liệu. FIFO TX và RX 4 phần tử.
- **Lỗi đường truyền phải phát hiện:** parity error, framing error (stop bit = 0), break (cả khung toàn 0), overrun (FIFO RX đầy
  mà khung mới tới), false start (nhiễu giả làm bit start).
- **Coverage:** 65 bin, gồm khung TX/RX theo từng tốc độ × parity, từng định dạng, các loại lỗi, mức FIFO, đổi cấu hình khi đang bận...
  2 bin unreachable.
- **Scoreboard:** mô hình tham chiếu chạy song song từng chu kỳ, so đường TX, dữ liệu RX và mọi cờ.

### 6.5 Chứng minh bin unreachable bằng formal

Ví dụ bin `full_and_empty`. Ta viết một **assertion**: `assert(!(full && empty))`, rồi dùng **k-induction**:
1. **Base case (BMC):** từ reset, chạy k bước, solver tìm xem có cách nào vi phạm không. Không tìm thấy.
2. **Bước quy nạp:** nếu k bước liên tiếp đều thỏa thì bước k+1 cũng thỏa, với **mọi** trạng thái chứ không chỉ trạng thái
   đi từ reset. Solver chứng minh được.

Hai bước đều PASS nghĩa là tính chất đúng **mãi mãi**, nên bin đó chắc chắn unreachable. Công cụ: Yosys + yosys-smtbmc + Z3.
Cả 7 bin unreachable của 3 IP đã PASS. Để kiểm tra công cụ không "PASS bừa", mình cố tình viết một assertion sai
(`count <= 2`) và solver đã báo FAIL như mong đợi.

### 6.6 Lỗi cấy (bug injection)

Mỗi IP có 12 lỗi, bật bằng `ifdef BUG_n` khi build. Ví dụ:
- FIFO BUG_1: cờ full bật sớm 1 phần tử (lỗi biên).
- Cache BUG_2: write-back ghi nhầm địa chỉ (dùng tag mới thay vì tag của line bị đuổi).
- UART BUG_3: parity lẻ tính như parity chẵn.
- Lỗi **sâu** (3–4 mỗi IP): chỉ lộ ra trong tình huống hiếm. Ví dụ cache BUG_10 chỉ sai khi flush lúc cả 16 line đều dirty.

"**Giữ lại (held-out)**" nghĩa là các lỗi này **không dùng để chỉnh phương pháp**. Chúng chỉ dùng để đánh giá ở cuối,
giống tập test trong học máy. Lỗi bị "bắt" khi scoreboard báo sai trên một test nào đó.

### 6.7 Ba IP mã nguồn mở (bộ kiểm tra độc lập)

Vì IP tự viết dễ bị nghi "mình ra đề, mình giải", đồ án thêm 3 IP do người khác viết, mỗi loại M19 một cái:
- `uart_oss`: UART AXI-Stream của Alex Forencich (MIT), 64 bin, 1 bin unreachable chứng minh bằng k-induction.
- `fifo_oss`: `axis_fifo` (FIFO khung) của Alex Forencich (MIT), 60 bin, 4 bin unreachable chứng minh bằng PDR.
- `cache_oss`: instruction cache của lõi Ibex/lowRISC (Apache-2.0), 45 bin, 2 bin unreachable theo đặc tả (chưa chứng minh formal vì Yosys không đọc được SV của Ibex).

Thứ tự làm: chốt coverage plan (chỉ đọc README/tài liệu) → commit → mới đọc RTL, cấy 12 lỗi, viết scoreboard.
RTL gốc giữ trong `upstream/`, lệnh `strip_bugs.py` chứng minh bỏ lỗi đi thì trùng từng byte với bản gốc.
Mọi điểm cần nói thật (lỗi viết sau khi đọc RTL, đã thay lỗi tương đương, tinh chỉnh ngân sách UART trên seed thử...)
ghi trong `docs/IP_MA_NGUON_MO.md`.

---

## 7. Các phương pháp

Tất cả dùng **cùng simulator, cùng ngân sách 600.000 chu kỳ, cùng số seed** để so sánh công bằng. Mỗi vòng sinh 20 test,
chạy, cập nhật coverage, rồi sinh tiếp. Verilator chạy như một **tiến trình thường trú**: Python gửi test qua pipe, nhận trace về,
không khởi động lại simulator mỗi lô (giống "fuzz server" của RFUZZ).

### 7.1 Các baseline

| Tên | Làm gì |
|---|---|
| **CRT** | Knob mặc định cố định, không nhìn coverage |
| **Uniform** (chọn mục tiêu đều) | Mỗi test chọn **ngẫu nhiên đều** một bin biên còn thiếu, chọn toán tử đều. Chạy trên **bộ máy của bản v2** (chỉ nhắm bin biên, bin nguồn là tổ tiên trên đồ thị), nên khác bản v3 ở nhiều điểm chứ không chỉ cách chọn mục tiêu |
| **Uniform-v3** (bổ sung) | Giống hệt bản v3, chỉ khác: chọn mục tiêu đều và chọn toán tử đều. Đây là so sánh sạch nhất, nhưng được thêm **sau khi** đã xem kết quả seed 2000–2019, nên chỉ là phân tích bổ sung |
| **RFUZZ** | Fuzzing có phản hồi coverage: corpus, hàng đợi FIFO, năng lượng đều (20 đột biến/seed), đột biến mức bit/khối |
| **DirectFuzz** | Hàng đợi ưu tiên theo khoảng cách tới bin chưa phủ (trên đồ thị phụ thuộc), năng lượng theo khoảng cách có annealing, chuyển sang chọn seed ngẫu nhiên sau 10 lượt không tăng coverage |

Lưu ý: RFUZZ và DirectFuzz là **bản chuyển thể**, dùng functional coverage làm phản hồi thay vì mux toggle, không dùng mã gốc.

### 7.2 Phương pháp đề xuất (bản v3): 3 ý

**Ý 1: Chọn bin mục tiêu theo độ khó.**

Mỗi bin `b` có thể khai báo **tiền điều kiện**. Ví dụ `cnt_32` cần `cnt_31`, `op_pushpop@full` cần `cnt_32`. Các quan hệ này tạo
thành **đồ thị phụ thuộc trạng thái**. Với mỗi bin chưa phủ:
- **Near-miss** `n_b`: số lần test nhắm `b` đã tới được tiền điều kiện mà vẫn trượt `b`. Nhiều thì bin khó (hoặc unreachable).
- **Độ sâu** `d(b)`: còn cách tổ tiên đã phủ gần nhất bao nhiêu bước. Bin biên có `d = 0`.
- **Giá trị mở khóa**: `1 + số bin chưa phủ phụ thuộc vào b` (bin "cửa ngõ" như `cnt_32` mở ra cả chục bin).
- Điểm = `p̃_b × (1 + mở khóa) × 0,5^d(b)`, với `p̃_b` rút từ Beta(1, 1 + n_b). Chọn bin có điểm cao nhất.

Bản v2 chỉ nhắm bin biên (tương đương phạt độ sâu tuyệt đối). Vòng v2 cho thấy lọc cứng như vậy làm chậm FIFO và UART, nên v3
đổi sang phạt mềm 0,5^d.

Vì sao **Thompson sampling** với **phân phối Beta**? Ta không biết `p_b` chính xác. Beta(1, 1+n_b) là "niềm tin" về `p_b`: chưa thử
thì rộng, thử nhiều mà trượt thì dồn về 0. Mỗi lần chọn ta **rút ngẫu nhiên** một giá trị từ niềm tin đó, nên bin chưa thử nhiều vẫn
có cơ hội (*khám phá*), bin tốt được chọn nhiều (*khai thác*). Hình dung chọn quán ăn: quán quen ngon thì hay đi, thỉnh thoảng thử quán mới.

**Ý 2: Tái dùng tiền tố.**

Nếu đã có test cũ chạm bin nguồn `a` ở chu kỳ 412, lấy **đúng 412 chu kỳ đầu** (tiền tố), rồi nối phần sau mới (sinh theo knob
hoặc đột biến). Ở bản v3, `a` là chính `b*` nếu đã có test chạm nó, nếu chưa thì là **bin hiếm nhất đã phủ** (không phải tiền điều
kiện của `b*`; điều này đã được tinh chỉnh trên seed 100–111 vì cho kết quả tốt hơn). Chu kỳ 412 tìm bằng **tìm kiếm nhị phân**
trên trace có sẵn, khoảng 11 lần tính coverage cho test 2000 chu kỳ, **không mô phỏng lại**, vì DUT **nhân quả**.

**Ý 3: Bandit chọn cách sinh test.**

4 **toán tử**: `randknob` (knob ngẫu nhiên), `knobopt` (knob học được hay chạm bin này hoặc bin nguồn), `mut_havoc` (đột biến
các trường input sau điểm cắt), `mut_suffix` (tiền tố + phần sau sinh theo knob). **Multi-armed bandit**: mỗi toán tử là một tay quay,
thưởng = "test có tạo bin mới không". Thompson sampling có **chiết khấu** γ = 0,98.

Knob chỉ điều chỉnh **trường điều khiển** (tỉ lệ push/pop, ngưỡng, độ dài chờ ack...), dữ liệu sinh ngẫu nhiên, nên test luôn là
chuỗi giao dịch hợp lệ (cùng tinh thần sinh theo văn phạm của MPFuzz).

**Hai biến thể đã thử:** UCB1 thay Thompson; và thưởng near-miss (thưởng 0,3 × tỉ lệ tiền điều kiện đạt được khi chưa có bin mới).
Cả hai **không tốt hơn** Thompson, nên không đưa vào bản chính.

### 7.3 Ablation: bỏ từng phần

| Tên | Bỏ gì |
|---|---|
| Abl-noDiff | chọn mục tiêu đều (không độ khó, không độ sâu, không mở khóa), giữ bandit toán tử và tiền tố |
| Abl-noDeps | bỏ phạt độ sâu và giá trị mở khóa, giữ near-miss và bandit |
| Abl-noBandit | chọn mục tiêu tham lam (trung bình thay vì rút mẫu) **và** chọn toán tử đều. Đổi hai thứ cùng lúc nên không tách được phần nào gây chênh |
| Abl-noPrefix | cắt tiền tố ngẫu nhiên (50–100% độ dài) thay vì đúng tại bin nguồn |
| Proposed-v2 | bản trước, để so v3 với v2 |

---

## 8. Thí nghiệm và cách đọc kết quả

### 8.1 Thiết lập
- 3 IP × 13 cấu hình × 20 seed, mỗi lần 600.000 chu kỳ.
- **Seed tinh chỉnh (100–119) tách khỏi seed đánh giá (2000–2019).** Bản v3 được chốt trên seed 100–111 rồi mới chạy 2000–2019.
- Lịch sử cần khai khi bảo vệ: đã có hai vòng đánh giá trước (seed 0–9 bản v1, seed 1000–1019 bản v2). Phương pháp được thiết kế lại
  sau khi xem vòng v2, nên hai bộ seed đó đã là "đã xem", và bộ lỗi cấy không còn giữ kín theo nghĩa chặt.

### 8.2 Các chỉ số
- **Đạt 100% (seed):** bao nhiêu trong 20 lần chạy phủ hết bin reachable.
- **Chu kỳ tới 95% / 100% (trung vị):** càng nhỏ càng tốt. Dùng **trung vị** vì có lần "không đạt" và kết quả lệch.
- **Bin còn thiếu (TB)**, **lỗi bắt được**, **chu kỳ tới lỗi sâu**.

### 8.3 Kết quả chính (seed 2000–2019)

| IP: đạt 100% / chu kỳ tới 100% | CRT | RFUZZ | DirectFuzz | Uniform | Uniform-v3 | **Đề xuất** |
|---|---|---|---|---|---|---|
| FIFO | 0/20 | 0/20 | 0/20 | 8/20 / không đạt | 8/20 / không đạt | **17/20 / 408k** |
| Cache | 0/20 | 0/20 | 0/20 | 18/20 / 243k | 16/20 / 266k | **18/20 / 169k** |
| UART | 0/20 | 0/20 | 0/20 | 18/20 / 309k | 19/20 / 351k | **20/20 / 270k** |

Lỗi sâu: CRT, RFUZZ, DirectFuzz bắt khoảng 1/3 lỗi sâu trên FIFO và cache, khoảng 2/3 trên UART. Uniform và Đề xuất bắt gần đủ.

### 8.4 Đọc biểu đồ `coverage_curves.png`
- Trục ngang: số chu kỳ đã mô phỏng. Trục dọc: % bin reachable đã phủ.
- Đường là **trung vị** của 20 seed, dải mờ là **khoảng tứ phân vị**.
- CRT/RFUZZ/DirectFuzz **nằm ngang** dưới 100% (đuôi dài). Uniform và Đề xuất lên tới 100%.

### 8.5 Ý nghĩa thống kê
- **Mann-Whitney U:** kiểm định phi tham số, **p-value** là xác suất thấy chênh lệch như vậy *nếu hai phương pháp như nhau*. p < 0,05 là có ý nghĩa.
- **A12:** xác suất một lần chạy của Đề xuất nhanh hơn một lần chạy của baseline. 0,5 là ngang, ≥ 0,71 là hiệu ứng lớn.

Đọc `STATS.md`:
- So với CRT/RFUZZ/DirectFuzz: p < 10⁻⁶, A12 0,93–1,00 trên cả 3 IP. **Chắc chắn tốt hơn.**
- So với Uniform: FIFO p = 0,0015 (A12 0,79, sau hiệu chỉnh Holm 0,0044) **có ý nghĩa**; cache p = 0,15, UART p = 0,16 **chưa**.
- So với Uniform-v3 (bổ sung): FIFO p = 0,002, UART p = 0,021 có ý nghĩa; cache p = 0,15 chưa.
- Nhưng **Abl-noDiff** (chọn mục tiêu đều mà vẫn giữ bandit toán tử) **ngang** Đề xuất trên cả 3 IP (thậm chí 20/20 trên FIFO).
  Ghép hai điều này: phần thắng Uniform-v3 đến từ **bandit toán tử**, không phải từ chọn mục tiêu theo độ khó.
- Abl-noBandit kém hơn có ý nghĩa trên FIFO (p = 0,016); Abl-noPrefix kém hơn có ý nghĩa trên cache (p = 0,024).
- Abl-noDeps, UCB1, near-miss: không khác biệt có ý nghĩa.

### 8.6 Nên nói gì, không nên nói gì

| Được nói | Không được nói |
|---|---|
| "Chọn mục tiêu + sinh có cấu trúc đóng coverage, còn CRT và fuzzing mức bit thì không" | "Phương pháp tốt hơn mọi phương pháp" |
| "Trên FIFO nhanh hơn chọn mục tiêu đều có ý nghĩa thống kê" | "Nhanh hơn uniform trên cả 3 IP" |
| "Bandit toán tử và cắt tiền tố có đóng góp đo được" | "Chọn mục tiêu theo độ khó tốt hơn chọn đều" (Abl-noDiff ngang) |
| "Đồ thị phụ thuộc ở dạng phạt mềm không còn gây hại, nhưng chưa chứng minh có ích" | "Đồ thị phụ thuộc là chìa khóa" |
| "Coverage cao hơn đi kèm bắt nhiều lỗi sâu hơn **so với CRT**" | "Coverage cao hơn nghĩa là bắt lỗi tốt hơn" |
| "Trên 3 IP mã nguồn mở, phương pháp có hướng vẫn đóng coverage còn CRT/fuzzing thì không" | "Đề xuất thắng Uniform trên IP mã nguồn mở" (p = 0,90 / 0,21 / 0,72) |

### 8.7 Kết quả trên IP mã nguồn mở (seed 3000–3019)

| IP | Đề xuất đạt 100% | Uniform đạt 100% | CRT/RFUZZ/DirectFuzz | Đề xuất vs Uniform |
|---|---|---|---|---|
| UART_OSS (3M chu kỳ) | 19/20 | 18/20 | 0/20 | p = 0,90 |
| FIFO_OSS (600k) | 20/20 | 20/20 | 0/20 | p = 0,21 |
| CACHE_OSS (600k) | 18/20 | 20/20 | 0/20 | p = 0,72 |

Cách đọc: "có hướng thắng không hướng" lặp lại được trên IP người khác viết; "đề xuất thắng chọn đều" thì không.
Có một lỗi sâu không ai bắt được (FIFO_OSS BUG_10) và ba lỗi "sâu" của cache_oss thật ra dễ (CRT bắt ở mọi seed, trung vị 1,5k–6k chu kỳ).
Ngoài ra tìm được một hành vi đáng chú ý của `uart_rx.v` gốc: đọc byte cũ đúng chu kỳ byte mới đến vẫn bật overrun.

Trung thực về giới hạn là điểm cộng khi bảo vệ.

---

## 9. Hạn chế (threats to validity)

1. **IP nhỏ.** Đã thêm 3 IP mã nguồn mở, nhưng vẫn là IP cỡ nhỏ; kết quả có thể khác trên thiết kế lớn.
   Coverage plan của IP mã nguồn mở viết sau khi đọc tài liệu (trước RTL); lỗi cấy viết sau khi đọc RTL.
   2 bin unreachable của cache_oss chưa chứng minh formal.
2. **Lỗi cấy thủ công**, không có lỗi thật. Lỗi sâu do chính mình thiết kế nên có nguy cơ thiên vị.
3. **Đồ thị phụ thuộc do người viết coverage plan khai báo**, tốn công và có thể sai. (Hướng mở: tự học từ dữ liệu.)
4. **RFUZZ/DirectFuzz là bản chuyển thể**, dùng functional coverage chứ không phải mux toggle, không dùng mã gốc.
   So với công cụ gốc có thể khác.
5. **UVM chạy chính trên Verilator**; trên simulator thương mại mới kiểm chéo trên ModelSim SE-64 2020.4 (50 test mỗi IP, bản đúng) và chạy một lần đóng coverage (Proposed, seed 2000) trên 3 IP; bản đúng + 36 lỗi cấy và % covergroup cũng trùng Python trên ModelSim. Thí nghiệm 20 seed chạy trên luồng Python (nhanh hơn);
   qua UVM đã chạy lại 20 seed trên 3 IP tự viết: ModelSim 7 phương pháp (420/420 trùng), Verilator 6 phương pháp (360/360 trùng); phần còn lại của thí nghiệm chưa chạy lại.
6. **20 seed** là ít cho các khác biệt nhỏ. Cần thêm seed để kết luận chắc về FIFO/UART.
7. Đã có ba vòng đánh giá (seed 0–9, 1000–1019, 2000–2019); phương pháp được sửa sau mỗi vòng (tinh chỉnh trên seed riêng). Vẫn có nguy cơ phương pháp "hợp" với 3 IP này, và kết quả so với Uniform đổi IP giữa v2 (cache) và v3 (FIFO), nên chưa ổn định.
8. Uniform-v3 được thêm sau khi xem kết quả vòng cuối.

---

## 10. Câu hỏi thầy có thể hỏi và gợi ý trả lời

**Q1. Functional coverage khác code coverage thế nào? Vì sao không dùng code coverage?**
Code coverage đo cấu trúc code (dòng, nhánh), functional coverage đo tình huống theo đặc tả. 100% code coverage vẫn có thể chưa thử
"push+pop khi đầy". M19 yêu cầu functional coverage do người dùng định nghĩa.

**Q2. Em có dùng UVM không? Sao thuật toán lại viết bằng Python?**
Có. Thư mục `uvm/` là môi trường UVM gồm sequence, driver, monitor, scoreboard và covergroup cho 3 IP. Thuật toán chọn mục tiêu
và bandit viết bằng Python vì cần thống kê và lưu trữ test linh hoạt; Python sinh stimulus ra file, sequence UVM đọc file đó và
coverage của UVM được trả lại cho Python. Em đã chạy trên Verilator 5.054 + UVM 2020: kết quả trùng với luồng Python trên
3 IP và 36 bản lỗi, và phương pháp đề xuất điều khiển UVM đóng 100% coverage. Thí nghiệm 20 seed chạy trên luồng Python vì
nhanh hơn 15–70 lần. Em đã chạy lại môi trường UVM trên ModelSim SE-64 2020.4 với 50 test mỗi IP và kết quả cũng trùng; phương pháp đề xuất điều khiển UVM trên ModelSim cũng đóng 100% coverage trên 3 IP với đường coverage trùng hệt Verilator (seed 2000); em chưa chạy trên Questa.

**Q2b. Vì sao có hai bản coverage (Python và SV)? Lỡ hai bản khác nhau thì sao?**
Bản Python cho thí nghiệm nhanh, bản SV là covergroup chuẩn của UVM. `uvm/crosscheck_uvm.py` kiểm từng test, từng bin: hai bản
phải ra cùng danh sách bin, nếu khác script báo lỗi.

**Q3. Bin unreachable xử lý thế nào? Làm sao biết nó thật sự unreachable?**
Chứng minh bằng k-induction (Yosys + Z3): base case và bước quy nạp đều PASS. Em có thử assertion sai để chắc công cụ không PASS bừa.
Báo cáo tách riêng 7 bin này, và % coverage tính trên bin reachable.

**Q4. Phương pháp có biết trước bin nào unreachable không?**
Không. Phương pháp coi mọi bin như nhau. Bin unreachable bị hạ ưu tiên *tự động* vì nhắm nhiều lần mà thất bại nên `p_b` giảm.
Danh sách unreachable chỉ dùng khi **tính điểm** kết quả.

**Q5. Uniform target khác Đề xuất ở đâu? Vì sao dùng nó làm baseline?**
Đề M19 yêu cầu baseline này. Baseline Uniform chính chạy trên bộ máy bản v2 nên khác v3 ở nhiều điểm (lọc bin biên, bin nguồn,
bandit toán tử), không chỉ cách chọn mục tiêu. Vì vậy em bổ sung Uniform-v3 (chỉ khác cách chọn mục tiêu và toán tử) và biến thể
Abl-noDiff (chỉ khác cách chọn mục tiêu). Kết quả: Abl-noDiff ngang Đề xuất, nên phần hơn Uniform đến từ bandit toán tử và bộ máy v3,
chưa phải từ điểm độ khó. Uniform-v3 được thêm sau khi xem kết quả, em ghi rõ trong báo cáo.

**Q6. Vì sao RFUZZ/DirectFuzz kém vậy? Có bất công không?**
Đột biến mức bit phá cấu trúc giao dịch (ví dụ bật flush 50% số chu kỳ). R66 cũng nêu vấn đề này, đó là lý do họ dùng văn phạm.
Bản chuyển thể đã có hàng đợi FIFO (RFUZZ), hàng đợi ưu tiên + chuyển ngẫu nhiên sau 10 lượt (DirectFuzz), nhưng vẫn dùng functional
coverage làm phản hồi thay vì mux toggle và không dùng mã gốc. Em ghi rõ trong phần hạn chế.

**Q7. Thompson sampling là gì, sao không chọn bin dễ nhất hay khó nhất? Sao không dùng UCB1?**
Chọn dễ nhất thì bỏ đói bin khó; chọn khó nhất thì tốn ngân sách vào bin unreachable. Thompson rút ngẫu nhiên theo niềm tin hiện tại:
bin chưa chắc chắn vẫn được thử, bin thất bại nhiều ít được chọn. Em có thử UCB1 (chỉ số trung bình + độ bất định) làm biến thể,
kết quả không khác biệt có ý nghĩa, nên giữ Thompson vì đơn giản và tự nhiên với phần thưởng 0/1. Phải nói thêm: ở mức chọn
**mục tiêu**, chọn đều cũng cho kết quả ngang; nơi bandit có tác dụng rõ là chọn **toán tử**.

**Q8. Tái dùng tiền tố có đúng không? Lỡ trạng thái khác thì sao?**
DUT tất định và nhân quả, reset trước mỗi test. Cùng tiền tố input thì cho cùng trạng thái. Tìm nhị phân trên trace có sẵn, không mô phỏng lại.

**Q9. Ablation cho thấy gì? Có phải thành phần nào cũng có ích?**
Không. Bandit có ích rõ trên FIFO (p = 0,016), cắt tiền tố có ích rõ trên cache (p = 0,024). Bỏ độ khó hay bỏ đồ thị phụ thuộc
không làm kết quả xấu đi có ý nghĩa. Ở bản v2, bỏ đồ thị còn tốt hơn, nên em đã sửa thành phạt mềm ở v3.

**Q10. Coverage cao có nghĩa là bắt lỗi tốt hơn không?**
Không tự động. Em đo riêng bằng 12 lỗi cấy giữ lại. Các phương pháp đóng coverage (Uniform, Đề xuất) bắt gần đủ lỗi sâu, còn CRT/fuzzing
thì sót. Nhưng giữa Uniform và Đề xuất, số lỗi bắt được gần như bằng nhau.

**Q11. Ngân sách 600k chu kỳ chọn thế nào? Có công bằng không?**
Mọi phương pháp cùng ngân sách chu kỳ mô phỏng. Đây là chi phí chính trong thực tế. Thời gian chạy thực
(gồm cả phần Python học và chọn test) cũng được ghi lại trong file kết quả, để xem chi phí học có lấn át không.

**Q12. Sao chỉ 20 seed? p-value 0,08 thì sao?**
Đủ cho khác biệt lớn (CRT, fuzzing, cache). Với khác biệt nhỏ cần nhiều seed hơn. Em không khẳng định kết quả trên FIFO/UART là có ý nghĩa.

**Q13. Seed tinh chỉnh và seed đánh giá là gì?**
Em chỉnh phương pháp chỉ nhìn seed 100+, rồi chạy đánh giá trên seed 2000–2019 chưa từng dùng, để tránh overfit vào seed. Em cũng khai rằng hai vòng trước (0–9, 1000–1019) đã xem và phương pháp được sửa sau vòng 1000–1019.

**Q14. Lỗi cấy chọn thế nào? Có thiên vị không?**
Phân loại theo kiểu lỗi phổ biến (biên, so sánh ngưỡng, handshake, đồng thời, reset/flush, cờ lỗi). Có 3–4 lỗi sâu ở tình huống hiếm.
Thừa nhận: do em thiết kế nên có nguy cơ thiên vị. Hướng khắc phục là dùng mutation testing tự động hoặc lỗi thật từ lịch sử repo.

**Q15. Đóng góp mới so với DirectFuzz là gì?**
DirectFuzz nhắm module cố định, dùng khoảng cách cấu trúc, đột biến mức bit. Em nhắm **từng bin chức năng chọn động**, ước lượng xác suất
đạt bin khi đã có tiền điều kiện, ưu tiên bin mở khóa nhiều bin khác, và tái dùng tiền tố đúng trạng thái. Cần đối chiếu thêm với các
công trình CDG mới nhất trước khi khẳng định tính mới.

**Q16. Mở rộng sau này?**
Tự học đồ thị phụ thuộc từ trace. Dùng BMC/SMT để sinh tiền tố cho bin khó (giống R66). Áp dụng lên IP lớn hơn (AXI, cache nhiều cấp).
Thêm lỗi thật.

---

## 11. Bảng thuật ngữ

| Thuật ngữ | Nghĩa ngắn |
|---|---|
| DUT | Thiết kế đang được kiểm tra |
| Stimulus | Chuỗi input đưa vào DUT |
| Trace | Ghi lại output và tín hiệu theo từng chu kỳ |
| Scoreboard | Bộ so sánh output DUT với mô hình tham chiếu |
| Reference model | Mô hình hành vi đúng, viết đơn giản |
| Functional coverage | Độ phủ các tình huống do kỹ sư định nghĩa |
| Bin | Một tình huống cần phủ |
| Coverage closure | Đạt 100% bin reachable |
| Unreachable bin | Bin không thể đạt do thiết kế |
| CRT | Constrained-random testing: ngẫu nhiên có ràng buộc |
| Knob | Tham số ràng buộc của bộ sinh ngẫu nhiên |
| CDG | Coverage-directed generation: sinh test dựa trên coverage |
| Fuzzing | Đột biến test có sẵn để tìm hành vi mới |
| Corpus | Tập test "thú vị" fuzzer giữ lại |
| Mutation / havoc | Đột biến / đột biến chồng nhiều lần ngẫu nhiên |
| Mux toggle coverage | Coverage tự động: tín hiệu chọn của mux đã lật 0 và 1 |
| Directed fuzzing | Fuzzing ưu tiên tiến tới một mục tiêu |
| Bandit | Bài toán phân bổ lượt chơi giữa nhiều lựa chọn có phần thưởng chưa biết |
| Thompson sampling | Chọn bằng cách rút ngẫu nhiên từ phân phối niềm tin |
| Beta(α, β) | Phân phối cho một xác suất chưa biết, α ứng với số lần thành công, β với số lần thất bại |
| Ablation | Bỏ từng thành phần để đo đóng góp |
| Bug injection / mutant | Cố ý cấy lỗi vào RTL để đánh giá khả năng bắt lỗi |
| BMC | Bounded model checking: kiểm tra mọi khả năng trong k bước |
| k-induction | Chứng minh tính chất đúng mãi mãi bằng quy nạp |
| Mann-Whitney U | Kiểm định so sánh hai nhóm không cần phân phối chuẩn |
| p-value | Xác suất thấy chênh lệch như vậy nếu thực ra không có khác biệt |
| A12 | Xác suất phương pháp A tốt hơn B trong một lần chạy |
| Seed | Hạt giống của bộ sinh số ngẫu nhiên. Cùng seed thì cùng kết quả |
| Backpressure | Bên nhận chậm, bắt bên gửi chờ |
| Write-back / evict / refill | Ghi line dirty về bộ nhớ / đuổi line / nạp line mới vào cache |
| Parity / framing error | Lỗi bit chẵn lẻ / lỗi bit stop trong UART |

---

## 12. Tự chạy để hiểu (khuyến khích)

```bash
git clone https://github.com/tiendangphuoc/m19-coverage-closure && cd m19-coverage-closure
pip install -r requirements.txt            # cần verilator, iverilog, yosys (Linux/WSL)
python core/exp_smoke.py fifo 300000 3     # so sánh nhanh các phương pháp trên FIFO
bash formal/run_formal.sh                  # chứng minh bin unreachable
python tb/crosscheck.py icarus 10          # kiểm chéo testbench SV với Verilator
python uvm/crosscheck_uvm.py 30            # kiểm chéo môi trường UVM (cần cài theo uvm/README.md)
```

Trên Windows có ModelSim: dùng `tb/run_modelsim.do` (xem README). Nên mở `duts/fifo/fifo.v` và `duts/fifo/dut.py`
cạnh nhau, đọc phần `BINS` và hàm `coverage()` để thấy bin được định nghĩa thế nào. Đây là cách nhanh nhất để "thấm".
