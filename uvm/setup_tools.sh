#!/usr/bin/env bash
# Cài công cụ để chạy môi trường UVM bằng phần mềm mở (Linux/WSL):
#   - Verilator 5.054 (bản phát hành 01/11/2026; bản 5.020 của apt quá cũ, không chạy được UVM)
#   - Thư viện UVM 1800.2-2020 bản dành cho Verilator (github.com/verilator/uvm, commit 656f20d)
# Dùng: bash uvm/setup_tools.sh [thư mục cài, mặc định $HOME/m19-tools]
# Sau đó: export UVM_VERILATOR=<dir>/verilator-5.054/bin/verilator UVM_HOME=<dir>/uvm
set -e
DIR=${1:-$HOME/m19-tools}
mkdir -p "$DIR"; cd "$DIR"
sudo apt-get install -y git make autoconf g++ flex bison help2man perl python3 libfl-dev ccache
if [ ! -x verilator-5.054/bin/verilator ]; then
  git clone --depth 1 -b v5.054 https://github.com/verilator/verilator.git vl_src
  (cd vl_src && autoconf && ./configure --prefix="$DIR/verilator-5.054" && make -j"$(nproc)" && make install)
fi
if [ ! -d uvm ]; then
  git clone https://github.com/verilator/uvm.git uvm
  (cd uvm && git checkout 656f20d)
fi
echo "export UVM_VERILATOR=$DIR/verilator-5.054/bin/verilator UVM_HOME=$DIR/uvm"
