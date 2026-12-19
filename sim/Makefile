# Flow mô phỏng của đồ án M19. Chạy mọi lệnh từ thư mục sim/, sau khi đã "source setup.sh".
# Hướng dẫn từng bước: sim/README.md.
#
#   make                         in danh sách lệnh (giống make help)
#   make check                   kiểm công cụ đã cài đủ chưa
#
#   make smoke                   kiểm nhanh cả chuỗi trên Verilator (3 IP, vài phút)  -> TB_RESULT: PASS
#   make full                    thí nghiệm chính: 14 phương pháp x 20 seed x 3 IP -> results/local/
#   make full NS=2 BUDGET=200000 bản rút gọn để thử (vài phút)
#   make full METHODS=X APPEND=1 chỉ chạy thêm phương pháp X, giữ các phương pháp khác đã có trong results/local/
#
#   make tb IP=fifo              testbench SV (tb/tb_top.sv) trên ModelSim: sinh stimulus, compile, chạy,
#                                chấm trace bằng scoreboard + coverage                -> TB_RESULT: PASS
#   make tb IP=uart SIM=icarus   cùng việc đó trên Icarus Verilog
#   make tb IP=cache BUG=BUG_3   chạy bản có lỗi cấy BUG_3 (kỳ vọng FAIL nếu lỗi bị kích hoạt)
#   make tb-all                  make tb cho cả 3 IP
#   make tb-gui IP=fifo          mở ModelSim GUI, thêm mọi tín hiệu vào cửa sổ wave
#   make wave IP=fifo            dump waveform 1 test (ModelSim: out/fifo/wave.wlf + wave.vcd; SIM=icarus: wave.vcd),
#                                chấm trace bằng scoreboard (WAVE_RESULT: PASS) và vẽ out/fifo/wave.png
#   make wave-view IP=fifo       mở wave.wlf trong ModelSim GUI với các tín hiệu chính (để chụp màn hình)
#   make crosscheck SIM=modelsim trace SV == Verilator trên 3 IP, bản đúng và 36 lỗi cấy
#   make closure IP=uart SIM=modelsim   vòng lặp đóng coverage (Proposed) dùng simulator đã chọn
#
#   make formal                  chứng minh bin unreachable (yosys + z3)
#   make uvm-setup               cài Verilator 5.054 + UVM (một lần, 15-20 phút)
#   make uvm-check               kiểm chéo môi trường UVM với luồng Python
#   make uvm-closure IP=fifo     phương pháp đề xuất điều khiển UVM
#   make uvm-msim IP=fifo        môi trường UVM trên ModelSim/Questa: sinh stimulus, chạy uvm/run_uvm.do,
#                                so scoreboard/coverage/trace với Python      -> UVM_RESULT: PASS
#   make uvm-msim-all            uvm-msim cho cả 3 IP (thêm NOCG=1 nếu ModelSim không có covergroup)
#   make uvm-msim-closure IP=uart  phương pháp đề xuất đóng coverage với UVM trên ModelSim, so với Verilator
#   make uvm-msim-closure-all    như trên cho cả 3 IP
#   make uvm-msim-bugs           UVM trên ModelSim với bản đúng + 12 lỗi cấy mỗi IP, so với Python/Verilator
#   make uvm-msim-multiseed-quick  Proposed + 5 baseline x 2 seed x 3 IP trên UVM/ModelSim (~1-1,5 giờ)
#   make uvm-msim-multiseed      như trên với 20 seed (2000-2019, như báo cáo; ~26 giờ 1 luồng, JOBS=4 để chạy song song)
#   make uvm-msim-multiseed-bg   như trên nhưng chạy nền (tắt terminal vẫn chạy); -status xem tiến độ
#                                bị ngắt thì chạy lại cùng lệnh: các seed đã xong được giữ, chạy tiếp phần còn lại
#   make clean
#
# Một lần chạy "tb" đạt khi log có dòng "TB_RESULT: PASS". Log ở sim/log/, file trung gian ở sim/out/.

