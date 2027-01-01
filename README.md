# M19: Sinh stimulus hướng mục tiêu để đóng functional coverage

Thực tập 2 (đồ án môn học, bản thu gọn của đề tài M19 trong danh mục ICSLab, hạn 20/12/2026).

**Câu hỏi:** chọn mục tiêu (coverage bin còn thiếu) theo độ khó và quan hệ phụ thuộc trạng thái, kết hợp
bandit phân bổ ngân sách giữa các toán tử sinh test, có rút ngắn thời gian đóng coverage không?

## Thành phần

| Thư mục | Nội dung |
|---|---|
| `duts/fifo`, `duts/cache`, `duts/uart` | 3 IP tự viết (Verilog), lỗi cấy `BUG_1..BUG_12` (`ifdef`), mô hình tham chiếu + scoreboard, coverage plan cố định, bộ sinh stimulus có ràng buộc (`dut.py`) |
| `duts/uart_oss`, `duts/fifo_oss`, `duts/cache_oss` | **3 IP mã nguồn mở** (RTL gốc giữ nguyên trong `upstream/`): UART AXI-Stream và `axis_fifo` của Alex Forencich (MIT), instruction cache của lõi Ibex/lowRISC (Apache-2.0). Mỗi IP có wrapper môi trường, 12 lỗi cấy, scoreboard, coverage plan chốt trước khi đọc RTL. Xem `docs/IP_MA_NGUON_MO.md` |
| `core/` | harness Verilator, runner, đánh giá lỗi cấy, thí nghiệm, tổng hợp, biểu đồ |
| `methods/strategies.py` | CRT, Uniform target, RFUZZ và DirectFuzz (tái hiện rút gọn), phương pháp đề xuất và các ablation |
| `uvm/` | **môi trường SystemVerilog/UVM**: agent (driver, monitor), scoreboard SV, covergroup SV cho 3 IP; thuật toán Python điều khiển stimulus vào UVM (xem `uvm/README.md`) |
| `tb/` | testbench SystemVerilog đơn giản cho **ModelSim/Questa** (và Icarus), script `.do`, kiểm tra chéo |
| `sim/` | **script chạy mô phỏng**: `install.sh`, `setup.sh`, `Makefile` (smoke, full, tb trên ModelSim/Icarus, formal, UVM); hướng dẫn `sim/README.md` |
| `formal/` | chứng minh các bin unreachable bằng k-induction (yosys + yosys-smtbmc + z3) |
| `results/` | kết quả JSON, `SUMMARY.md`, `STATS.md`, `coverage_curves.png` |
| `docs/` | kế hoạch, related work, hướng dẫn hiểu đồ án, báo cáo (`docs/report/`: `make_data.py` gom số liệu, `build_report.js` sinh file Word) |

## Phương pháp đề xuất

1. **Chọn mục tiêu (bản v3):** xét mọi bin chưa phủ. Điểm = p_b × (1 + số bin chưa phủ phụ thuộc vào b) × 0,5^d(b),
   với p_b ~ Beta(1, 1 + số lần nhắm b đã đạt tiền điều kiện mà vẫn trượt) (Thompson sampling), d(b) là độ sâu trên đồ thị phụ thuộc.
   (Bản v2 chỉ nhắm bin biên, tức bin có mọi tiền điều kiện đã phủ.)
2. **Tái dùng tiền tố theo trạng thái:** lấy test từng đạt bin nguồn (v3: bin hiếm nhất đã phủ), cắt đúng tại chu kỳ đạt nó
   (tìm nhị phân trên trace, DUT nhân quả), rồi nối hậu tố sinh theo ràng buộc học được hoặc havoc.
3. **Bandit:** Thompson sampling có chiết khấu chọn giữa 4 toán tử (random knob, knob tối ưu cho mục tiêu, havoc, nối hậu tố).

## Chạy

**Cách dễ nhất: dùng thư mục `sim/`** (hướng dẫn từng bước cho Windows/WSL và Linux ở `sim/README.md`):

```bash
bash sim/install.sh        # một lần: Verilator, Icarus, Yosys, venv Python
source sim/setup.sh        # mỗi terminal: dò công cụ (cả ModelSim), in bảng trạng thái
cd sim
make smoke                 # kiểm nhanh ~1 phút -> TB_RESULT: PASS
make full                  # thí nghiệm chính (13 phương pháp x 20 seed x 3 IP) -> results/local/
make tb-all                # testbench SV trên ModelSim cho 3 IP (SIM=icarus nếu không có ModelSim)
make wave IP=fifo          # dump waveform 1 test (ModelSim: WLF + VCD; SIM=icarus: VCD), vẽ sim/out/fifo/wave.png
make wave-view IP=fifo     # mở wave.wlf trong cửa sổ Wave của ModelSim
```

