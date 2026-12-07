class m19_base_test extends uvm_test;
  `uvm_component_utils(m19_base_test)
  m19_env env;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void build_phase(uvm_phase phase); env = m19_env::type_id::create("env", this); endfunction
endclass

// Test chính: áp stimulus từ file +STIM=<file> (do Python sinh).
class m19_file_test extends m19_base_test;
  `uvm_component_utils(m19_file_test)
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  task run_phase(uvm_phase phase);
    m19_file_seq s = m19_file_seq::type_id::create("s");
    void'($value$plusargs("STIM=%s", s.fname));
    phase.raise_objection(this);
    s.start(env.agent.sqr);
    phase.drop_objection(this);
  endtask
endclass

// Test ngẫu nhiên có ràng buộc: +NTESTS=<số test> +NCYC=<số chu kỳ mỗi test>
class m19_rand_test extends m19_base_test;
  `uvm_component_utils(m19_rand_test)
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  task run_phase(uvm_phase phase);
    m19_rand_seq s = m19_rand_seq::type_id::create("s");
    void'($value$plusargs("NTESTS=%d", s.ntests));
    void'($value$plusargs("NCYC=%d", s.ncyc));
    phase.raise_objection(this);
    s.start(env.agent.sqr);
    phase.drop_objection(this);
  endtask
endclass