SHELL := /bin/bash
.SHELLFLAGS := -o pipefail -c

IP      ?= fifo
IPS     ?= fifo cache uart
SIM     ?= modelsim
BUG     ?=
N       ?= 50
SEED    ?= 1
VL      ?= 1
METHOD  ?= Proposed
NS      ?= 20
BUDGET  ?= 600000
SEED0   ?= 2000
RESULTS ?= ../results/local
APPEND  ?=
METHODS ?= CRT,CRT-RandKnob,Uniform,RFUZZ,DirectFuzz,Proposed,Var-UCB1,Var-NearMiss,Abl-noDiff,Abl-noDeps,Abl-noBandit,Abl-noPrefix,Proposed-v2,Uniform-v3

# setup.sh đặt PYTHON, vlib/vlog/vsim; nếu chưa source thì dùng giá trị mặc định
PYTHON ?= $(if $(wildcard ../.venv/bin/python),../.venv/bin/python,python3)
vlib   ?= vlib
vlog   ?= vlog
vsim   ?= vsim
UVM_TOOLS ?= $(HOME)/m19-tools
# đường dẫn tuyệt đối của Python để dùng sau khi "cd .."
PY := $(if $(findstring /,$(PYTHON)),$(abspath $(PYTHON)),$(PYTHON))

RUN      := $(IP)$(if $(BUG),_$(BUG))
OUT      := out/$(RUN)
LIB      := work_$(RUN)
DEFS     := IP_$(shell echo $(IP) | tr a-z A-Z) $(BUG)
COMMA    := ,
EMPTY    :=
IPS_LIST := $(subst $(EMPTY) $(EMPTY),$(COMMA),$(strip $(IPS)))

.PHONY: help check smoke full tb tb-all tb-gui wave wave-view stim msim-ini crosscheck closure formal uvm-setup uvm-check uvm-closure uvm-msim uvm-msim-all uvm-msim-closure uvm-msim-closure-all uvm-msim-bugs uvm-msim-multiseed uvm-msim-multiseed-quick uvm-msim-multiseed-bg uvm-msim-multiseed-status uvm-msim-multiseed-summary uvm-multiseed clean

help:
	@sed -n '2,34p' Makefile | sed 's/^# \{0,1\}//'

check:
	@source ./setup.sh

# ---------------- Luồng chính (Python + Verilator) ----------------
smoke:
	@mkdir -p log
	cd .. && $(PY) sim/smoke.py 2>&1 | tee sim/log/smoke.log
	@grep -q "TB_RESULT: PASS" log/smoke.log

full:
	@mkdir -p log $(RESULTS)
	@echo "Kết quả ghi vào $(RESULTS) (không ghi đè results/ đã nộp). Log: sim/log/full.log"
	M19_RESULTS=$(abspath $(RESULTS)) METHODS=$(METHODS) APPEND=$(APPEND) $(PYTHON) ../core/exp_full.py $(NS) $(BUDGET) "$(IPS_LIST)" $(SEED0) 2>&1 | tee log/full.log
	M19_RESULTS=$(abspath $(RESULTS)) $(PYTHON) ../core/summarize.py
	M19_RESULTS=$(abspath $(RESULTS)) $(PYTHON) ../core/plots.py | tee $(RESULTS)/plots.log
	@echo "Xong: $(RESULTS)/SUMMARY.md, STATS.md, coverage_curves.png"

# ---------------- Testbench SV (ModelSim / Questa / Icarus) ----------------
stim:
	@mkdir -p $(OUT) log
	$(PYTHON) tb_io.py gen $(IP) $(N) $(SEED) $(OUT)/stim.txt

