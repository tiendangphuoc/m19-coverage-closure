// Môi trường: 1 agent (sequencer + driver + monitor) và 3 thành phần nhận mẫu từ monitor:
// scoreboard (mô hình tham chiếu), coverage (covergroup + bin theo tên), ghi trace (cho Python).
class m19_env extends uvm_env;
  `uvm_component_utils(m19_env)
  m19_agent agent; ip_sb sb; ip_cov cov; m19_trace_writer tw;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void build_phase(uvm_phase phase);
    agent = m19_agent::type_id::create("agent", this);
    sb = ip_sb::type_id::create("sb", this);
    cov = ip_cov::type_id::create("cov", this);
    tw = m19_trace_writer::type_id::create("tw", this);
  endfunction
  function void connect_phase(uvm_phase phase);
    agent.mon.ap.connect(sb.analysis_export);
    agent.mon.ap.connect(cov.analysis_export);
    agent.mon.ap.connect(tw.analysis_export);
  endfunction
endclass
