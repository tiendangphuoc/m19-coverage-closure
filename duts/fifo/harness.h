#include "Vfifo.h"
#define TOP Vfifo
#define NOUT 1
// input word: [0]push [1]pop [2]flush [3]clr_err [11:4]din [16:12]cfg_af [21:17]cfg_ae
static inline void apply(TOP* d, uint32_t v) {
  d->push = v & 1; d->pop = (v >> 1) & 1; d->flush = (v >> 2) & 1; d->clr_err = (v >> 3) & 1;
  d->din = (v >> 4) & 0xff; d->cfg_af = (v >> 12) & 0x1f; d->cfg_ae = (v >> 17) & 0x1f;
}
// output word (trạng thái SAU cạnh clock; giá trị trước khi áp input mới):
// [7:0]dout [8]full [9]empty [10]af [11]ae [12]ovf [13]udf [19:14]count
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->dout | (d->full << 8) | (d->empty << 9) | (d->almost_full << 10) |
         (d->almost_empty << 11) | (d->overflow << 12) | (d->underflow << 13) | (d->count << 14);
}
