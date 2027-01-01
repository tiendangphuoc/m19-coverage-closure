// Mô phỏng AIG và BMC gieo từ trạng thái cho lõi PicoRV32 (v rộng 61 bit). Phần mã hóa giống hybrid/bmc.cpp.
#include "../hybrid/bmc.cpp"
extern "C" {
// vb[i]: bit của v nối vào input i (-1: không); rst: chỉ số input rst_n. st: trạng thái sau n chu kỳ; hits: n*O byte (có thể null)
void simst(void* p, const uint64_t* v, int n, const int* vb, int rst, uint8_t* st, uint8_t* hits) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1; vector<char> x(g.M + 1, 0), nx(nL); auto lit = [&](unsigned l) { return (char)(x[l >> 1] ^ (l & 1)); };
  for (int t = -3; t < n; t++) { for (int i = 0; i < nI; i++) if (vb[i] >= 0) x[i + 1] = t >= 0 && ((v[t] >> vb[i]) & 1);
    if (rst >= 0) x[rst + 1] = t >= 0; for (int i = 0; i < g.A; i++) x[base + i] = lit(g.a0[i]) & lit(g.a1[i]);
    if (hits && t >= 0) for (int i = 0; i < g.O; i++) hits[(size_t)t * g.O + i] = lit(g.out[i]);
    for (int i = 0; i < nL; i++) nx[i] = lit(g.lnext[i]); for (int i = 0; i < nL; i++) x[nI + 1 + i] = nx[i]; }
  for (int i = 0; i < nL; i++) st[i] = x[nI + 1 + i]; }
}
// Như bmc() nhưng chỉ hỏi ở mấy chu kỳ cuối (from..K-1) và chỉ sinh mệnh đề cho phần thật sự ảnh hưởng tới mục tiêu sau khi trải khung.
extern "C" int bmcw(void* p, const uint8_t* state, int target, int K, int from, const uint8_t* fix, int climit, uint8_t* win, int64_t* st) {
  Aig& g = *(Aig*)p; int nI = g.I, nL = g.L, base = nI + nL + 1; vector<char> need(g.M + 1, 0); vector<int> stk{(int)(g.out[target] >> 1)};
  while (!stk.empty()) { int x = stk.back(); stk.pop_back(); if (need[x]) continue; need[x] = 1; if (x >= base) { stk.push_back(g.a0[x - base] >> 1); stk.push_back(g.a1[x - base] >> 1); } else if (x > nI) stk.push_back(g.lnext[x - nI - 1] >> 1); }
  vector<int> ands, lats; for (int i = 0; i < g.A; i++) if (need[base + i]) ands.push_back(i); for (int i = 0; i < nL; i++) if (need[nI + 1 + i]) lats.push_back(i);
  unordered_map<uint64_t, int> h; vector<int> val(g.M + 1, -1), ls(nL), iv((size_t)K * nI, 0), A(2, 0), C(2, 0), tg; int nv = 1;
  for (int i : lats) ls[i] = state[i] ? 1 : -1; auto lit = [&](unsigned l) { int v = val[l >> 1]; return (l & 1) ? -v : v; }; auto nw = [&]() { A.push_back(0); C.push_back(0); return ++nv; };
  auto mk = [&](int a, int b) { if (a == -1 || b == -1 || a == -b) return -1; if (a == 1) return b; if (b == 1 || a == b) return a; if (a > b) swap(a, b);
    uint64_t k = ((uint64_t)(uint32_t)a << 32) | (uint32_t)b; auto it = h.find(k); if (it != h.end()) return it->second; int v = nw(); A[v] = a; C[v] = b; h[k] = v; return v; };
  for (int t = 0; t < K; t++) { if (nv > 250000) { st[0] = nv; return -2; } val[0] = -1; for (int i = 0; i < nI; i++) if (need[i + 1]) { int f = fix[(size_t)t * nI + i], x = f < 2 ? (f ? 1 : -1) : nw(); val[i + 1] = x; iv[(size_t)t * nI + i] = x; }
    for (int i : lats) val[nI + 1 + i] = ls[i]; for (int i : ands) val[base + i] = mk(lit(g.a0[i]), lit(g.a1[i])); if (t >= from) tg.push_back(lit(g.out[target])); for (int i : lats) ls[i] = lit(g.lnext[i]); }
  CaDiCaL::Solver s; s.add(1); s.add(0); vector<char> seen(nv + 1, 0); vector<int> q; int nc = 0; bool any = false;
  for (int x : tg) if (x != -1) { any = true; s.add(x); q.push_back(abs(x)); } if (!any) { st[0] = 0; return 0; } s.add(0);
  while (!q.empty()) { int v = q.back(); q.pop_back(); if (seen[v]) continue; seen[v] = 1; if (!A[v]) continue; nc++; int a = A[v], b = C[v]; s.add(-v); s.add(a); s.add(0); s.add(-v); s.add(b); s.add(0); s.add(v); s.add(-a); s.add(-b); s.add(0); q.push_back(abs(a)); q.push_back(abs(b)); }
  st[0] = nc; s.limit("conflicts", climit); int r = s.solve(); if (r == 0) return -1; if (r == 20) return 0;
  int d = K; for (size_t j = 0; j < tg.size(); j++) if (tg[j] == 1 || (tg[j] != -1 && s.val(tg[j]) > 0)) { d = from + j + 1; break; }
  for (int j = 0; j < d; j++) for (int i = 0; i < nI; i++) { int x = iv[(size_t)j * nI + i]; win[(size_t)j * nI + i] = x == 0 ? 2 : x == 1 ? 1 : x == -1 ? 0 : !seen[x] ? 2 : (s.val(x) > 0); }
  return d; }
