// Mô phỏng AIG 64 luồng song song: mỗi luồng một mutant (mutsel khác nhau), cùng stimulus.
#include <cstdint>
#include <vector>
#include <cstring>
using namespace std;
struct Aig { int M, I, L, O, A; vector<unsigned> lnext, out, a0, a1; };
extern "C" {
// vb[i]: bit của v nối vào input i (-1 không phải v); mb[i]: bit mutsel; rst: chỉ số input rst_n. diff: chỉ số output "khác nhau".
// pg/pm: cặp latch golden/mutant. first[l] = chu kỳ lộ ra output (-1 nếu không); inf[l] = chu kỳ đầu tiên trạng thái đã lệch mà chưa lộ (-1);
// ninf[l] = số chu kỳ lệch ngầm. cut>=0: ghi trạng thái luồng 0 trước chu kỳ cut vào st.
void aigsim(void* p, const uint32_t* stim, int n, const int* vb, const int* mb, int rst, const uint32_t* sel, int lanes, int diff,
            const int* pg, const int* pm, int np, int* first, int* inf, int* ninf, int cut, uint8_t* st) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1; vector<uint64_t> v(g.M + 1, 0), nx(nL);
  auto lit = [&](unsigned l) { return (l & 1) ? ~v[l >> 1] : v[l >> 1]; };
  for (int i = 0; i < nI; i++) if (mb[i] >= 0) { uint64_t x = 0; for (int l = 0; l < lanes; l++) x |= (uint64_t)((sel[l] >> mb[i]) & 1) << l; v[i + 1] = x; }
  for (int l = 0; l < lanes; l++) first[l] = inf[l] = -1, ninf[l] = 0;
  uint64_t dead = lanes == 64 ? 0 : ~((1ULL << lanes) - 1);
  for (int t = -2; t < n; t++) {
    if (t == cut) { for (int i = 0; i < nL; i++) st[i] = v[nI + 1 + i] & 1; if (cut >= 0) return; }
    for (int i = 0; i < nI; i++) if (vb[i] >= 0) v[i + 1] = (t >= 0 && ((stim[t] >> vb[i]) & 1)) ? ~0ULL : 0;
    if (rst >= 0) v[rst + 1] = t >= 0 ? ~0ULL : 0;
    for (int i = 0; i < g.A; i++) v[base + i] = lit(g.a0[i]) & lit(g.a1[i]);
    if (t >= 0) { uint64_t d = lit(g.out[diff]) & ~dead; if (d) { for (int l = 0; l < lanes; l++) if ((d >> l) & 1) first[l] = t; dead |= d; if (cut < 0 && !~dead) return; } }
    for (int i = 0; i < nL; i++) nx[i] = lit(g.lnext[i]);
    for (int i = 0; i < nL; i++) v[nI + 1 + i] = nx[i];
    if (t >= 0) { uint64_t d = 0; for (int i = 0; i < np; i++) d |= v[nI + 1 + pg[i]] ^ v[nI + 1 + pm[i]]; d &= ~dead;
      if (d) for (int l = 0; l < lanes; l++) if ((d >> l) & 1) { if (inf[l] < 0) inf[l] = t + 1; ninf[l]++; } }
  }
  if (cut == n) for (int i = 0; i < nL; i++) st[i] = v[nI + 1 + i] & 1;
}
}
extern "C" void aigtrace(void* p, const uint32_t* stim, int n, const int* vb, int rst, const int* lt, int nl, uint8_t* o) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1; vector<char> v(g.M + 1, 0), nx(nL); auto lit = [&](unsigned l) { return (char)(v[l >> 1] ^ (l & 1)); };
  for (int t = -2; t < n; t++) { for (int i = 0; i < nI; i++) if (vb[i] >= 0) v[i + 1] = t >= 0 && ((stim[t] >> vb[i]) & 1);
    if (rst >= 0) v[rst + 1] = t >= 0; if (t >= 0) for (int i = 0; i < nl; i++) o[(size_t)t * nl + i] = v[nI + 1 + lt[i]];
    for (int i = 0; i < g.A; i++) v[base + i] = lit(g.a0[i]) & lit(g.a1[i]);
    for (int i = 0; i < nL; i++) nx[i] = lit(g.lnext[i]); for (int i = 0; i < nL; i++) v[nI + 1 + i] = nx[i]; } }
extern "C" void aighits(void* p, const uint32_t* stim, int n, const int* vb, int rst, const int* oi, int no, uint8_t* o) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1; vector<char> v(g.M + 1, 0), nx(nL); auto lit = [&](unsigned l) { return (char)(v[l >> 1] ^ (l & 1)); };
  for (int t = -2; t < n; t++) { for (int i = 0; i < nI; i++) if (vb[i] >= 0) v[i + 1] = t >= 0 && ((stim[t] >> vb[i]) & 1);
    if (rst >= 0) v[rst + 1] = t >= 0; for (int i = 0; i < g.A; i++) v[base + i] = lit(g.a0[i]) & lit(g.a1[i]);
    if (t >= 0) for (int i = 0; i < no; i++) o[(size_t)t * no + i] = lit(g.out[oi[i]]);
    for (int i = 0; i < nL; i++) nx[i] = lit(g.lnext[i]); for (int i = 0; i < nL; i++) v[nI + 1 + i] = nx[i]; } }