Các lệnh Python gốc bên dưới vẫn dùng được trực tiếp.

```bash
pip install -r requirements.txt         # cần thêm: verilator (>=5), iverilog, yosys
# Lưu ý: dùng z3 của gói pip z3-solver. Bản z3 4.8.12 của apt (Ubuntu 24.04) bị treo ở bước BMC của FIFO.
python core/exp_smoke.py cache 600000 5  # chạy nhanh (seed tinh chỉnh 100+)
python core/exp_full.py 20 600000 "" 2000  # thí nghiệm chính (seed đánh giá 2000-2019; vòng v2 ở results/v2_seed1000)
python core/summarize.py && python core/plots.py
bash formal/run_formal.sh               # chứng minh bin unreachable
# IP mã nguồn mở (seed đánh giá 3000-3019; UART mở dùng ngân sách 3M chu kỳ vì 1 khung dài 80-640 chu kỳ)
METHODS=CRT,Uniform,RFUZZ,DirectFuzz,Proposed,Abl-noDiff,Abl-noDeps,Abl-noBandit,Abl-noPrefix,Uniform-v3 \
  python core/exp_full.py 20 3000000 uart_oss 3000
METHODS=... python core/exp_full.py 20 600000 fifo_oss,cache_oss 3000
python core/tail_bins.py fifo,cache && python core/tail_report.py   # bin đuôi (bổ sung sau chấm thử)
python core/exp_mechanism.py 2           # thí nghiệm cơ chế chốt trước, seed 6000-6019 (docs/KIEM_DINH_CO_CHE.md)
python duts/uart_oss/strip_bugs.py      # bỏ khối ifdef BUG_n -> phải trùng từng byte với RTL gốc upstream/
```

### SystemVerilog/UVM

Thư mục `uvm/` là môi trường UVM đặt **bên cạnh** luồng Python (giả định: thêm lớp UVM, không thay thế
luồng cũ). Python sinh stimulus, UVM áp stimulus qua sequence/driver, scoreboard và covergroup viết bằng
SystemVerilog, coverage của UVM được đưa ngược lại cho thuật toán chọn mục tiêu.

Đã chạy thật trên Verilator 5.054 + UVM 2020-3.1 (bản cho Verilator): trace, kết quả scoreboard và danh sách
bin của UVM trùng với luồng Python trên 3 IP, bản đúng và 36 bản lỗi cấy; phương pháp đề xuất điều khiển UVM
đóng 100% coverage trên cả 3 IP với đường coverage trùng hệt luồng gốc (cùng seed). Đã chạy lại trên
ModelSim SE-64 2020.4 (12/12/2026, 50 test mỗi IP, bản đúng: scoreboard, bin coverage và trace trùng Python/Verilator), lệnh `cd sim && make uvm-msim-all`;
và phương pháp đề xuất (seed 2000, ngân sách 600.000 chu kỳ) điều khiển UVM trên ModelSim đóng 100% bin reachable trên cả 3 IP, đường coverage trùng hệt luồng Verilator cùng seed (`make uvm-msim-closure-all`); và kiểm chéo lỗi cấy trên ModelSim (`make uvm-msim-bugs`, 30 test, 3 IP × (bản đúng + 12 lỗi) = 39 biến thể): trace, scoreboard và danh sách bin đều trùng Python/Verilator ở cả 39 biến thể, và % covergroup SV bằng giá trị tính từ bin Python ở bản đúng (`make uvm-msim-bugs`), hướng dẫn `uvm/CHAY_MODELSIM.md`; thí nghiệm nhiều seed qua UVM (Proposed + 5 baseline, 3 IP): bản đủ 20 seed (2000-2019, 360 lần chạy) đã chạy trên cả Verilator 5.054 (`make uvm-multiseed`, `results/uvm_vl/SUMMARY.md`) và ModelSim SE-64 2020.4 (`make uvm-msim-multiseed NS=20`, `results/uvm_msim/SUMMARY.md`), mỗi bên đường coverage trùng Verilator gốc 360/360 và trùng số liệu báo cáo 360/360.
Chưa chạy trên Questa/VCS/Xcelium. Chi tiết và lệnh chạy: `uvm/README.md`, log: `results/uvm/`.

```bash
bash uvm/setup_tools.sh ~/m19-tools && export UVM_VERILATOR=~/m19-tools/verilator-5.054/bin/verilator UVM_HOME=~/m19-tools/uvm
python uvm/crosscheck_uvm.py 30 --bugs
python uvm/run_closure_uvm.py fifo Proposed 2000 600000
SIM_BACKEND=uvm python core/exp_smoke.py fifo 200000 2
```