# ModelSim cho Windows gọi từ WSL: viết modelsim.ini với đường dẫn thư viện tuyệt đối (setup.sh đặt biến)
msim-ini:
	@if [ -n "$(M19_MSIM_INI)" ]; then \
	  sed 's|\$$MODEL_TECH/\.\.|$(M19_MSIM_ROOT)|g' "$(M19_MSIM_INI)" > modelsim.ini; \
	  echo "đã viết sim/modelsim.ini (thư viện ở $(M19_MSIM_ROOT))"; fi

tb: stim
ifeq ($(SIM),icarus)
	iverilog -g2012 -o $(OUT)/tb.vvp $(addprefix -D,$(DEFS)) -c flist/$(IP).f 2>&1 | tee log/$(RUN)_compile.log
	vvp -n $(OUT)/tb.vvp +STIM=$(OUT)/stim.txt +TRACE=$(OUT)/trace.txt > log/$(RUN)_sim.log
else
	@$(MAKE) --no-print-directory msim-ini
	rm -rf $(LIB)
	$(vlib) $(LIB)
	$(vlog) -work $(LIB) -sv $(addprefix +define+,$(DEFS)) -f flist/$(IP).f -l log/$(RUN)_compile.log
	$(vsim) -c -lib $(LIB) tb_top +STIM=$(OUT)/stim.txt +TRACE=$(OUT)/trace.txt -l log/$(RUN)_sim.log -do "run -all; quit -f"
endif
	$(PYTHON) tb_io.py check $(IP) $(OUT)/stim.txt $(OUT)/trace.txt $(if $(filter 1,$(VL)),--verilator) $(if $(BUG),--bug $(BUG)) | tee log/$(RUN).log
	@grep -q "TB_RESULT: PASS" log/$(RUN).log

tb-all:
	@fail=0; for ip in $(IPS); do $(MAKE) --no-print-directory tb IP=$$ip || fail=1; done; \
	echo; for ip in $(IPS); do echo -n "$$ip: "; grep -h TB_RESULT log/$$ip.log || echo MISSING; done; \
	if [ $$fail = 0 ]; then echo "TẤT CẢ PASS"; else echo "CÓ IP FAIL, xem sim/log/"; exit 1; fi

tb-gui: stim msim-ini
	rm -rf $(LIB)
	$(vlib) $(LIB)
	$(vlog) -work $(LIB) -sv $(addprefix +define+,$(DEFS)) -f flist/$(IP).f
	$(vsim) -gui -lib $(LIB) -voptargs=+acc tb_top +STIM=$(OUT)/stim.txt +TRACE=$(OUT)/trace.txt -do "add wave -r /tb_top/*; run -all"

# ---------------- Waveform 1 test ----------------
WSEED ?= 7
WOUT  := out/$(IP)
wave:
	@mkdir -p $(WOUT) log
	$(PYTHON) tb_io.py wave $(IP) $(WSEED) $(WOUT)/wave_stim.txt
ifeq ($(SIM),icarus)
	iverilog -g2012 -o $(WOUT)/wave.vvp $(addprefix -D,$(DEFS)) -c flist/$(IP).f
	vvp -n $(WOUT)/wave.vvp +STIM=$(WOUT)/wave_stim.txt +TRACE=$(WOUT)/wave_trace.txt +VCD=$(WOUT)/wave.vcd > log/$(IP)_wave.log
else
	@$(MAKE) --no-print-directory msim-ini
	rm -rf work_wave_$(IP)
	$(vlib) work_wave_$(IP)
	$(vlog) -work work_wave_$(IP) -sv $(addprefix +define+,$(DEFS)) -f flist/$(IP).f -l log/$(IP)_wave_compile.log
	$(vsim) -c -lib work_wave_$(IP) -voptargs=+acc -wlf $(WOUT)/wave.wlf tb_top +STIM=$(WOUT)/wave_stim.txt \
	  +TRACE=$(WOUT)/wave_trace.txt +VCD=$(WOUT)/wave.vcd -l log/$(IP)_wave.log -do "log -r /*; run -all; quit -f"
