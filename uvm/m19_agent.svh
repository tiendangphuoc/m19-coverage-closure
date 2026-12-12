typedef uvm_sequencer #(m19_item) m19_sequencer;

// Driver: tự sinh clock (chu kỳ 10 ns) và áp input, theo đúng thứ tự thời gian của tb/tb_top.sv:
//   reset: v=0, rst_n=0, #1, 2 cạnh clock, rst_n=1, #1
//   mỗi chu kỳ: đặt v, #1, cạnh lên (#5), cạnh xuống (#5)
//   kết thúc test: v=0 và một xung lấy mẫu `smp` KHÔNG kèm cạnh clk, để monitor lấy mẫu cuối
//   mà DUT không đổi trạng thái (bộ nhớ không reset như FIFO RX của UART giữ nguyên, giống harness gốc).
class m19_driver extends uvm_driver #(m19_item);
  `uvm_component_utils(m19_driver)
  virtual m19_if vif;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void build_phase(uvm_phase phase);
    if (!uvm_config_db#(virtual m19_if)::get(this, "", "vif", vif))
      `uvm_fatal("NOVIF", "khong co virtual interface")
  endfunction
  task tick(); #5 vif.clk = 1; vif.smp = 1; #5 vif.clk = 0; vif.smp = 0; endtask
  task sample_only(); #5 vif.smp = 1; #5 vif.smp = 0; endtask
  task do_reset();
    vif.in_test = 0; vif.last = 0; vif.v = 0; vif.rst_n = 0; #1;
    tick(); tick();
    vif.rst_n = 1; #1;
  endtask
  task run_phase(uvm_phase phase);
    forever begin
      seq_item_port.get_next_item(req);
      if (req.first) do_reset();
      vif.test_id = req.test_id;
      if (!req.nodrive) begin
        vif.in_test = 1; vif.last = 0; vif.v = req.v; #1;
        tick();
      end
      if (req.last) begin
        vif.in_test = 1; vif.last = 1; vif.v = 0; #1;
        sample_only();
        vif.in_test = 0; vif.last = 0;
      end
      seq_item_port.item_done();
    end
  endtask
endclass

// Monitor: mỗi cạnh lên trong test, gửi một m19_item (input + output) ra analysis port.
class m19_monitor extends uvm_monitor;
  `uvm_component_utils(m19_monitor)
  virtual m19_if vif;
  uvm_analysis_port #(m19_item) ap;
  function new(string name, uvm_component parent); super.new(name, parent); ap = new("ap", this); endfunction
  function void build_phase(uvm_phase phase);
    if (!uvm_config_db#(virtual m19_if)::get(this, "", "vif", vif))
      `uvm_fatal("NOVIF", "khong co virtual interface")
  endfunction
  task run_phase(uvm_phase phase);
    forever begin
      @(vif.mcb);
      if (vif.mcb.in_test) begin
        m19_item t = m19_item::type_id::create("mon");
        t.v = vif.mcb.v; t.test_id = vif.mcb.test_id; t.end_sample = vif.mcb.last;
        t.o[0] = vif.mcb.o0; t.o[1] = vif.mcb.o1; t.o[2] = vif.mcb.o2;
        ap.write(t);
      end
    end
  endtask
endclass

class m19_agent extends uvm_agent;
  `uvm_component_utils(m19_agent)
  m19_sequencer sqr; m19_driver drv; m19_monitor mon;
  function new(string name, uvm_component parent); super.new(name, parent); endfunction
  function void build_phase(uvm_phase phase);
    sqr = m19_sequencer::type_id::create("sqr", this);
    drv = m19_driver::type_id::create("drv", this);
    mon = m19_monitor::type_id::create("mon", this);
  endfunction
  function void connect_phase(uvm_phase phase);
    drv.seq_item_port.connect(sqr.seq_item_export);
  endfunction
endclass
