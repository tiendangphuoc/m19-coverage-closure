# Chạy môi trường UVM trên ModelSim

Máy cần **ModelSim SE/DE hoặc Questa** (có class và UVM). Ví dụ `C:\modeltech64_2020.4` (ModelSim SE-64 2020.4,
có sẵn UVM 1.2). Bản **ModelSim Intel Starter** (trong `C:\intelFPGA_lite`) không chạy được UVM; bản đó chỉ dùng cho `make tb`.

## Cách 1. Từ WSL, một lệnh (nên dùng)

```bash
cd /mnt/d/Master/DA2/m19-coverage-closure
git pull
MODELSIM_DIR=/mnt/c/modeltech64_2020.4/win64 source sim/setup.sh
cd sim
make uvm-msim IP=fifo
```

Đạt khi dòng cuối là `UVM_RESULT: PASS`. Lần đầu lâu hơn khoảng 1 phút vì phải biên dịch thư viện UVM.

Các lệnh khác:

```bash
make uvm-msim-all                   # cả 3 IP: fifo, cache, uart
make uvm-msim IP=cache BUG=BUG_3    # bản có lỗi cấy BUG_3
make uvm-msim IP=uart N=100         # 100 test thay vì 50
```

Một lần `make uvm-msim` làm 3 việc: Python sinh stimulus (`sim/out/uvm_<ip>/stim.txt`), ModelSim chạy UVM
(`uvm/run_uvm.do`) và ghi `trace.txt`, `sb.txt`, `cov.txt`, rồi `uvm/check_uvm_out.py` so với Python:

```
fifo: 50 test, ... chu kỳ
  1. scoreboard SV == Python: True  (SV báo 0/50 test lệch mô hình)
  2. coverage SV == Python:   True  (.../161 bin reachable)
  3. trace ModelSim == Verilator: True
  4. % covergroup SV == tính từ bin Python: True  (SV [...], Python [...])
UVM_RESULT: PASS
```

1. Scoreboard viết bằng SV báo lỗi ở đúng các chu kỳ mà scoreboard Python báo.
2. Danh sách bin coverage do SV đánh dấu trùng với Python, từng test.
3. Output DUT trên ModelSim trùng từng bit với Verilator.

Với `BUG=...`, `PASS` nghĩa là SV và Python **cùng** bắt được lỗi cấy (hoặc cùng không bắt được).
Phần trăm covergroup in trong `sim/log/uvm_<ip>_sim.log`, dòng có `[COV]`.

## Chạy đầy đủ trên ModelSim (đóng coverage, lỗi cấy)

Vẫn trong WSL, sau `source sim/setup.sh` và `cd sim`:

| Lệnh | Làm gì | Thời gian ước tính |
|---|---|---|
| `make uvm-msim-closure IP=uart` | thử nhanh: phương pháp đề xuất (seed 2000) đóng coverage UART, mỗi lô test là một lần chạy ModelSim | khoảng 1 phút |
| `make uvm-msim-closure-all` | như trên cho cả 3 IP | khoảng 3 phút (đo 12/12: 78 s + 43 s + 36 s) |
| `make uvm-msim-bugs IPS=fifo` | 30 test trên bản đúng + 12 bản lỗi cấy của FIFO | khoảng 2 phút |
| `make uvm-msim-bugs` | như trên cho cả 3 IP (39 lần biên dịch) | khoảng 7 phút (đo 12/12) |

Thời gian đo trên máy Windows + WSL ngày 12/12; phần lớn là thời gian khởi động vsim cho mỗi lô.

Đạt khi thấy:
- `uvm-msim-closure`: `Đường coverage UVM (modelsim) == Verilator gốc (cùng seed): True` và `UVM_RESULT: PASS`.
  Coverage của mỗi lô lấy từ coverage SV chạy trên ModelSim; đường coverage phải trùng hệt luồng Verilator cùng seed.
- `uvm-msim-bugs`: mỗi dòng `trace ModelSim==Verilator True; scoreboard SV==Python True; coverage SV==Python True`,
  dòng `% covergroup SV == tính từ bin Python: True`, và cuối cùng `TẤT CẢ TRÙNG KHỚP`.