endif
	$(PYTHON) tb_io.py check $(IP) $(WOUT)/wave_stim.txt $(WOUT)/wave_trace.txt | sed 's/TB_RESULT/WAVE_RESULT/' | tee log/$(IP)_wave_check.log
	$(PYTHON) wave_png.py $(IP) $(WOUT)/wave.vcd $(WOUT)/wave.png --sim "$(if $(filter icarus,$(SIM)),Icarus Verilog,ModelSim)"
	@echo "waveform: sim/$(WOUT)/wave.vcd$(if $(filter icarus,$(SIM)),, và sim/$(WOUT)/wave.wlf), hình: sim/$(WOUT)/wave.png"
	@grep -q "WAVE_RESULT: PASS" log/$(IP)_wave_check.log

wave-view:
	$(vsim) -view $(WOUT)/wave.wlf -do ../tb/wave_$(IP).do

crosscheck: msim-ini
	@mkdir -p log
	cd .. && $(PY) tb/crosscheck.py $(SIM) 20 2>&1 | tee sim/log/crosscheck_$(SIM).log

closure: msim-ini
	@mkdir -p log
	cd .. && SIM_BACKEND=$(SIM) $(PY) sim/closure.py $(IP) $(METHOD) $(SEED0) $(BUDGET) 2>&1 | tee sim/log/closure_$(IP)_$(SIM).log

# ---------------- Formal, UVM ----------------
formal:
	cd .. && PATH="$(abspath ../.venv/bin):$$PATH" bash formal/run_formal.sh 2>&1 | tee sim/log/formal.log

uvm-setup:
	bash ../uvm/setup_tools.sh $(UVM_TOOLS)
	@echo "Thêm vào ~/.bashrc: export UVM_VERILATOR=$(UVM_TOOLS)/verilator-5.054/bin/verilator UVM_HOME=$(UVM_TOOLS)/uvm"

uvm-check:
	@mkdir -p log
	cd .. && $(PY) uvm/crosscheck_uvm.py 30 2>&1 | tee sim/log/uvm_check.log

uvm-closure:
	@mkdir -p log
	cd .. && $(PY) uvm/run_closure_uvm.py $(IP) $(METHOD) $(SEED0) $(BUDGET) 2>&1 | tee sim/log/uvm_closure_$(IP).log

# ---------------- UVM trên ModelSim / Questa ----------------
# NOCG=1: bỏ covergroup (bin theo tên vẫn chấm được); NORAND=1: test rand không gọi randomize();
# UVM_SRC=...: thư mục chứa uvm_pkg.sv (mặc định <cài ModelSim>/verilog_src/uvm-1.2/src)
NOCG     ?=
NORAND   ?=
UVM_SRC  ?= $(if $(M19_MSIM_ROOT),$(M19_MSIM_ROOT)/verilog_src/uvm-1.2/src)
UVM_RUN  := uvm_$(RUN)
UVM_OPTS := $(BUG) $(if $(NOCG),nocg) $(if $(NORAND),norand)

