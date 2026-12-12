# sim/setup.sh: chuẩn bị biến môi trường cho flow mô phỏng trong sim/.
# Dùng "source", không chạy bằng bash (biến phải ở lại trong terminal hiện tại):
#
#   source sim/setup.sh          (đứng ở thư mục gốc repo)
#   source setup.sh              (đứng trong sim/)
#
# Script chỉ dò công cụ và in trạng thái, không cài gì. Muốn cài: bash sim/install.sh
#
# Môi trường UVM (make uvm-msim) cần ModelSim SE/DE hoặc Questa (có class, UVM), ví dụ:
#   MODELSIM_DIR=/mnt/c/modeltech64_2020.4/win64 source sim/setup.sh
#
# ModelSim/Questa được tìm theo thứ tự:
#   1. MODELSIM_DIR = thư mục chứa vsim (Linux) hoặc vsim.exe (Windows, gọi từ WSL), nếu bạn đặt:
#        MODELSIM_DIR=/mnt/c/intelFPGA_lite/18.1/modelsim_ase/win32aloem source sim/setup.sh
#   2. vsim hoặc vsim.exe đã có trong PATH
#   3. các thư mục cài mặc định của Intel/Altera trên ổ C, D (WSL) hoặc /opt, $HOME (Linux)
# Muốn cố định cho máy mình: thêm dòng  export MODELSIM_DIR=...  vào ~/.bashrc.

_m19_sim="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export M19_ROOT="$(cd "$_m19_sim/.." && pwd)"
unset M19_MSIM_INI M19_MSIM_ROOT M19_MSIM_WIN
_m19_bin=""

# ---------- Python: ưu tiên venv do install.sh tạo ----------
if [ -x "$M19_ROOT/.venv/bin/python" ]; then
  export PYTHON="$M19_ROOT/.venv/bin/python"
else
  export PYTHON="${PYTHON:-python3}"
fi

# ---------- ModelSim / Questa ----------
if [ -n "${MODELSIM_DIR:-}" ]; then
  if [ -e "$MODELSIM_DIR/vsim" ] || [ -e "$MODELSIM_DIR/vsim.exe" ]; then
    _m19_bin="$MODELSIM_DIR"
  else
    echo "setup.sh: MODELSIM_DIR=$MODELSIM_DIR không có vsim hay vsim.exe, bỏ qua"
  fi
fi
if [ -z "$_m19_bin" ] && command -v vsim >/dev/null 2>&1; then
  _m19_bin="$(dirname "$(command -v vsim)")"
fi
if [ -z "$_m19_bin" ] && command -v vsim.exe >/dev/null 2>&1; then
  _m19_bin="$(dirname "$(command -v vsim.exe)")"
fi
if [ -z "$_m19_bin" ]; then
  for _m19_d in /mnt/[cd]/intelFPGA*/*/modelsim_ase/win32aloem /mnt/[cd]/intelFPGA*/*/modelsim_ae/win32aloem \
                /mnt/[cd]/altera*/*/modelsim_ase/win32aloem /mnt/[cd]/questasim*/win64 \
                /mnt/[cd]/modeltech64_*/win64 \
                /opt/intelFPGA*/*/modelsim_ase/bin /opt/intelFPGA*/*/questa_fse/bin "$HOME"/intelFPGA*/*/modelsim_ase/bin \
                "$HOME"/intelFPGA*/*/questa_fse/bin /opt/questasim*/bin; do
    if [ -e "$_m19_d/vsim" ] || [ -e "$_m19_d/vsim.exe" ]; then _m19_bin="$_m19_d"; break; fi
  done
fi

