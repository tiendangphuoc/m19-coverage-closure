#include "Vcache_oss_top.h"
#define TOP Vcache_oss_top
#define NOUT 4
// input: [0]req [1]branch [2]ready [3]gnt_en [4]rv_en [5]enable [6]inval [21:7]addr[15:1]
static inline void apply(TOP* d, uint32_t v) {
  d->req = v & 1; d->branch = (v >> 1) & 1; d->ready = (v >> 2) & 1; d->gnt_en = (v >> 3) & 1;
  d->rv_en = (v >> 4) & 1; d->enable = (v >> 5) & 1; d->inval = (v >> 6) & 1; d->addr_hw = (v >> 7) & 0x7fff;
}
// out0 rdata, out1 addr_o, out3 instr_addr
// out2: [0]valid [1]err [2]err_plus2 [3]instr_req [4]instr_gnt [5]instr_rvalid [6]instr_err [7]busy
//       [9:8]tag_req [10]tag_we [12:11]data_req [13]data_we [14]ecc_err [22:15]tag_addr
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->rdata; o[1] = d->addr_o; o[3] = d->instr_addr;
  o[2] = d->valid | (d->err << 1) | (d->err_plus2 << 2) | (d->instr_req << 3) | (d->instr_gnt << 4) |
         (d->instr_rvalid << 5) | (d->instr_err << 6) | (d->busy << 7) | (d->tag_req << 8) | (d->tag_we << 10) |
         (d->data_req << 11) | (d->data_we << 13) | (d->ecc_err << 14) | ((uint32_t)d->tag_addr << 15);
}
