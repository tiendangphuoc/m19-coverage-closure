# Hướng dẫn chạy mô phỏng (sim/)

Thư mục này gom mọi lệnh mô phỏng của đồ án về **một chỗ**: một lệnh cài, một lệnh kiểm nhanh, một lệnh
chạy toàn bộ thí nghiệm, và lệnh chạy testbench SystemVerilog trên ModelSim. Cách tổ chức (file `setup.sh`
để `source`, `Makefile` trong `sim/`, danh sách file `.f`, kết quả đọc từ dòng `TB_RESULT: PASS` trong log)
học theo flow `sim/` của repo `ngominhchau24/softmax_proj`; mã ở đây viết riêng cho đồ án này.

## Tóm tắt (đã cài xong thì chỉ cần 3 dòng)

```bash
source sim/setup.sh      # mỗi lần mở terminal mới
cd sim
make smoke               # ~1 phút, phải thấy TB_RESULT: PASS
make full                # thí nghiệm chính, ~15-30 phút, kết quả ở results/local/
make tb-all              # testbench SV trên ModelSim cho 3 IP
```

---

## Bước 0. Chuẩn bị máy (Windows)

Các script chạy trong **Linux**. Trên Windows dùng **WSL** (Ubuntu chạy bên trong Windows):

1. Mở **PowerShell (Run as administrator)**, gõ `wsl --install -d Ubuntu`, khởi động lại máy.
2. Mở ứng dụng **Ubuntu** trong menu Start, đặt tên người dùng và mật khẩu (mật khẩu này dùng cho `sudo`).
3. Từ đây, mọi lệnh trong hướng dẫn gõ trong cửa sổ Ubuntu đó.

Máy Linux (Ubuntu 22.04/24.04) thì bỏ qua bước này.

## Bước 1. Lấy mã nguồn

Nếu dùng ModelSim cài trên Windows, **clone repo vào ổ C** (ModelSim của Windows không đọc ổn định file nằm
trong ổ Linux của WSL). Trong WSL, ổ C là `/mnt/c`:

```bash
cd /mnt/c/Users/<tên-bạn>/Documents          # hoặc thư mục bất kỳ trên ổ C
git clone https://github.com/tiendangphuoc/m19-coverage-closure.git
cd m19-coverage-closure
```

## Bước 2. Cài công cụ (một lần)

```bash
bash sim/install.sh
```

Script cài bằng `apt`: Verilator, Icarus Verilog, Yosys, make, g++; rồi tạo môi trường Python riêng `.venv/`
trong repo với numpy, scipy, matplotlib, z3 (theo `requirements.txt`). Không đụng tới Python của hệ thống.
Mất khoảng 3-5 phút. Hỏi mật khẩu thì gõ mật khẩu Ubuntu ở bước 0.

Muốn chạy cả môi trường UVM thì dùng `bash sim/install.sh --uvm` (build thêm Verilator 5.054 từ mã nguồn,
15-20 phút; bản Verilator của apt quá cũ để chạy UVM).

## Bước 3. Nạp môi trường và kiểm tra

```bash
source sim/setup.sh
```

Phải dùng `source` (không phải `bash`) để biến môi trường ở lại terminal. Kết quả trông như sau:

```
setup.sh: repo /mnt/c/.../m19-coverage-closure
  python     OK     /mnt/c/.../m19-coverage-closure/.venv/bin/python
  verilator  OK     Verilator 5.020 2024-01-01 rev (Debian 5.020-1)
  iverilog   OK     Icarus Verilog version 12.0 (stable) ()
  modelsim   OK     Model Technology ModelSim - Intel FPGA Edition vlog 10.5b ...
  yosys      OK     Yosys 0.33
  make       OK     GNU Make 4.3
  uvm        chưa   tùy chọn (...)
```

`python` và `verilator` là bắt buộc. `modelsim`, `iverilog`, `yosys`, `uvm` là tùy chọn, chỉ cần cho các lệnh tương ứng.

### ModelSim không được tìm thấy?

