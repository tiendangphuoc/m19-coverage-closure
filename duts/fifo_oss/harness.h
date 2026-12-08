#include "Vfifo_oss_top.h"
#define TOP Vfifo_oss_top
#define NOUT 2
// input: [0]s_req [8:1]s_data [9]s_last [10]s_user [11]m_tready [12]pause_req
static inline void apply(TOP* d, uint32_t v) {
  d->s_req = v & 1; d->s_data = (v >> 1) & 0xff; d->s_last = (v >> 9) & 1; d->s_user = (v >> 10) & 1;
  d->m_tready = (v >> 11) & 1; d->pause_req = (v >> 12) & 1;
}
// out0: [0]s_tready [1]s_tvalid [9:2]s_tdata [10]s_tlast [11]s_tuser [12]m_tvalid [20:13]m_tdata [21]m_tlast
//       [22]m_tuser [23]ovf [24]bad [25]good [26]pause_ack ; out1: [4:0]depth [9:5]depth_commit
static inline void sample(TOP* d, uint32_t* o) {
  o[0] = d->s_tready | (d->s_tvalid << 1) | (d->s_tdata << 2) | (d->s_tlast << 10) | (d->s_tuser << 11) |
         (d->m_tvalid << 12) | (d->m_tdata << 13) | (d->m_tlast << 21) | (d->m_tuser << 22) |
         (d->ovf << 23) | (d->bad << 24) | (d->good << 25) | (d->pause_ack << 26);
  o[1] = d->depth | (d->depth_commit << 5);
}