uvm-msim: msim-ini
	@if [ -n "$(M19_MSIM_ROOT)" ] && command -v wslpath >/dev/null && \
	   r="$$(wslpath -u '$(M19_MSIM_ROOT)')" && [ ! -e "$$r/tcl.fs" ] && [ ! -e "$$r/tcl" ]; then \
	  echo "LỖI: ModelSim ở $(M19_MSIM_ROOT) thiếu tcl.fs / tcl/ nên vsim không khởi động được (xem uvm/CHAY_MODELSIM.md)"; exit 1; fi
	@mkdir -p out/$(UVM_RUN) log
	$(PYTHON) tb_io.py gen $(IP) $(N) $(SEED) out/$(UVM_RUN)/stim.txt
	rm -f out/$(UVM_RUN)/trace.txt out/$(UVM_RUN)/sb.txt out/$(UVM_RUN)/cov.txt
	@echo "UVM_RESULT: FAIL ModelSim dừng giữa chừng (lỗi biên dịch/mô phỏng), xem sim/log/$(UVM_RUN)_compile.log, $(UVM_RUN)_sim.log" > log/$(UVM_RUN).log
	$(vsim) -c -do "$(if $(UVM_SRC),set UVM_SRC $(UVM_SRC); )do ../uvm/run_uvm.do $(IP) $(UVM_OPTS)"
	$(PYTHON) ../uvm/check_uvm_out.py $(IP) out/$(UVM_RUN) $(if $(filter 1,$(VL)),--verilator) $(if $(BUG),--bug $(BUG)) --log log/$(UVM_RUN)_sim.log | tee log/$(UVM_RUN).log
	@grep -q "UVM_RESULT: PASS" log/$(UVM_RUN).log

uvm-msim-all:
	@fail=0; for ip in $(IPS); do $(MAKE) --no-print-directory uvm-msim IP=$$ip || fail=1; done; \
	echo; for ip in $(IPS); do echo -n "$$ip: "; grep -hs UVM_RESULT log/uvm_$$ip.log || echo "FAIL chưa chạy (xem sim/log/uvm_$${ip}_compile.log)"; done; \
	if [ $$fail = 0 ]; then echo "TẤT CẢ PASS"; else echo "CÓ IP FAIL, xem sim/log/"; exit 1; fi

# Vòng lặp đóng coverage và lỗi cấy với UVM trên ModelSim: Python gọi vsim cho từng lô (core/sim.py, UVM_SIM=modelsim)
NB       ?= 30
MSIM_ENV := UVM_SIM=modelsim M19_UVM_SRC="$(UVM_SRC)" M19_UVM_OPTS="$(if $(NOCG),nocg)"

uvm-msim-closure: msim-ini
	@mkdir -p log
	cd .. && $(MSIM_ENV) $(PY) uvm/run_closure_uvm.py $(IP) $(METHOD) $(SEED0) $(BUDGET) 2>&1 | tee sim/log/uvm_msim_closure_$(IP).log
	@grep -q "UVM_RESULT: PASS" log/uvm_msim_closure_$(IP).log

uvm-msim-closure-all:
	@fail=0; for ip in $(IPS); do $(MAKE) --no-print-directory uvm-msim-closure IP=$$ip || fail=1; done; \
	echo; for ip in $(IPS); do echo -n "$$ip: "; grep -hs UVM_RESULT log/uvm_msim_closure_$$ip.log || echo "FAIL chưa chạy"; done; \
	if [ $$fail = 0 ]; then echo "TẤT CẢ PASS"; else echo "CÓ IP FAIL, xem sim/log/"; exit 1; fi

uvm-msim-bugs: msim-ini
	@mkdir -p log
	cd .. && $(MSIM_ENV) $(PY) uvm/crosscheck_uvm.py $(NB) $(IPS_LIST) --bugs 2>&1 | tee sim/log/uvm_msim_bugs.log
	@grep -q "TẤT CẢ TRÙNG KHỚP" log/uvm_msim_bugs.log

# Nhiều seed, nhiều phương pháp trên UVM/ModelSim (uvm/run_multiseed_uvm.py). Mỗi (IP, phương pháp, seed) ghi
# một file trong $(MS_OUT)/runs/ ngay khi xong; chạy lại cùng lệnh sẽ bỏ qua phần đã xong (tiếp tục khi bị ngắt).
# Bản quick dùng seed 2000-2001, là tập con của bản 20 seed nên chạy bản đầy đủ sau đó không phải chạy lại.
MS_METHODS ?= baselines
MS_OUT     ?= ../results/uvm_msim
JOBS       ?= 1
MS_ARGS     = --ips $(IPS_LIST) --methods $(MS_METHODS) --seed0 $(SEED0) --budget $(BUDGET) --out $(abspath $(MS_OUT)) --jobs $(JOBS)
MS_LOG     := log/uvm_msim_multiseed.log