`setup.sh` tự tìm ModelSim trong `PATH` và các thư mục cài mặc định của Intel (ví dụ
`C:\intelFPGA_lite\18.1\modelsim_ase\win32aloem`, `C:\intelFPGA\18.1\modelsim_ase\win32aloem`). Nếu báo THIẾU:

1. Mở File Explorer, tìm thư mục chứa file `vsim.exe` (thường trong thư mục cài Quartus, nhánh `modelsim_ase\win32aloem`).
2. Đổi đường dẫn sang dạng WSL: `C:\intelFPGA_lite\18.1\modelsim_ase\win32aloem` thành `/mnt/c/intelFPGA_lite/18.1/modelsim_ase/win32aloem`.
3. Chạy lại:
   ```bash
   MODELSIM_DIR=/mnt/c/intelFPGA_lite/18.1/modelsim_ase/win32aloem source sim/setup.sh
   ```
4. Muốn khỏi gõ lại mỗi lần: `echo 'export MODELSIM_DIR=/mnt/c/...' >> ~/.bashrc`.

Với ModelSim bản Windows, `setup.sh` đặt `vlog=vlog.exe` (và `vlib`, `vsim`), còn `make` tự viết file
`sim/modelsim.ini` có đường dẫn thư viện tuyệt đối, vì gọi từ WSL thì ModelSim không tự tìm được thư mục cài của nó.

## Bước 4. Chạy

Mọi lệnh `make` chạy trong thư mục `sim/`: `cd sim`. Gõ `make` để xem danh sách lệnh.

### 4.1. Kiểm nhanh: `make smoke` (khoảng 1 phút)

Với mỗi IP (FIFO, cache, UART): build mô phỏng Verilator, chạy 20 test ngẫu nhiên và kiểm scoreboard không báo lỗi
trên bản đúng, chạy thử một lỗi cấy, rồi chạy phương pháp đề xuất với ngân sách nhỏ (100.000 chu kỳ). Đạt khi
dòng cuối là `TB_RESULT: PASS`. Log: `sim/log/smoke.log`.

### 4.2. Thí nghiệm chính: `make full` (khoảng 15-30 phút)

Chạy đúng cấu hình trong báo cáo: 13 phương pháp × 20 seed đánh giá (2000-2019) × 3 IP, ngân sách 600.000 chu kỳ,
kèm đánh giá 36 lỗi cấy; sau đó tổng hợp bảng và vẽ biểu đồ. Kết quả ghi vào **`results/local/`** (không ghi đè
`results/` là số liệu đã đưa vào báo cáo), gồm `SUMMARY.md`, `STATS.md`, `coverage_curves.png` và `<ip>.json`.
So `results/local/SUMMARY.md` với `results/SUMMARY.md` để thấy kết quả lặp lại được (lần chạy thử ngày 07/12/2026 trên Ubuntu 24.04, 4 nhân: 16 phút, `SUMMARY.md`, `STATS.md` và cả 780 lần chạy trong JSON trùng hệt bản đã nộp).

Đổi tham số khi cần:

| Ví dụ | Ý nghĩa |
|---|---|
| `make full NS=2 BUDGET=200000` | bản rút gọn để thử (vài chục giây) |
| `make full IPS=uart` | chỉ một IP |
| `make full METHODS=Proposed,CRT` | chỉ vài phương pháp (khi đó `plots.py` có thể báo lỗi vì thiếu phương pháp để so sánh, bảng `SUMMARY.md` vẫn có) |
| `make full RESULTS=../results/lan2` | ghi vào thư mục khác |

### 4.3. Testbench SystemVerilog trên ModelSim: `make tb`

```bash
make tb IP=fifo                 # FIFO trên ModelSim
make tb-all                     # cả 3 IP
make tb IP=uart SIM=icarus      # cùng việc đó trên Icarus Verilog (không cần ModelSim)
make tb IP=cache BUG=BUG_3      # bản có lỗi cấy BUG_3
make tb-gui IP=fifo             # mở giao diện ModelSim, xem dạng sóng
```

Một lần `make tb` làm 4 việc:

