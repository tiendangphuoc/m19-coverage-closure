// Gói UVM của đồ án M19. Biên dịch với đúng một trong IP_FIFO / IP_CACHE / IP_UART / IP_FIFO_OSS.
package m19_pkg;
  import uvm_pkg::*;
  `include "uvm_macros.svh"
  // số word output (o0..o2) của IP, khớp với tb/io_<ip>.svh và duts/<ip>/dut.py: NOUT
`ifdef IP_FIFO
  localparam int NOUT = 1;
`elsif IP_CACHE
  localparam int NOUT = 3;
`elsif IP_FIFO_OSS
  localparam int NOUT = 2;
`else
  localparam int NOUT = 2;
`endif

  `include "m19_item.svh"        // transaction: 1 chu kỳ input (driver) / 1 mẫu input+output (monitor)
  `include "m19_agent.svh"       // sequencer, driver, monitor, agent
  `include "m19_base.svh"        // lớp cơ sở cho scoreboard/coverage: gom mẫu theo test
  `include "m19_trace_writer.svh"
`ifdef IP_FIFO
  `include "fifo_sb.svh"
  `include "fifo_cov.svh"
  typedef fifo_sb  ip_sb;
  typedef fifo_cov ip_cov;
`elsif IP_CACHE
  `include "cache_sb.svh"
  `include "cache_cov.svh"
  typedef cache_sb  ip_sb;
  typedef cache_cov ip_cov;
`elsif IP_FIFO_OSS
  `include "fifo_oss_sb.svh"
  `include "fifo_oss_cov.svh"
  typedef fifo_oss_sb  ip_sb;
  typedef fifo_oss_cov ip_cov;
`elsif IP_UART
  `include "uart_sb.svh"
  `include "uart_cov.svh"
  typedef uart_sb  ip_sb;
  typedef uart_cov ip_cov;
`endif
  `include "m19_seq.svh"         // sequence đọc file stimulus do Python sinh + sequence ngẫu nhiên có ràng buộc
  `include "m19_env.svh"
  `include "m19_test.svh"
endpackage
