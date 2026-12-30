# Môi trường SystemVerilog/UVM cho đồ án M19

Thư mục này là **lớp UVM đặt bên cạnh** luồng Python + Verilator có sẵn (không thay thế nó).
Thuật toán chọn mục tiêu + bandit vẫn viết bằng Python; môi trường UVM nhận stimulus do thuật toán sinh,
áp vào DUT, rồi tự kiểm tra (scoreboard SV) và tự đo coverage (covergroup SV).

## Kiến trúc (giải thích đơn giản)

```
 Python (methods/strategies.py)            Môi trường UVM (uvm/)
 chọn bin mục tiêu + bandit
        │  stim.txt (mỗi chu kỳ 1 word input)
        ▼
  m19_file_test ── m19_file_seq ──► sequencer ──► driver ──► DUT (FIFO / cache / UART)
                                                                │
                                                     monitor ◄──┘  (lấy mẫu input + output mỗi chu kỳ)
                                                        │ analysis port
                         ┌──────────────────────────────┼─────────────────────────┐
                         ▼                              ▼                         ▼
               scoreboard (<ip>_sb.svh)      coverage (<ip>_cov.svh)     trace writer
               mô hình tham chiếu SV         covergroup SV + bin theo    (trace cho Python cắt
               → sb.txt: chu kỳ lỗi          tên coverage plan → cov.txt  tiền tố, như cũ)
        ▲                                               │
        └──────────── bin mới phủ (cov.txt) ────────────┘   (vòng lặp đóng coverage)
```

| File | Vai trò |
|---|---|
| `m19_if.sv` | interface: clock, reset, word input `v`, output `o0..o2`, clocking block cho monitor |
| `m19_item.svh` | transaction = 1 chu kỳ |
| `m19_agent.svh` | sequencer, driver (tự tạo clock, reset mỗi test), monitor, agent |
| `m19_seq.svh` | `m19_file_seq` đọc stimulus từ Python; `m19_rand_seq` ngẫu nhiên có ràng buộc thuần UVM |
| `m19_base.svh` | lớp cơ sở gom mẫu theo test, ghi kết quả scoreboard/coverage ra file |
| `fifo_sb.svh`, `cache_sb.svh`, `uart_sb.svh` | scoreboard: mô hình tham chiếu viết lại bằng SV (port từ `duts/<ip>/dut.py: check`) |
| `fifo_cov.svh`, `cache_cov.svh`, `uart_cov.svh` | covergroup + đánh dấu bin đúng tên trong coverage plan (164 / 66 / 65 bin) |
| `m19_env.svh`, `m19_test.svh`, `m19_pkg.sv`, `m19_top.sv` | env, test (`m19_file_test`, `m19_rand_test`), package, top |
| `crosscheck_uvm.py` | kiểm tra chéo UVM với luồng Python (trace, scoreboard, coverage) |
| `run_closure_uvm.py` | chạy vòng lặp đóng coverage với UVM làm simulator, so với luồng gốc cùng seed |
| `setup_tools.sh` | cài Verilator 5.054 + thư viện UVM |

Ghi chú thiết kế:
- Bin **unreachable** (đã chứng minh bằng formal) không đưa vào covergroup (hoặc đặt `ignore_bins`), nhưng vẫn được đánh dấu theo tên để đối chiếu.
- Mẫu cuối của mỗi test được lấy bằng xung `smp` không kèm cạnh clock, để DUT không đổi trạng thái (giống harness Verilator gốc). Nếu thêm một cạnh clock, bộ nhớ không reset (FIFO RX của UART) sẽ khác và trace lệch.
- Covergroup và danh sách bin theo tên được lấy mẫu từ cùng các giá trị. Phần được đối chiếu tự động với Python là **danh sách bin theo tên**; phần trăm covergroup chỉ in ra trong log UVM.

## Ba yêu cầu tối thiểu

| Yêu cầu | Đáp ứng thế nào |
|---|---|
| Testbench có scoreboard | `<ip>_sb.svh`: mô hình tham chiếu SV so từng chu kỳ, ghi chu kỳ lệch đầu tiên của mỗi test (`+SB=`) |
| Coverage cố định trước thí nghiệm | `<ip>_cov.svh` là bản dịch sang SV của coverage plan đã đóng băng trong `duts/<ip>/dut.py` (164/66/65 bin). Không thêm, bớt hay đổi bin; `crosscheck_uvm.py` kiểm hai bản trùng nhau ở từng test. Bản SV được viết ngày 07/12, sau các vòng thí nghiệm, nên cam kết là "bin không đổi", không phải "mã SV viết trước" |
| Bộ lỗi cấy giữ lại để đánh giá | dùng chính 36 lỗi `BUG_1..BUG_12` trong RTL (`+define+BUG_n` khi biên dịch, `build_uvm(ip, bug)`); chỉ dùng để đánh giá, không dùng khi xây dựng/tinh chỉnh |