1. Python sinh 50 test (stimulus) vào `sim/out/<ip>/stim.txt` (đổi bằng `N=` và `SEED=`);
2. `vlog` biên dịch DUT + `tb/tb_top.sv` theo danh sách `sim/flist/<ip>.f`;
3. `vsim -c` chạy testbench, ghi trace (output DUT từng chu kỳ) vào `sim/out/<ip>/trace.txt`;
4. Python chấm trace bằng scoreboard (mô hình tham chiếu) và coverage plan của IP, đồng thời so trace với Verilator
   trên cùng stimulus (tắt bằng `VL=0`). In `TB_RESULT: PASS` nếu không test nào lệch.

Với `BUG=...`, kết quả mong đợi là `TB_RESULT: FAIL` (scoreboard bắt được lỗi cấy); nếu bộ test không kích hoạt
lỗi đó thì vẫn PASS và có ghi chú. Log: `sim/log/<ip>.log`, `<ip>_compile.log`, `<ip>_sim.log`.

Ghi chú: ModelSim bản Intel Starter không hỗ trợ `covergroup`, vì vậy testbench này để coverage và scoreboard
trong Python. Bản có covergroup và scoreboard viết bằng SystemVerilog nằm ở `uvm/` (mục 4.5).

### 4.4. Các lệnh khác

| Lệnh | Việc |
|---|---|
| `make crosscheck SIM=modelsim` | trace ModelSim == Verilator trên 3 IP, bản đúng + 36 lỗi cấy (Icarus: khoảng 3 phút) |
| `make closure IP=uart SIM=modelsim` | vòng lặp đóng coverage của phương pháp đề xuất, mỗi batch mô phỏng bằng ModelSim (chậm) |
| `make formal` | chứng minh các bin unreachable bằng k-induction (yosys + z3), vài giây |
| `make check` | in lại bảng công cụ |
| `make clean` | xóa `sim/out`, `sim/log`, thư viện ModelSim và thư mục `build/` |

### 4.5. Môi trường UVM (tùy chọn)

```bash
make uvm-setup                   # hoặc bash sim/install.sh --uvm
export UVM_VERILATOR=$HOME/m19-tools/verilator-5.054/bin/verilator UVM_HOME=$HOME/m19-tools/uvm
make uvm-check                   # UVM == luồng Python (trace, scoreboard, coverage)
make uvm-closure IP=fifo         # phương pháp đề xuất điều khiển UVM
```

Chạy môi trường UVM này trên ModelSim SE/Questa (không cần Verilator 5.054): `make uvm-msim IP=fifo`,
hướng dẫn ở `uvm/CHAY_MODELSIM.md`.

Chi tiết: `uvm/README.md`.

## Cấu trúc thư mục sim/

| File | Vai trò |
|---|---|
| `install.sh` | cài công cụ mở + venv Python (chạy một lần bằng `bash`) |
| `setup.sh` | dò Python, Verilator, Icarus, ModelSim, Yosys, UVM và đặt biến môi trường (`source` mỗi terminal) |
| `Makefile` | mọi lệnh chạy |
| `flist/<ip>.f` | danh sách file cho `vlog -f` / `iverilog -c` (DUT + `tb/tb_top.sv`) |
| `tb_io.py` | sinh stimulus, chấm trace (scoreboard + coverage), so với Verilator |
| `smoke.py` | nội dung của `make smoke` |
| `closure.py` | vòng lặp đóng coverage trên simulator chọn trước |
| `out/`, `log/` | file trung gian và log (không đưa lên git) |

## Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `verilator: command not found` | chưa chạy `bash sim/install.sh`, hoặc chưa `source sim/setup.sh` |
| `ModuleNotFoundError: numpy` | chưa `source sim/setup.sh` (Makefile cần biến `PYTHON` trỏ vào `.venv`) |
| `vlog.exe: command not found` | `source sim/setup.sh` lại với `MODELSIM_DIR=...` (mục "ModelSim không được tìm thấy") |
| ModelSim báo không mở được file `out/...` | repo đang ở ổ Linux của WSL; clone lại vào `/mnt/c/...` |
| `TB_RESULT: FAIL ... trace khác Verilator` | gửi lại `sim/log/<ip>*.log` để xem |