**% covergroup được kiểm thế nào:** `uvm/cg_expect.py` tính trước phần trăm của từng covergroup từ danh sách bin theo
tên (trung bình các coverpoint/cross, mỗi cái = số bin trúng / số bin, theo chuẩn IEEE 1800), rồi so với con số
ModelSim in ra (làm tròn 0,1%). `make uvm-msim` và `make uvm-msim-bugs` đều có bước này.

Log ở `sim/log/uvm_msim_closure_<ip>.log` và `sim/log/uvm_msim_bugs.log`.

## Nhiều seed, Proposed và các baseline trên ModelSim

Cùng thí nghiệm như bản Verilator trong báo cáo (seed 2000-2019, ngân sách 600.000 chu kỳ), nhưng mỗi lô test chạy
trên môi trường UVM trong ModelSim. Mặc định 6 phương pháp: Proposed, CRT, CRT-RandKnob, Uniform, RFUZZ, DirectFuzz
(`MS_METHODS=all` để chạy cả 14 phương pháp, hoặc liệt kê `MS_METHODS=Proposed,CRT`).

| Lệnh | Làm gì | Thời gian ước tính |
|---|---|---|
| `make uvm-msim-multiseed-quick` | 6 phương pháp × 2 seed (2000, 2001) × 3 IP = 36 lần chạy | khoảng 1-1,5 giờ |
| `make uvm-msim-multiseed` | 6 phương pháp × 20 seed × 3 IP = 360 lần chạy | khoảng 26 giờ cộng dồn (đo được 13/12) |
| `make uvm-msim-multiseed JOBS=4` | như trên, 4 vsim chạy song song (nếu license cho phép) | khoảng 7-8 giờ |
| `make uvm-msim-multiseed-bg JOBS=4` | như trên nhưng chạy nền, đóng terminal vẫn chạy | |
| `make uvm-msim-multiseed-status` | số lần đã xong / còn lại, 5 dòng log cuối | |
| `make uvm-msim-multiseed-summary` | chỉ tổng hợp lại bảng từ các lần đã xong | vài giây |

Mỗi (IP, phương pháp, seed) xong là ghi ngay `results/uvm_msim/runs/<ip>/<phương pháp>_<seed>.json`. Bị ngắt
(Ctrl+C, tắt máy) thì chạy lại **đúng lệnh cũ**: các lần đã xong được bỏ qua. Bản quick là tập con của bản 20 seed,
nên chạy quick trước rồi chạy bản đầy đủ không mất phần đã chạy.

Với mỗi lần chạy, script chạy lại cùng seed trên luồng Verilator gốc (vài giây) và so **toàn bộ** đường coverage
(số chu kỳ và số bin phủ sau từng test), rồi so số chu kỳ tới 100% và số bin phủ cuối với `results/<ip>.json`
(số liệu trong báo cáo). Kết quả ở `results/uvm_msim/SUMMARY.md` (bảng theo IP: số seed đạt 100%, chu kỳ tới 100%
trung bình ± độ lệch chuẩn, trung vị, bin phủ cuối, số seed trùng Verilator, số seed trùng báo cáo, thời gian mỗi seed)
và `summary.json`. Đạt khi dòng cuối là `MULTISEED_RESULT: PASS ... trùng Verilator N/N, trùng báo cáo N/N`.
Log: `sim/log/uvm_msim_multiseed.log`.

Đã chạy (12/12/2026): `make uvm-msim-multiseed-quick` → `MULTISEED_RESULT: PASS 36 lần chạy, trùng Verilator 36/36, trùng báo cáo 36/36`, 1,35 giờ.
Đã chạy (13/12/2026): `make uvm-msim-multiseed NS=20` → `MULTISEED_RESULT: PASS 360 lần chạy, trùng Verilator 360/360, trùng báo cáo 360/360`, 88,09 giờ cộng dồn các lần chạy (4 lần cache/RFUZZ seed 2015-2018 mỗi lần ~15,6 giờ, nhiều khả năng máy tạm dừng; 356 lần còn lại 25,6 giờ). Bảng: `results/uvm_msim/SUMMARY.md`.

## Cách 2. Trong giao diện ModelSim (không cần WSL, Python)

1. Mở ModelSim.
2. Gõ vào cửa sổ Transcript:
   ```
   cd D:/Master/DA2/m19-coverage-closure/sim
   do ../uvm/run_uvm.do fifo rand gui
   ```
