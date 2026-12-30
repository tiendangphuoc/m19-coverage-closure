// BMC gieo từ trạng thái cụ thể trên AIG nhị phân (yosys write_aiger). Trải khung với lan truyền hằng số và băm cấu trúc,
// chỉ trong vùng ảnh hưởng (cone) của bin mục tiêu, rồi hỏi CaDiCaL: có chuỗi input <= K chu kỳ nào làm hit[target]=1 không.
#include <cadical.hpp>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <unordered_map>
#include <vector>
#include <string>
using namespace std;
struct Aig { int M, I, L, O, A; vector<unsigned> lnext, out, a0, a1; };
extern "C" {
void* aig_load(const char* fn) {
  FILE* f = fopen(fn, "rb"); if (!f) return nullptr; Aig* g = new Aig; char h[8];
  if (fscanf(f, "%3s %d %d %d %d %d\n", h, &g->M, &g->I, &g->L, &g->O, &g->A) != 6) return nullptr;
  char line[256];
  for (int i = 0; i < g->L; i++) { unsigned x; if (!fgets(line, 256, f)) return nullptr; sscanf(line, "%u", &x); g->lnext.push_back(x); }
  for (int i = 0; i < g->O; i++) { unsigned x; if (!fgets(line, 256, f)) return nullptr; sscanf(line, "%u", &x); g->out.push_back(x); }
  auto dec = [&]() { unsigned x = 0, s = 0; int c; while ((c = getc(f)) & 0x80) { x |= (c & 0x7f) << s; s += 7; } return x | (c << s); };
  for (int i = 0; i < g->A; i++) { unsigned l = 2 * (g->I + g->L + i + 1), d0 = dec(), d1 = dec(); g->a0.push_back(l - d0); g->a1.push_back(l - d0 - d1); }
  fclose(f); return g;
}
void aig_info(void* p, int* o) { Aig* g = (Aig*)p; o[0] = g->I; o[1] = g->L; o[2] = g->O; o[3] = g->A; }
// state: L byte 0/1; fix: K*I byte (0/1 = hằng, 2 = tự do); hold[i]=1: input i tự do nhưng không đổi trong cả đoạn.
// Trả về: >0 = độ dài đoạn (SAT), 0 = UNSAT trong K, -1 = hết giới hạn. win: K*I byte (2 = không nằm trong công thức).
int bmc(void* p, const uint8_t* state, int target, int K, const uint8_t* fix, const uint8_t* hold, int climit, uint8_t* win, int64_t* st) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1;
  vector<char> need(g.M + 1, 0); vector<int> stk{(int)(g.out[target] >> 1)};
  while (!stk.empty()) { int x = stk.back(); stk.pop_back(); if (need[x]) continue; need[x] = 1;
    if (x >= base) { stk.push_back(g.a0[x - base] >> 1); stk.push_back(g.a1[x - base] >> 1); }
    else if (x > nI) stk.push_back(g.lnext[x - nI - 1] >> 1); }
  vector<int> ands, lats; for (int i = 0; i < g.A; i++) if (need[base + i]) ands.push_back(i);
  for (int i = 0; i < nL; i++) if (need[nI + 1 + i]) lats.push_back(i);
  CaDiCaL::Solver s; int nv = 1; s.add(1); s.add(0);          // biến 1 = hằng đúng
  unordered_map<uint64_t, int> h; vector<int> val(g.M + 1, -1), ls(nL), hv(nI, 0);
  vector<int> iv((size_t)K * nI, 0), tg; int64_t nand = 0;
  for (int i : lats) ls[i] = state[i] ? 1 : -1;
  auto lit = [&](unsigned l) { int v = val[l >> 1]; return (l & 1) ? -v : v; };
  auto mkand = [&](int a, int b) { if (a == -1 || b == -1 || a == -b) return -1; if (a == 1) return b; if (b == 1 || a == b) return a;
    if (a > b) swap(a, b); uint64_t k = ((uint64_t)(uint32_t)a << 32) | (uint32_t)b; auto it = h.find(k); if (it != h.end()) return it->second;
    int v = ++nv; nand++; s.add(-v); s.add(a); s.add(0); s.add(-v); s.add(b); s.add(0); s.add(v); s.add(-a); s.add(-b); s.add(0); h[k] = v; return v; };
  int chk = 8, prev = 0, res = 0; s.limit("conflicts", climit);
  for (int t = 0; t < K && res == 0; t++) {
    val[0] = -1;
    for (int i = 0; i < nI; i++) if (need[i + 1]) { int f = fix[(size_t)t * nI + i], x;
      if (f < 2) x = f ? 1 : -1; else if (hold[i]) { if (!hv[i]) hv[i] = ++nv; x = hv[i]; } else x = ++nv;
      val[i + 1] = x; iv[(size_t)t * nI + i] = x; }
    for (int i : lats) val[nI + 1 + i] = ls[i];
    for (int i : ands) val[base + i] = mkand(lit(g.a0[i]), lit(g.a1[i]));
    tg.push_back(lit(g.out[target]));
    for (int i : lats) ls[i] = lit(g.lnext[i]);
    if (t + 1 == chk || t + 1 == K) {                          // hỏi theo cửa sổ (8, 16, 32, ...): chạm ở chu kỳ nào trong cửa sổ cũng được
      chk *= 2; bool any = false; int act = ++nv; s.add(-act);
      for (int j = prev; j <= t; j++) if (tg[j] != -1) { any = true; s.add(tg[j]); }
      s.add(0);
      if (any) { s.assume(act); s.limit("conflicts", climit); int r = s.solve();
        if (r == 10) { int d = t + 1; for (int j = prev; j <= t; j++) if (tg[j] == 1 || (tg[j] != -1 && s.val(tg[j]) > 0)) { d = j + 1; break; }
          for (int j = 0; j < d; j++) for (int i = 0; i < nI; i++) { int x = iv[(size_t)j * nI + i];
            win[(size_t)j * nI + i] = x == 0 ? 2 : x == 1 ? 1 : x == -1 ? 0 : (s.val(x) > 0); }
          res = d; }
        else if (r == 0) res = -1; }
      s.add(-act); s.add(0); prev = t + 1; }
  }
  st[0] = nand; st[1] = ands.size(); st[2] = lats.size(); return res;
}
}
