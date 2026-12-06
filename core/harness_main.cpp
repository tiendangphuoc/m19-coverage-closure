// Harness chung: đọc batch stimulus, mỗi test reset 2 chu kỳ rồi chạy từng chu kỳ.
// Với mỗi chu kỳ: sample trạng thái hiện tại (trước cạnh), áp input, cạnh lên.
// Trace: sample trước mỗi chu kỳ + 1 sample cuối -> (ncyc+1)*NOUT word.
#include <cstdio>
#include <cstdint>
#include <vector>
#include "verilated.h"
#include HARNESS
int main(int argc, char** argv) {
  Verilated::commandArgs(argc, argv);
  FILE* fi = fopen(argv[1], "rb"); FILE* fo = fopen(argv[2], "wb");
  uint32_t nt; if (fread(&nt, 4, 1, fi) != 1) return 1;
  TOP* d = new TOP;
  std::vector<uint32_t> in, out;
  for (uint32_t t = 0; t < nt; t++) {
    uint32_t nc; if (fread(&nc, 4, 1, fi) != 1) return 1;
    in.resize(nc); if (nc && fread(in.data(), 4, nc, fi) != nc) return 1;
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
  fclose(fo); delete d; return 0;
}
