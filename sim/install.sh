#!/usr/bin/env bash
# sim/install.sh: cài một lần các công cụ mở cho flow mô phỏng (Ubuntu hoặc WSL Ubuntu).
#
#   bash sim/install.sh          verilator, iverilog, yosys, make, python3-venv + venv .venv có numpy/scipy/matplotlib/z3
#   bash sim/install.sh --uvm    thêm Verilator 5.054 + thư viện UVM (build từ mã nguồn, 15-20 phút) vào ~/m19-tools
#
# ModelSim/Questa là phần mềm có bản quyền nên script không cài; xem sim/README.md mục "ModelSim".
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== [1/3] gói hệ thống (cần sudo)"
sudo apt-get update
sudo apt-get install -y make g++ verilator iverilog yosys python3 python3-venv python3-pip

echo "== [2/3] môi trường Python riêng: $ROOT/.venv"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [ "${1:-}" = "--uvm" ]; then
  echo "== [3/3] Verilator 5.054 + UVM (uvm/setup_tools.sh)"
  bash uvm/setup_tools.sh "$HOME/m19-tools"
  echo "Thêm 2 dòng sau vào ~/.bashrc rồi mở terminal mới:"
  echo "  export UVM_VERILATOR=$HOME/m19-tools/verilator-5.054/bin/verilator"
  echo "  export UVM_HOME=$HOME/m19-tools/uvm"
else
  echo "== [3/3] bỏ qua UVM (thêm --uvm nếu cần)"
fi

echo
echo "Xong. Bước tiếp theo:"
echo "  source sim/setup.sh"
echo "  cd sim && make smoke"
