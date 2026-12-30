#include "Vaxi_cdma_top.h"
#define TOP Vaxi_cdma_top
#define NOUT 3
// input: [0]d_req [7:1]src [14:8]dst [22:15]len-1 [23]t_ar [24]t_r [25]t_aw [26]t_w [27]t_b [28]e_r [29]e_b [30]e_dec
static inline void apply(TOP* d, uint32_t v) {
  d->d_req = v & 1; d->d_src = (v >> 1) & 0x7f; d->d_dst = (v >> 8) & 0x7f; d->d_len = (v >> 15) & 0xff;
  d->t_ar = (v >> 23) & 1; d->t_r = (v >> 24) & 1; d->t_aw = (v >> 25) & 1; d->t_w = (v >> 26) & 1; d->t_b = (v >> 27) & 1;
  d->e_r = (v >> 28) & 1; d->e_b = (v >> 29) & 1; d->e_dec = (v >> 30) & 1;
}
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->dv | (d->dr << 1) | (d->sv << 2) | (d->serr << 3) | (d->arv << 7) | (d->arr << 8) | (d->rv << 9) | (d->rr << 10) |
         (d->rl << 11) | (d->awv << 12) | (d->awr << 13) | (d->wv << 14) | (d->wr << 15) | (d->wl << 16) | (d->bv << 17) |
         (d->br << 18) | ((d->arlen & 15u) << 19) | ((d->awlen & 15u) << 23) | ((uint32_t)d->wstrb << 27);
  o[1] = d->araddr | ((uint32_t)d->awaddr << 14);
  o[2] = d->q_src | (d->q_dst << 7) | ((uint32_t)d->q_len << 14);
}
