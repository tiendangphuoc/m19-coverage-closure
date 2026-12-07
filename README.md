# M19: Sinh stimulus hướng mục tiêu để đóng functional coverage

Đồ án 2 (đồ án môn học, bản thu gọn của đề tài M19 trong danh mục ICSLab, hạn 25/12/2026).

**Câu hỏi:** chọn mục tiêu (coverage bin còn thiếu) theo độ khó và quan hệ phụ thuộc trạng thái, kết hợp
bandit phân bổ ngân sách giữa các toán tử sinh test, có rút ngắn thời gian đóng coverage không?

## Thành phần

| Thư mục | Nội dung |
|---|---|
| `duts/fifo`, `duts/cache`, `duts/uart` | 3 IP (Verilog), lỗi cấy `BUG_1..BUG_12` (`ifdef`), mô hình tham chiếu + scoreboard, coverage plan cố định, bộ sinh stimulus có ràng buộc (`dut.py`) |
| `core/` | harness Verilator, runner, đánh giá lỗi cấy, thí nghiệm, tổng hợp, biểu đồ |
| `methods/strategies.py` | CRT, Uniform target, RFUZZ và DirectFuzz (tái hiện rút gọn), phương pháp đề xuất và các ablation |
| `tb/` | testbench SystemVerilog cho **ModelSim/Questa** (và Icarus), script `.do`, kiểm tra chéo |
| `formal/` | chứng minh các bin unreachable bằng k-induction (yosys + yosys-smtbmc + z3) |
| `results/` | kết quả JSON, `SUMMARY.md`, `STATS.md`, `coverage_curves.png` |
| `docs/` | kế hoạch, related work, hướng dẫn hiểu đồ án, báo cáo (`docs/report/`: `make_data.py` gom số liệu, `build_report.js` sinh file Word) |

## Phương pháp đề xuất

1. **Chọn mục tiêu:** chỉ nhắm bin "biên" (mọi bin tiền điều kiện đã phủ). Điểm = p_b × (1 + số bin chưa phủ phụ thuộc vào b),
   với p_b ~ Beta(1, 1 + số lần nhắm b đã đạt tiền điều kiện mà vẫn trượt) (Thompson sampling).
2. **Tái dùng tiền tố theo trạng thái:** lấy test từng đạt bin tiền điều kiện, cắt đúng tại chu kỳ đạt nó
   (tìm nhị phân trên trace, DUT nhân quả), rồi nối hậu tố sinh theo ràng buộc học được hoặc havoc.
3. **Bandit:** Thompson sampling có chiết khấu chọn giữa 4 toán tử (random knob, knob tối ưu cho mục tiêu, havoc, nối hậu tố).

## Chạy

```bash
pip install -r requirements.txt         # cần thêm: verilator (>=5), iverilog, yosys
# Lưu ý: dùng z3 của gói pip z3-solver. Bản z3 4.8.12 của apt (Ubuntu 24.04) bị treo ở bước BMC của FIFO.
python core/exp_smoke.py cache 600000 5  # chạy nhanh (seed tinh chỉnh 100+)
python core/exp_full.py 20 600000 "" 2000  # thí nghiệm chính (seed đánh giá 2000-2019; vòng v2 ở results/v2_seed1000)
python core/summarize.py && python core/plots.py
bash formal/run_formal.sh               # chứng minh bin unreachable
```

### ModelSim / Questa

Testbench `tb/tb_top.sv` đọc stimulus (text) do Python sinh và ghi trace; scoreboard và coverage chạy trong
Python trên trace đó, nên kết quả trùng khớp từng bit với luồng Verilator (`python tb/crosscheck.py icarus`
đã kiểm: 3 IP, golden và 36 mutant đều trùng). Luồng ModelSim chưa được chạy thử trên ModelSim thật.

```bash
# chạy toàn bộ vòng lặp phương pháp bằng ModelSim (vlog/vsim trong PATH)
SIM_BACKEND=modelsim python core/exp_smoke.py uart 200000 3
# hoặc chạy tay một file stimulus
vsim -c -do "do tb/run_modelsim.do fifo stim.txt trace.txt"
```

Lưu ý: ModelSim bản Intel/Starter thường không hỗ trợ `covergroup`, vì vậy coverage được định nghĩa trong
Python (một nguồn duy nhất cho mọi simulator) thay vì covergroup SystemVerilog.

## Giới hạn (so với lộ trình 18 tháng gốc)
- Môi trường mở (Python + Verilator/ModelSim) thay cho UVM đầy đủ; IP nhỏ tự viết; lỗi cấy thủ công, không có lỗi thật.
- DirectFuzz là bản tái hiện rút gọn ý tưởng (mutation mức bit/trường input, năng lượng theo khoảng cách trên đồ thị phụ thuộc), không dùng mã gốc.
- Đồ thị phụ thuộc giữa các bin do người viết coverage plan khai báo.
