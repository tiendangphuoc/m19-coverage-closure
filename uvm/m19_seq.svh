// (1) m19_file_seq: đọc file stimulus do thuật toán Python sinh (core/sim.py: write_stim_txt).
//     Định dạng: dòng 1 = số test; mỗi test: số chu kỳ, rồi từng word input (hex).
//     Đây là cầu nối giữa thuật toán chọn mục tiêu/bandit (Python) và môi trường UVM.
class m19_file_seq extends uvm_sequence #(m19_item);
  `uvm_object_utils(m19_file_seq)
  string fname = "stim.txt";
  function new(string name = "m19_file_seq"); super.new(name); endfunction
  task body();
    int fd, nt, nc, r; bit [31:0] w;
    fd = $fopen(fname, "r");
    if (!fd) `uvm_fatal("STIM", {"không mở được file stimulus ", fname})
    r = $fscanf(fd, "%d", nt);
    for (int t = 0; t < nt; t++) begin
      r = $fscanf(fd, "%d", nc);
      if (nc == 0) begin
        req = m19_item::type_id::create("req");
        start_item(req); req.test_id = t; req.first = 1; req.last = 1; req.nodrive = 1; finish_item(req);
      end
      for (int c = 0; c < nc; c++) begin
        r = $fscanf(fd, "%h", w);
        req = m19_item::type_id::create("req");
        start_item(req);
        req.v = w; req.test_id = t; req.first = c == 0; req.last = c == nc - 1;
        finish_item(req);
      end
    end
    $fclose(fd);
    `uvm_info("STIM", $sformatf("đã áp %0d test từ %s", nt, fname), UVM_LOW)
  endtask
endclass

// (2) m19_rand_seq: sequence ngẫu nhiên có ràng buộc thuần UVM (không cần Python), dùng làm
//     baseline CRT chạy độc lập và để kiểm tra nhanh môi trường. Ràng buộc theo từng IP.
class m19_rand_seq extends uvm_sequence #(m19_item);
  `uvm_object_utils(m19_rand_seq)
  int ntests = 5, ncyc = 400;
  function new(string name = "m19_rand_seq"); super.new(name); endfunction
  task body();
    for (int t = 0; t < ntests; t++) begin
`ifdef IP_FIFO
      bit [4:0] af = 5'($urandom), ae = 5'($urandom);   // ngưỡng cố định trong một test
`elsif IP_UART
      bit [5:0] g = 6'($urandom);
      if ((g[3:2]) == 3) g[3:2] = 0;                    // chỉ cấu hình parity hợp lệ
`endif
      for (int c = 0; c < ncyc; c++) begin
        req = m19_item::type_id::create("req");
        start_item(req);
`ifdef M19_NO_RAND
        // +define+M19_NO_RAND: cùng phân bố nhưng sinh bằng $urandom, không gọi randomize()
        // (dùng khi simulator không có license cho randomize/constraint, ví dụ Questa Starter)
`ifdef IP_FIFO
        req.v = rand_word(c, af, ae);
`elsif IP_UART
        req.v = rand_word(c, 0, 0, g);
`else
        req.v = rand_word(c);
`endif
`elsif IP_FIFO
        // push/pop/flush/clr/din/af/ae
        if (!req.randomize() with { v[2] dist {0 := 99, 1 := 1}; v[3] dist {0 := 99, 1 := 1};
                                    v[16:12] == af; v[21:17] == ae; v[31:22] == 0; })
          `uvm_error("RAND", "randomize lỗi")
`elsif IP_CACHE
        // req/we/addr/wdata/ack/flush/inv
        if (!req.randomize() with { v[0] dist {1 := 6, 0 := 4}; v[1] dist {1 := 3, 0 := 7};
                                    v[18] dist {1 := 8, 0 := 2}; v[19] dist {0 := 300, 1 := 1};
                                    v[20] dist {0 := 300, 1 := 1}; v[31:21] == 0; })
          `uvm_error("RAND", "randomize lỗi")
`elsif IP_FIFO_OSS
        // axis_fifo (mã nguồn mở): req gửi từ, tlast ~1/6, tuser ở từ cuối ~1/10, m_tready, pause thưa
        if (!req.randomize() with { v[0] dist {1 := 7, 0 := 3}; v[9] dist {1 := 1, 0 := 5};
                                    v[10] dist {1 := 1, 0 := 9}; v[11] dist {1 := 7, 0 := 3};
                                    v[12] dist {1 := 1, 0 := 50}; v[31:13] == 0; })
          `uvm_error("RAND", "randomize lỗi")
`else
        // UART: ghi cấu hình ở chu kỳ đầu; ghi TX thưa; đường RX rảnh (mức 1)
        if (!req.randomize() with { v[0] == (c == 0); c == 0 -> v[6:1] == g; v[7] dist {1 := 5, 0 := 95};
                                    v[16] dist {1 := 5, 0 := 95}; v[17] == 1; v[18] dist {0 := 99, 1 := 1};
                                    v[31:19] == 0; })
          `uvm_error("RAND", "randomize lỗi")
`endif
        req.test_id = t; req.first = c == 0; req.last = c == ncyc - 1;
        finish_item(req);
      end
    end
  endtask
`ifdef M19_NO_RAND
  // Bản không dùng randomize() của các ràng buộc ở body(): xác suất của mỗi bit giống hệt khối "dist".
  static function bit p(int num, int den); return $urandom_range(den - 1) < num; endfunction
  function bit [31:0] rand_word(int c, bit [4:0] af = 0, bit [4:0] ae = 0, bit [5:0] g = 0);
    bit [31:0] v = $urandom;
`ifdef IP_FIFO
    v[2] = p(1, 100); v[3] = p(1, 100); v[16:12] = af; v[21:17] = ae; v[31:22] = 0;
`elsif IP_CACHE
    v[0] = p(6, 10); v[1] = p(3, 10); v[18] = p(8, 10); v[19] = p(1, 301); v[20] = p(1, 301); v[31:21] = 0;
`elsif IP_FIFO_OSS
    v[0] = p(7, 10); v[9] = p(1, 6); v[10] = p(1, 10); v[11] = p(7, 10); v[12] = p(1, 51); v[31:13] = 0;
`else
    v[0] = c == 0; if (c == 0) v[6:1] = g; v[7] = p(5, 100); v[16] = p(5, 100); v[17] = 1; v[18] = p(1, 100);
    v[31:19] = 0;
`endif
    return v;
  endfunction
`endif
endclass
