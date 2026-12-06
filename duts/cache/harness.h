#include "Vcache_top.h"
#define TOP Vcache_top
#define NOUT 3
// input: [0]req [1]we [9:2]addr [17:10]wdata [18]mem_ack [19]flush [20]inv
static inline void apply(TOP* d, uint32_t v) {
  d->req = v & 1; d->we = (v >> 1) & 1; d->addr = (v >> 2) & 0xff; d->wdata = (v >> 10) & 0xff;
  d->mem_ack = (v >> 18) & 1; d->flush = (v >> 19) & 1; d->inv = (v >> 20) & 1;
}
// out0: [0]ready [8:1]rdata [11:9]st [12]mem_req [13]mem_we [21:14]mem_addr [29:22]mem_wdata
// out1: [15:0]valid [31:16]dirty ; out2: [7:0]lru [8]hway [9]vway
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->ready | (d->rdata << 1) | (d->st << 9) | (d->mem_req << 12) | (d->mem_we << 13) |
         ((uint32_t)d->mem_addr << 14) | ((uint32_t)d->mem_wdata << 22);
  o[1] = d->valid_v | ((uint32_t)d->dirty_v << 16);
  o[2] = d->lru_v | (d->dbg_hway << 8) | (d->dbg_vway << 9);
}
