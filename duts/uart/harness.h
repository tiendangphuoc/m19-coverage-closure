#include "Vuart.h"
#define TOP Vuart
#define NOUT 2
// input: [0]cfg_wr [6:1]cfg_in [7]tx_wr [15:8]tx_data [16]rx_rd [17]rx_line [18]clr_err
static inline void apply(TOP* d, uint32_t v) {
  d->cfg_wr = v & 1; d->cfg_in = (v >> 1) & 0x3f; d->tx_wr = (v >> 7) & 1; d->tx_data = (v >> 8) & 0xff;
  d->rx_rd = (v >> 16) & 1; d->rx_line = (v >> 17) & 1; d->clr_err = (v >> 18) & 1;
}
// out0: [0]tx_line [1]tx_full [2]tx_empty [3]rx_valid [11:4]rx_data [12]rx_full [13]perr [14]ferr
//       [15]brk [16]ovr [17]cfg_err [20:18]txst [23:21]rxst [26:24]txcnt [29:27]rxcnt
// out1: [5:0]cfg [6]rx_done [14:7]rx_last
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->tx_line | (d->tx_full << 1) | (d->tx_empty << 2) | (d->rx_valid << 3) | (d->rx_data << 4) |
         (d->rx_full << 12) | (d->perr << 13) | (d->ferr << 14) | (d->brk << 15) | (d->ovr << 16) |
         (d->cfg_err << 17) | (d->txst << 18) | (d->rxst << 21) | (d->txcnt << 24) | ((uint32_t)d->rxcnt << 27);
  o[1] = d->cfg_o | (d->rx_done << 6) | (d->rx_last << 7);
}