## Đã chạy thật những gì (ngày 07/12/2026)

Môi trường: Verilator **5.054** (tự biên dịch từ mã nguồn), UVM **1800.2-2020 3.1** bản cho Verilator
(`github.com/verilator/uvm`, commit `656f20d`), `+define+UVM_NO_DPI`. Log ở `results/uvm/`.

1. `crosscheck_uvm.py 30 --bugs`: 3 IP × (bản đúng + 12 bản lỗi cấy) × 30 test. Kết quả ở `results/uvm/crosscheck_uvm.log`:
   trace UVM trùng từng bit với Verilator gốc, scoreboard SV báo đúng chu kỳ lỗi như Python, danh sách bin SV trùng Python ở từng test (39/39 biến thể).
   30 test này kích hoạt 29/36 lỗi cấy; 7 lỗi còn lại (FIFO 6, 9, 10; cache 9, 10, 11; UART 11) không bị kích hoạt nên chỉ kiểm được là hai scoreboard cùng báo không lỗi.
2. `run_closure_uvm.py <ip> Proposed 2000 600000`: phương pháp đề xuất điều khiển UVM, coverage lấy từ collector SV.
   Cả 3 IP đạt 100% bin reachable, đường coverage **trùng hệt** khi chạy trên luồng gốc với cùng seed (`results/uvm/closure_uvm.log`).
   Chậm hơn luồng gốc khoảng 15 đến 70 lần (mỗi lô là một lần khởi động UVM).
3. `m19_rand_test` (ngẫu nhiên có ràng buộc thuần UVM, không cần Python) chạy được trên 3 IP (`results/uvm/rand_test.log`).

4. **IP mã nguồn mở `fifo_oss`** (`axis_fifo` của Alex Forencich, MIT): thêm nhánh `IP_FIFO_OSS`, gồm
   `tb/io_fifo_oss.svh`, `uvm/fifo_oss_sb.svh` (scoreboard SV mức giao dịch) và `uvm/fifo_oss_cov.svh` (covergroup, 56 bin reachable).
   `crosscheck_uvm.py 30 fifo_oss --bugs` kiểm bản đúng + 12 bản lỗi (`results/uvm/crosscheck_uvm_fifo_oss.log`), và
   `run_closure_uvm.py fifo_oss Proposed 3000 600000` cho đường coverage qua UVM (`results/uvm/closure_uvm_fifo_oss.log`).
   Kết quả: 13/13 biến thể trùng khớp; closure đạt 100% tại 6.400 chu kỳ, trùng hệt luồng gốc.
   UART và icache mã nguồn mở chưa có nhánh UVM (chỉ chạy trên luồng Verilator + Python).

5. **ModelSim SE-64 2020.4** (12/12/2026, máy Windows + WSL, `make uvm-msim-all`): FIFO, cache, UART, mỗi IP 50 test
   ở bản đúng, UVM 1.2 biên dịch sẵn của bản cài. Cả 3 IP `UVM_RESULT: PASS`: scoreboard SV == Python, danh sách bin
   SV == Python từng test, trace ModelSim == Verilator từng bit. Cần 4 chỉnh sửa không đổi chức năng: `check()` đổi
   thành `ref_check()` (trùng `uvm_component::check()` của UVM 1.2), `vsim -nodpiexports` (bản cài không kèm gcc,
   lỗi vsim-7019), khai báo `tsh_full` trong `uart.v` trước khi dùng, thông báo log tiếng Việt không dấu.
6. **Đóng coverage qua UVM trên ModelSim** (12/12/2026, `make uvm-msim-closure-all`, Proposed seed 2000, 600.000 chu kỳ):
   FIFO 161/161 tại 265.266 chu kỳ (78 s), cache 64/64 tại 198.008 (43 s), UART 63/63 tại 280.711 (36 s);
   đường coverage trùng hệt luồng Verilator cùng seed (`UVM_RESULT: PASS` cả 3 IP).
7. **Lỗi cấy + % covergroup trên ModelSim** (12/12/2026, `make uvm-msim-bugs`): 30 test, 3 IP × (bản đúng + 12 lỗi) = 39 biến thể,
   `TẤT CẢ TRÙNG KHỚP` (trace, scoreboard, bin theo tên); % covergroup ModelSim == tính từ bin Python (`uvm/cg_expect.py`):
   FIFO [100, 100, 53.1, 92.3], cache [100, 100, 92.0, 83.3], UART [97.0, 100, 100, 100]. 7 lỗi không bị kích hoạt, giống Verilator.
   Chưa chạy trên ModelSim: `fifo_oss` (thí nghiệm 20 seed: xem mục 8, 9).
