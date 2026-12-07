#include "Vuart_oss_top.h"
#define TOP Vuart_oss_top
#define NOUT 1
// input: [0]s_req [8:1]s_data [9]m_tready [10]rxd [11]loop [14:12]pre
static inline void apply(TOP* d, uint32_t v) {
  d->s_req = v & 1; d->s_data = (v >> 1) & 0xff; d->m_tready = (v >> 9) & 1; d->rxd_in = (v >> 10) & 1;
  d->loop = (v >> 11) & 1; d->pre = (v >> 12) & 7;
}
// out: [0]txd [1]tx_busy [2]rx_busy [3]s_tready [4]m_tvalid [12:5]m_tdata [13]ovr [14]ferr [15]rxd_eff
//      [16]s_tvalid [24:17]s_tdata
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->txd | (d->tx_busy << 1) | (d->rx_busy << 2) | (d->s_tready << 3) | (d->m_tvalid << 4) |
         (d->m_tdata << 5) | (d->ovr << 13) | (d->ferr << 14) | (d->rxd_eff << 15) |
         (d->s_tvalid << 16) | ((uint32_t)d->s_tdata << 17);
}
