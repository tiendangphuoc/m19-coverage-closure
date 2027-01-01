// Thư viện cho Python: chạy một làn tăng tốc (mô phỏng Verilator của đúng RTL nạp FPGA).
#include "Vhyaccel_lane.h"
#include "verilated.h"
#include <cstring>
#include <cstdint>
struct S { VerilatedContext c; Vhyaccel_lane* t; };
static void ck(Vhyaccel_lane* t) { t->clk = 1; t->eval(); t->clk = 0; t->eval(); }
double sc_time_stamp() { return 0; }
extern "C" {
void* mk() { auto* s = new S; s->t = new Vhyaccel_lane(&s->c); auto* t = s->t; t->clk = 0; t->rst_n = 0; t->eval(); ck(t); ck(t); t->rst_n = 1; t->eval(); return s; }
void clr(void* p, const uint32_t* m, int w) { auto* t = ((S*)p)->t; memcpy((void*)&t->clr_mask, m, 4 * w); t->clr = 1; ck(t); t->clr = 0; t->eval(); }
void ram(void* p, const uint64_t* d, int n) { auto* t = ((S*)p)->t; t->ram_we = 1; for (int i = 0; i < n; i++) { t->ram_wa = i; t->ram_wd = d[i]; ck(t); } t->ram_we = 0; t->eval(); }
void tab(void* p, const uint8_t* d) { auto* t = ((S*)p)->t; t->tab_we = 1; for (int i = 0; i < 64; i++) { t->tab_wa = i; t->tab_wd = d[i]; ck(t); } t->tab_we = 0; t->eval(); }
// trả về số chu kỳ; lg: mỗi dòng (phiên u64, chu kỳ u64, mới w u32). cap: ghi lại v và hit của các chu kỳ chạy
int64_t go(void* p, uint64_t ep, uint32_t nep, int uni, int plen, int* nlog, uint64_t* lg, int w, uint64_t* capv, uint32_t* caph, int* ncap, uint64_t* capp) {
  auto* t = ((S*)p)->t; t->ep0 = ep; t->nep = nep; t->uniform = uni & 1; t->steer = uni >> 1; t->plen = plen; t->go = 1; ck(t); t->go = 0; t->eval(); int k = 0;
  while (t->busy) { if (capv && t->dbg_en) { capv[k] = t->dbg_v; if (capp) capp[k] = t->dbg_prov; if (caph) memcpy(caph + k * w, (void*)&t->dbg_hit, 4 * w); k++; } ck(t); }
  ck(t); ck(t); *nlog = t->logn;
  for (int i = 0; i < t->logn; i++) { t->log_ra = i; ck(t); uint32_t b[40] = {0}; memcpy(b, (void*)&t->log_rd, sizeof(t->log_rd)); uint64_t* q = lg + i * (2 + 24);
    q[0] = b[0] | ((uint64_t)(b[1] & 0xff) << 32); q[1] = (b[1] >> 8) & 0xffff; uint32_t* o = (uint32_t*)(q + 2); memset(o, 0, 192); for (int j = 0; j < w; j++) o[j] = (b[1 + j] >> 24) | (b[2 + j] << 8); }
  if (ncap) *ncap = k; return t->ncyc; }
void cov(void* p, uint32_t* o, int w) { memcpy(o, (void*)&((S*)p)->t->covered, 4 * w); }
}