8. **Nhiều seed, Proposed + 5 baseline qua UVM trên Verilator 5.054** (12/12/2026, `make uvm-multiseed NS=20 JOBS=4`,
   `uvm/run_multiseed_uvm.py`): Proposed, CRT, CRT-RandKnob, Uniform, RFUZZ, DirectFuzz × seed 2000-2019 × 3 IP = 360 lần
   chạy, coverage lấy từ collector SV. Đường coverage trùng hệt luồng Verilator gốc cùng seed 360/360, chu kỳ tới 100% và
   bin phủ cuối trùng `results/<ip>.json` (số liệu trong báo cáo) 360/360. Bảng ở `results/uvm_vl/SUMMARY.md`.
9. **Nhiều seed trên ModelSim SE-64 2020.4** (13/12/2026, `make uvm-msim-multiseed NS=20`): 6 phương pháp trên ×
   seed 2000-2019 × 3 IP = 360 lần chạy. Đường coverage trùng Verilator gốc 360/360, chu kỳ tới 100% và bin cuối trùng
   báo cáo 360/360 (`MULTISEED_RESULT: PASS`). Bảng ở `results/uvm_msim/SUMMARY.md`. Tổng 88,09 giờ cộng dồn các lần chạy, trong đó
   4 lần cache/RFUZZ (seed 2015-2018) mỗi lần ~15,6 giờ (nhiều khả năng máy tạm dừng); 356 lần còn lại 25,6 giờ.
   Trước đó đã chạy bản rút gọn 2 seed (`make uvm-msim-multiseed-quick`, 36/36 trùng, 1,35 giờ).
   Bổ sung 31/12/2026: Uniform-v3 × 20 seed × 3 IP, 60/60 trùng; tổng ModelSim 420/420 (log ở `results/uvm_msim/log/`).

**Chưa chạy:** Questa, VCS, Xcelium. ModelSim bản Intel/Starter không chạy được UVM.
Thí nghiệm chính (20 seed × 14 cấu hình) vẫn chạy trên luồng Python + Verilator vì nhanh hơn nhiều;
kết quả mục 1, 2 và 8 cho thấy hai luồng cho cùng kết quả trên các lần đã chạy.

## Cách chạy

```bash
bash uvm/setup_tools.sh ~/m19-tools          # một lần: build Verilator 5.054 (khoảng 15-20 phút) + tải UVM
export UVM_VERILATOR=~/m19-tools/verilator-5.054/bin/verilator UVM_HOME=~/m19-tools/uvm

python uvm/crosscheck_uvm.py 30              # bản đúng, 3 IP (mỗi IP biên dịch UVM lần đầu khoảng 2 phút)
python uvm/crosscheck_uvm.py 30 fifo --bugs  # thêm 12 bản lỗi cấy
python uvm/run_closure_uvm.py uart Proposed 2000 600000
python uvm/crosscheck_uvm.py 30 fifo_oss --bugs   # IP mã nguồn mở axis_fifo
SIM_BACKEND=uvm python core/exp_smoke.py fifo 200000 2   # vòng lặp của mọi phương pháp chạy với UVM làm simulator (đánh giá lỗi cấy vẫn dùng Verilator)

# chạy tay file thực thi UVM đã biên dịch (build/uvm_<ip>_golden/Vm19_top)
build/uvm_fifo_golden/Vm19_top +STIM=stim.txt +TRACE=trace.txt +SB=sb.txt +COV=cov.txt
build/uvm_fifo_golden/Vm19_top +UVM_TESTNAME=m19_rand_test +NTESTS=20 +NCYC=1000
```

Trên ModelSim SE/DE hoặc Questa (chưa chạy thử): xem **`uvm/CHAY_MODELSIM.md`**. Tóm tắt:

```bash
MODELSIM_DIR=/mnt/c/modeltech64_2020.4/win64 source sim/setup.sh   # WSL + ModelSim cho Windows
cd sim && make uvm-msim IP=fifo          # -> UVM_RESULT: PASS
# hoặc trong Transcript của ModelSim, đứng ở sim/:  do ../uvm/run_uvm.do fifo rand gui
```

`uvm/run_uvm.do` dùng thư viện UVM 1.2 biên dịch sẵn của bản cài (`<cài đặt>/uvm-1.2`, DPI dựng sẵn, không cần trình biên dịch C). Hai công tắc cho bản simulator
thiếu tính năng: `+define+M19_NO_CG` bỏ covergroup (danh sách bin theo tên vẫn ghi ra `cov.txt`) và
`+define+M19_NO_RAND` cho `m19_rand_test` sinh bằng `$urandom` thay vì `randomize()`.