### ModelSim / Questa (testbench đơn giản, không UVM)

Testbench `tb/tb_top.sv` đọc stimulus (text) do Python sinh và ghi trace; scoreboard và coverage chạy trong
Python trên trace đó, nên kết quả trùng khớp từng bit với luồng Verilator (`python tb/crosscheck.py icarus`
đã kiểm: 3 IP, golden và 36 mutant đều trùng). Trên ModelSim SE-64 2020.4 (`make crosscheck SIM=modelsim`, 31/12/2026): 3 IP, bản đúng và 36 mutant đều trùng Verilator.

```bash
# chạy toàn bộ vòng lặp phương pháp bằng ModelSim (vlog/vsim trong PATH)
SIM_BACKEND=modelsim python core/exp_smoke.py uart 200000 3
# hoặc chạy tay một file stimulus
vsim -c -do "do tb/run_modelsim.do fifo stim.txt trace.txt"
```

Lưu ý: ModelSim bản Intel/Starter thường không hỗ trợ `covergroup`, vì vậy testbench này để coverage trong
Python. Bản có covergroup nằm ở `uvm/` (cần simulator hỗ trợ UVM: Verilator >= 5.054 hoặc Questa).

### IP mã nguồn mở

| IP | Nguồn (commit) | Giấy phép | Loại | Bin (unreachable) |
|---|---|---|---|---|
| `uart_oss` | github.com/alexforencich/verilog-uart (`1b867e5`) | MIT | IP giao tiếp | 64 (1, chứng minh k-induction) |
| `fifo_oss` | github.com/alexforencich/verilog-axis, `axis_fifo.v` (`48ff7a7`) | MIT | FIFO điều khiển khung | 60 (4, chứng minh PDR) |
| `cache_oss` | github.com/lowRISC/ibex, `ibex_icache.sv` (`743aa1a`) | Apache-2.0 | cache controller | 45 (2, mới có kết quả giới hạn độ sâu, **chưa** chứng minh không giới hạn) |

Thứ tự làm và những điểm cần đọc cẩn thận (coverage plan viết sau khi đã đọc README/tài liệu của IP, lỗi cấy viết
sau khi đọc RTL, ...) ghi trong `docs/IP_MA_NGUON_MO.md`. Môi trường UVM có thêm FIFO mở (`IP_FIFO_OSS`).

## Giới hạn (so với lộ trình 18 tháng gốc)
- Thí nghiệm chính (20 seed × 14 cấu hình) chạy trên luồng Python + Verilator vì nhanh hơn luồng UVM khoảng 15-70 lần;
  luồng UVM (`uvm/`) cho cùng kết quả trên các lần đã đối chiếu nhưng chưa chạy lại toàn bộ thí nghiệm. Trên ModelSim SE-64 2020.4 đã chạy lại 7 phương pháp × 20 seed × 3 IP tự viết (trùng 420/420); biến thể bandit, ablation, IP mã nguồn mở và vòng 50 seed chưa chạy.
- Coverage plan có hai bản cài đặt (Python `duts/<ip>/dut.py` và SV `uvm/<ip>_cov.svh`), được giữ khớp bằng `uvm/crosscheck_uvm.py`.
- 3 IP tự viết nhỏ; 3 IP mã nguồn mở cũng cỡ nhỏ-vừa. Lỗi cấy thủ công (kể cả trên IP mở), không có lỗi thật từ lịch sử sửa lỗi.
- DirectFuzz là bản tái hiện rút gọn ý tưởng (mutation mức bit/trường input, năng lượng theo khoảng cách trên đồ thị phụ thuộc), không dùng mã gốc.
- Đồ thị phụ thuộc giữa các bin do người viết coverage plan khai báo.

## Hướng luận văn: FPGA DE10-Standard kết hợp bộ giải SAT (`accel/`)

Lõi PicoRV32 cùng bộ sinh test và khối đo coverage 429 bin. FPGA tìm điểm gần trúng, bộ giải tìm giá trị dữ liệu còn thiếu. Mới chạy trong mô phỏng, chưa chạy board.

- `python accel/check.py 150 1`: đối chiếu RTL của FPGA với mô hình bộ giải.
- `python accel/hybrid.py uniform 1 full 60 3`: chạy vòng lặp 60 giây. `python accel/rand.py tuned 11 50`: chỉ chạy ngẫu nhiên.
- `python accel/sim_top.py check`: chạy script điều khiển board với board giả lập.
- Nạp board: `accel/quartus/HUONG_DAN.md`. Số đo: `results/accel/SUMMARY.md`. Đề cương: `docs/proposal_de10/`.

Chạy từ thư mục gốc với `PYTHONPATH=.`.