uvm-msim-multiseed: msim-ini
	@mkdir -p log
	cd .. && $(MSIM_ENV) $(PY) uvm/run_multiseed_uvm.py $(MS_ARGS) --ns $(NS) 2>&1 | tee -a sim/$(MS_LOG)
	@tail -1 $(MS_LOG) | grep -q "MULTISEED_RESULT: PASS"

uvm-msim-multiseed-quick:
	@$(MAKE) --no-print-directory uvm-msim-multiseed NS=2

uvm-msim-multiseed-bg: msim-ini
	@mkdir -p log
	@cd .. && $(MSIM_ENV) nohup $(PY) uvm/run_multiseed_uvm.py $(MS_ARGS) --ns $(NS) >> sim/$(MS_LOG) 2>&1 < /dev/null & \
	  echo "Đang chạy nền (PID $$!), log: sim/$(MS_LOG)"; \
	  echo "Xem tiến độ: make uvm-msim-multiseed-status NS=$(NS)    Dừng: kill $$!  (chạy lại cùng lệnh để tiếp tục)"

# Trạng thái: "đang chạy" chỉ khi có tiến trình python run_multiseed_uvm.py (bỏ qua --plan/--summary) ghi vào
# đúng $(MS_OUT). Không dùng "pgrep -f" vì nó khớp cả dòng lệnh /bin/sh của chính recipe này (lỗi cũ: luôn báo
# "đang chạy"). "đã xong" khi --plan báo còn 0 và dòng cuối log là MULTISEED_RESULT.
uvm-msim-multiseed-status:
	@plan=$$(cd .. && UVM_SIM=modelsim $(PY) uvm/run_multiseed_uvm.py $(MS_ARGS) --ns $(NS) --plan); echo "$$plan"; \
	echo "--- 5 dòng cuối của sim/$(MS_LOG):"; tail -5 $(MS_LOG) 2>/dev/null || true; \
	last=$$(tail -1 $(MS_LOG) 2>/dev/null); \
	pids=$$(pgrep -a python 2>/dev/null | grep -F 'run_multiseed_uvm.py' | grep -F -e '--out $(abspath $(MS_OUT))' \
	        | grep -v -e '--plan' -e '--summary' | awk '{print $$1}' | tr '\n' ' '); \
	if [ -n "$$pids" ]; then \
	  echo "(đang chạy, PID $$pids)"; \
	elif echo "$$plan" | grep -q 'còn 0;' && echo "$$last" | grep -q 'MULTISEED_RESULT:'; then \
	  echo "(đã xong: $$last)"; \
	elif echo "$$plan" | grep -q 'còn 0;'; then \
	  echo "(đã chạy đủ nhưng log chưa có MULTISEED_RESULT: make uvm-msim-multiseed-summary NS=$(NS))"; \
	else \
	  echo "(không có tiến trình nào đang chạy, chưa xong: make uvm-msim-multiseed-bg NS=$(NS) để chạy tiếp)"; \
	fi

uvm-msim-multiseed-summary:
	cd .. && UVM_SIM=modelsim $(PY) uvm/run_multiseed_uvm.py $(MS_ARGS) --ns $(NS) --summary

# cùng thí nghiệm với UVM trên Verilator 5.054 (make uvm-setup), kết quả ở results/uvm_vl
uvm-multiseed:
	@mkdir -p log
	cd .. && $(PY) uvm/run_multiseed_uvm.py $(subst $(abspath $(MS_OUT)),$(abspath ../results/uvm_vl),$(MS_ARGS)) --ns $(NS) 2>&1 | tee sim/log/uvm_vl_multiseed.log

clean:
	rm -rf out log work_* modelsim.ini transcript *.wlf ../build
