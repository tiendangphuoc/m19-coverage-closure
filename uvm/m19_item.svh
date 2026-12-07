// Một transaction = một chu kỳ.
//  - Phía driver: word input `v` của chu kỳ đó (+ cờ first/last để driver reset/kết thúc test).
//  - Phía monitor: thêm output o[0..2] lấy mẫu trước cạnh lên.
class m19_item extends uvm_sequence_item;
  rand bit [31:0] v;
  int unsigned    test_id;
  bit             first;     // chu kỳ đầu của test: driver reset DUT trước
  bit             last;      // chu kỳ cuối của test: driver thêm 1 mẫu kết thúc (v = 0)
  bit             nodrive;   // test rỗng (0 chu kỳ): chỉ reset + mẫu kết thúc
  bit [31:0]      o[3];      // chỉ monitor điền
  bit             end_sample;// mẫu kết thúc (sau chu kỳ cuối)

  `uvm_object_utils(m19_item)
  function new(string name = "m19_item"); super.new(name); endfunction

  function string convert2string();
    return $sformatf("t%0d v=%08h o=%08h %08h %08h%s", test_id, v, o[0], o[1], o[2], end_sample ? " END" : "");
  endfunction
endclass
