// Lớp cơ sở cho scoreboard và coverage collector: gom các mẫu của monitor thành một test hoàn chỉnh
//   vin[0..n-1]      : input từng chu kỳ
//   o0/o1/o2[0..n]   : output lấy mẫu trước mỗi cạnh lên, cộng 1 mẫu kết thúc
// (đúng cấu trúc stim/trace mà Python dùng), rồi gọi process_test() khi gặp mẫu kết thúc.
virtual class m19_collector extends uvm_subscriber #(m19_item);
  bit [31:0] vin[$];
  bit [31:0] o0[$], o1[$], o2[$];
  int n;
  int unsigned ntests;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void write(m19_item t);
    if (!t.end_sample) vin.push_back(t.v);
    o0.push_back(t.o[0]); o1.push_back(t.o[1]); o2.push_back(t.o[2]);
    if (t.end_sample) begin
      n = vin.size();
      process_test(t.test_id);
      ntests++;
      vin.delete(); o0.delete(); o1.delete(); o2.delete();
    end
  endfunction
  pure virtual function void process_test(int unsigned tid);
endclass

// Scoreboard cơ sở: mỗi IP cài check() (mô hình tham chiếu) trả về chu kỳ lỗi đầu tiên hoặc -1.
// Kết quả từng test ghi ra file +SB=<file> (dòng "test_id chu_ky_loi") để Python đối chiếu.
virtual class m19_sb_base extends m19_collector;
  int fd; int unsigned nfail;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void start_of_simulation_phase(uvm_phase phase);
    string f;
    if ($value$plusargs("SB=%s", f)) fd = $fopen(f, "w");
  endfunction
  pure virtual function int ref_check();   // không đặt tên check(): trùng uvm_component::check() của UVM 1.2
  function void process_test(int unsigned tid);
    int c = ref_check();
    if (c >= 0) begin
      nfail++;
      `uvm_info("SB", $sformatf("test %0d: lech mo hinh tham chieu tai chu ky %0d", tid, c), UVM_HIGH)
    end
    if (fd) $fdisplay(fd, "%0d %0d", tid, c);
  endfunction
  function void report_phase(uvm_phase phase);
    if (fd) $fclose(fd);
    `uvm_info("SB", $sformatf("scoreboard: %0d/%0d test lech mo hinh tham chieu", nfail, ntests), UVM_LOW)
  endfunction
endclass

// Coverage cơ sở: mỗi IP cài sample_test() để (1) gọi sample() các covergroup SystemVerilog và
// (2) đánh dấu bin theo tên trong coverage plan (hit_bin), cùng tên với duts/<ip>/dut.py: BINS.
// Danh sách bin từng test ghi ra +COV=<file> (dòng "test_id bin bin ...") để đối chiếu với Python.
virtual class m19_cov_base extends m19_collector;
  int fd;
  bit test_hits[string];
  int unsigned total_hits[string];
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void start_of_simulation_phase(uvm_phase phase);
    string f;
    if ($value$plusargs("COV=%s", f)) fd = $fopen(f, "w");
  endfunction
  function void hit_bin(string b); test_hits[b] = 1; endfunction
  pure virtual function void sample_test();
  pure virtual function int num_plan_bins();
  pure virtual function string cg_report();
  function void process_test(int unsigned tid);
    string line;
    test_hits.delete();
    sample_test();
    line = $sformatf("%0d", tid);
    foreach (test_hits[b]) begin
      line = {line, " ", b};
      total_hits[b] = total_hits.exists(b) ? total_hits[b] + 1 : 1;
    end
    if (fd) $fdisplay(fd, "%s", line);
  endfunction
  function void report_phase(uvm_phase phase);
    if (fd) $fclose(fd);
    `uvm_info("COV", $sformatf("coverage plan: %0d/%0d bin da phu sau %0d test", total_hits.num(),
              num_plan_bins(), ntests), UVM_LOW)
    `uvm_info("COV", cg_report(), UVM_LOW)
  endfunction
endclass