3. ModelSim chạy test ngẫu nhiên thuần UVM (20 test × 1000 chu kỳ) và mở dạng sóng.
   Xem Transcript: dòng `[SB] scoreboard: 0/20 test lech mo hinh tham chieu` và các dòng `[COV]`.

Đổi `fifo` thành `cache` hoặc `uart`. Bỏ chữ `rand` thì cần `stim.txt` do Python sinh (dùng Cách 1).

## Nếu báo lỗi

| Thấy gì | Làm gì |
|---|---|
| Lỗi ở `covergroup`, hoặc license `svverification` | thêm `NOCG=1` (make) hoặc `nocg` (do). Danh sách bin vẫn chấm được, chỉ mất phần trăm covergroup |
| Lỗi license ở `randomize` (chỉ khi chạy `rand`) | thêm `norand` |
| Báo không hỗ trợ `class` | bản ModelSim này không chạy được UVM. Dùng `MODELSIM_DIR` trỏ tới bản SE/Questa |
| `KHONG TIM THAY uvm_pkg.sv` | `make uvm-msim IP=fifo UVM_SRC=C:/modeltech64_2020.4/verilog_src/uvm-1.2/src` |
| `Tcl initialization: couldn't read file ".../tcl/tcl8.6/init.tcl"` | bản cài ModelSim chưa đủ (thiếu file `tcl.fs`, `modelsim.ini`). Cài lại ModelSim |
| `vsim-7019 Can't locate a C/C++ compiler for 'DPI Export Compilation'` | script đã thêm `-nodpiexports` cho vsim để tránh lỗi này. Nếu vẫn gặp: chạy `git pull` để lấy bản mới |
| `vsim.exe: command not found` | kiểm lại đường dẫn `MODELSIM_DIR` (thư mục chứa `vsim.exe`) |

Vẫn lỗi thì gửi các file `sim/log/uvm_*` để xem.

## Đã kiểm và chưa kiểm

- Mã UVM đã chạy thật trên Verilator 5.054 (xem `uvm/README.md`) và biên dịch lại được sau khi thêm `M19_NO_CG`, `M19_NO_RAND`.
- **Đã chạy trên ModelSim SE-64 2020.4** (12/12/2026, Windows + WSL): `make uvm-msim-all` cho FIFO, cache, UART,
  mỗi IP 50 test ở bản đúng, cả 3 IP `UVM_RESULT: PASS` (scoreboard, bin coverage, trace đều trùng Python/Verilator).
  Script dùng thư viện UVM 1.2 biên dịch sẵn của bản cài (`<cài đặt>/uvm-1.2`) và `vsim -nodpiexports`.
- **Đóng coverage trên ModelSim** (12/12/2026, `make uvm-msim-closure-all`): 3 IP PASS, đường coverage trùng Verilator
  (FIFO 78 s, cache 43 s, UART 36 s).
- **Lỗi cấy + % covergroup trên ModelSim** (12/12/2026, `make uvm-msim-bugs`): 39 biến thể, `TẤT CẢ TRÙNG KHỚP`,
  % covergroup bằng giá trị tính từ bin Python ở cả 3 IP (khoảng 7 phút).
- **Nhiều seed trên ModelSim, bản rút gọn** (12/12/2026, `make uvm-msim-multiseed-quick`): 6 phương pháp × 2 seed × 3 IP,
  36/36 trùng Verilator và báo cáo, 1,35 giờ.
- **Nhiều seed trên ModelSim, đủ 20 seed** (13/12/2026, `make uvm-msim-multiseed NS=20`): 6 phương pháp × 20 seed × 3 IP,
  360/360 trùng Verilator và báo cáo, 88,09 giờ cộng dồn các lần chạy (`results/uvm_msim/SUMMARY.md`).
- **Uniform-v3 trên ModelSim** (31/12/2026, thêm `Uniform-v3` vào `MS_METHODS`, `JOBS=4`): 60/60 trùng; tổng 7 phương pháp, 420/420.
- **Testbench `tb/` trên ModelSim** (31/12/2026, `make crosscheck SIM=modelsim`): 3 IP, bản đúng và 36/36 lỗi cấy cho trace trùng Verilator.
- Chưa chạy trên ModelSim: `fifo_oss`, chế độ `rand`, `nocg`/`norand`, Questa.