if [ -n "$_m19_bin" ] && [ -e "$_m19_bin/vsim.exe" ] && [ ! -e "$_m19_bin/vsim" ]; then
  # ModelSim cho Windows, gọi từ WSL. Gọi thẳng vsim.exe từ WSL thì ModelSim không tự tìm được thư mục
  # cài đặt của nó ($MODEL_TECH), nên các thư viện chuẩn trong modelsim.ini không phân giải được.
  # Makefile (và core/sim.py) sẽ chép modelsim.ini mặc định của bản cài, thay $MODEL_TECH/.. bằng
  # đường dẫn Windows tuyệt đối. Đường dẫn truyền cho vsim.exe phải là đường dẫn Windows (wslpath -m).
  export PATH="$_m19_bin:$PATH"
  export vlib=vlib.exe vlog=vlog.exe vsim=vsim.exe M19_MSIM_WIN=1
  _m19_root="$(cd "$_m19_bin/.." && pwd)"
  if [ ! -f "$_m19_root/tcl/tcl8.6/init.tcl" ] && [ ! -f "$_m19_root/tcl/tcl8.5/init.tcl" ]; then
    # vsim.exe cần <cài đặt>/tcl/... để khởi động; thiếu thì báo "Tcl initialization: couldn't read file ... init.tcl"
    echo "setup.sh: LỖI bản ModelSim ở $_m19_root thiếu thư mục tcl/ (cài chưa đủ), vsim sẽ không chạy."
    echo "          Cài lại ModelSim, hoặc chép thư mục tcl/ từ bộ cài gốc vào $_m19_root/tcl, rồi source lại."
  fi
  if command -v wslpath >/dev/null 2>&1; then
    export M19_MSIM_ROOT="$(wslpath -m "$_m19_root")"   # cho make uvm-msim tìm verilog_src/uvm-1.2
  fi
  if [ -f "$_m19_root/modelsim.ini" ] && command -v wslpath >/dev/null 2>&1; then
    export M19_MSIM_INI="$_m19_root/modelsim.ini"
  else
    echo "setup.sh: CẢNH BÁO không thấy $_m19_root/modelsim.ini hoặc lệnh wslpath"
  fi
  case "$M19_ROOT" in
    /mnt/?/*) ;;
    *) echo "setup.sh: CẢNH BÁO repo đang nằm ở $M19_ROOT (trong ổ Linux của WSL)."
       echo "          ModelSim cho Windows đọc file ở đây không ổn định; nên clone repo vào ổ C, ví dụ /mnt/c/m19." ;;
  esac
elif [ -n "$_m19_bin" ]; then
  export vlib="$_m19_bin/vlib" vlog="$_m19_bin/vlog" vsim="$_m19_bin/vsim"
else
  unset vlib vlog vsim
fi

# ---------- In trạng thái ----------
_m19_show() {  # tên, lệnh kiểm, ghi chú khi thiếu
  local v
  if v="$(eval "$2" 2>/dev/null | head -1)" && [ -n "$v" ]; then
    printf "  %-10s OK     %s\n" "$1" "$v"
  else
    printf "  %-10s THIẾU  %s\n" "$1" "$3"
  fi
}
echo "setup.sh: repo $M19_ROOT"
_m19_show python   "$PYTHON -c 'import numpy, scipy, matplotlib; import sys; print(sys.executable)'" \
                   "chạy: bash sim/install.sh   (cần numpy, scipy, matplotlib)"
_m19_show verilator "verilator --version" "bắt buộc cho make smoke / make full. Cài: bash sim/install.sh"
_m19_show iverilog "command -v iverilog >/dev/null && iverilog -V 2>&1" "tùy chọn (make tb SIM=icarus)"
if [ -n "$_m19_bin" ]; then
  _m19_show modelsim "\"\$vsim\" -version" "tìm thấy $_m19_bin nhưng vsim không chạy"
else
  printf "  %-10s THIẾU  %s\n" modelsim "tùy chọn (make tb SIM=modelsim). Đặt MODELSIM_DIR rồi source lại"
fi
_m19_show yosys    "yosys -V" "tùy chọn (make formal)"
_m19_show make     "make --version" "sudo apt install -y make"
if [ -n "${UVM_HOME:-}" ] && [ -f "$UVM_HOME/src/uvm_pkg.sv" ]; then
  printf "  %-10s OK     UVM_HOME=%s\n" uvm "$UVM_HOME"
else
  printf "  %-10s chưa   %s\n" uvm "tùy chọn (make uvm-setup, rồi export UVM_VERILATOR, UVM_HOME)"
fi

unset _m19_sim _m19_bin _m19_d _m19_root
unset -f _m19_show
