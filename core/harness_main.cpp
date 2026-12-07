// Harness chung: mỗi test reset 2 chu kỳ rồi chạy từng chu kỳ.
// Với mỗi chu kỳ: sample trạng thái hiện tại (trước cạnh), áp input, cạnh lên.
// Trace: sample trước mỗi chu kỳ + 1 sample cuối -> (ncyc+1)*NOUT word.
// Hai chế độ:
//   V<top> in.bin out.bin : chạy một batch từ file rồi thoát (tương thích cũ)
//   V<top> --server       : tiến trình thường trú (kiểu fuzz server của RFUZZ/DirectFuzz),
//                           đọc liên tiếp các batch từ stdin, trả trace qua stdout, reset nhanh
//                           giữa các test, không khởi động lại simulator.
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include "verilated.h"
#include HARNESS

static bool run_batch(TOP* d, FILE* fi, FILE* fo) {
  uint32_t nt; if (fread(&nt, 4, 1, fi) != 1) return false;
  std::vector<uint32_t> in, out;
  for (uint32_t t = 0; t < nt; t++) {
    uint32_t nc; if (fread(&nc, 4, 1, fi) != 1) return false;
    in.resize(nc); if (nc && fread(in.data(), 4, nc, fi) != nc) return false;
    out.assign((size_t)(nc + 1) * NOUT, 0);
    apply(d, 0); d->clk = 0; d->rst_n = 0; d->eval();
    for (int i = 0; i < 2; i++) { d->clk = 1; d->eval(); d->clk = 0; d->eval(); }
    d->rst_n = 1; d->eval();
    for (uint32_t c = 0; c < nc; c++) {
      apply(d, in[c]); d->eval();
      sample(d, &out[(size_t)c * NOUT]);
      d->clk = 1; d->eval(); d->clk = 0; d->eval();
    }
    apply(d, 0); d->eval(); sample(d, &out[(size_t)nc * NOUT]);
    fwrite(&nc, 4, 1, fo); fwrite(out.data(), 4, out.size(), fo);
  }
  fflush(fo);
  return true;
}

int main(int argc, char** argv) {
  Verilated::commandArgs(argc, argv);
  TOP* d = new TOP;
  if (argc > 1 && !strcmp(argv[1], "--server")) {
    while (run_batch(d, stdin, stdout)) {}
  } else {
    FILE* fi = fopen(argv[1], "rb"); FILE* fo = fopen(argv[2], "wb");
    if (!run_batch(d, fi, fo)) return 1;
    fclose(fo);
  }
  delete d; return 0;
}
