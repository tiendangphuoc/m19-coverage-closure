// Ghi trace (+TRACE=<file>) đúng định dạng của tb/tb_top.sv để Python đọc lại (core/sim.py: read_trace_txt).
// Nhờ vậy thuật toán chọn mục tiêu / bandit trong Python chạy được trên trace do UVM sinh ra.
class m19_trace_writer extends m19_collector;
  `uvm_component_utils(m19_trace_writer)
  int fd;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void start_of_simulation_phase(uvm_phase phase);
    string f;
    if ($value$plusargs("TRACE=%s", f)) fd = $fopen(f, "w");
  endfunction
  function void process_test(int unsigned tid);
    if (!fd) return;
    $fdisplay(fd, "T %0d", n);
    for (int c = 0; c <= n; c++)
      if (NOUT == 1) $fdisplay(fd, "%b", o0[c]);
      else if (NOUT == 2) $fdisplay(fd, "%b %b", o0[c], o1[c]);
      else $fdisplay(fd, "%b %b %b", o0[c], o1[c], o2[c]);
  endfunction
  function void report_phase(uvm_phase phase); if (fd) $fclose(fd); endfunction
endclass
