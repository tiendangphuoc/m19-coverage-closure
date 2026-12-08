"""Các phương pháp sinh stimulus. Giao diện chung: propose(k) -> list test, update(tests, hits)."""
import numpy as np
from collections import defaultdict, deque


class Ctx:
    """Trạng thái coverage dùng chung."""
    def __init__(self, dut):
        self.dut = dut
        self.bins = list(dut.BINS)
        self.covered = set()
        self.hits = defaultdict(int)      # số test chạm bin
        self.ntests = 0

    def add(self, hit):
        new = hit - self.covered
        self.covered |= hit
        for b in hit: self.hits[b] += 1
        self.ntests += 1
        return new


def ancestors_covered(b, deps, covered, maxd=6):
    """Tổ tiên đã phủ gần nhất của b theo đồ thị phụ thuộc (BFS)."""
    q = deque([(b, 0)]); seen = {b}; out = []
    while q:
        x, d = q.popleft()
        if x != b and x in covered:
            out.append(x); continue
        if d >= maxd: continue
        for p in deps.get(x, []):
            if p not in seen: seen.add(p); q.append((p, d + 1))
    return out


def dep_distance(deps, bins):
    """dist[b][a]: số bước từ a tới b theo cạnh phụ thuộc (a là tổ tiên của b)."""
    dist = {}
    for b in bins:
        q = deque([(b, 0)]); d = {b: 0}
        while q:
            x, k = q.popleft()
            for p in deps.get(x, []):
                if p not in d: d[p] = k + 1; q.append((p, k + 1))
        dist[b] = d
    return dist


# ----------------------------------------------------------------------------
class CRT:
    """B1: constrained-random với ràng buộc mặc định, không phản hồi."""
    name = "CRT"
    def __init__(self, dut, ctx, rng):
        self.dut, self.ctx, self.rng = dut, ctx, rng
    def propose(self, k):
        return [self.dut.gen(self.dut.DEFAULT, self.rng) for _ in range(k)]
    def update(self, tests, hits): pass


class CRTRandKnob(CRT):
    """B1b: constrained-random mạnh hơn, không phản hồi: mỗi test rút một bộ knob ngẫu nhiên đều
    trong KNOBS (giống một regression CRT gồm nhiều biến thể ràng buộc/cấu hình). Bổ sung sau vòng v3."""
    name = "CRT-RandKnob"
    def propose(self, k):
        out = []
        for _ in range(k):
            kn = {d: v[self.rng.integers(len(v))] for d, v in self.dut.KNOBS.items()}
            out.append(self.dut.gen(kn, self.rng))
        return out


# ----------------------------------------------------------------------------
class Targeted:
    """Khung hướng mục tiêu dùng chung cho B2 (uniform target), đề xuất và ablation.

    target   : 'uniform' | 'difficulty'
    frontier : chỉ nhắm bin đã đủ tiền điều kiện (đồ thị phụ thuộc)
    use_deps : dùng thống kê của tổ tiên đã phủ để suy ra ràng buộc cho bin chưa phủ
    bandit   : Thompson sampling chọn toán tử; False -> chọn đều
    """
    OPS = ["randknob", "knobopt", "mut_havoc", "mut_suffix"]

    def __init__(self, dut, ctx, rng, target="difficulty", frontier=True, use_deps=True,
                 bandit=True, name="Proposed", selector="ts", depth_w=0.0, eta=0.0, use_val=True, mix=0.0):
        """selector: 'ts' (Thompson sampling) | 'ucb' (UCB1) | 'greedy' (không bandit: chọn theo
        trung bình hậu nghiệm, toán tử chọn đều).
        depth_w : hệ số phạt theo độ sâu = số bước tới tổ tiên đã phủ gần nhất trên đồ thị phụ thuộc
                  (0 = chỉ nhắm bin biên như bản cũ; 1 = không phạt).
        eta     : thưởng một phần (near-miss) khi test đạt tiền điều kiện của mục tiêu mà chưa chạm nó."""
        self.dut, self.ctx, self.rng = dut, ctx, rng
        self.target, self.frontier, self.use_deps, self.bandit = target, frontier, use_deps, bandit
        self.selector = selector if bandit else "greedy"
        self.depth_w, self.eta, self.use_val = depth_w, eta, use_val
        self.mix = mix   # xác suất dùng nguồn 'bin hiếm nhất đã phủ' thay cho tổ tiên trên đồ thị
        self.nsel = 0
        self.name = name
        self.kn = list(dut.KNOBS)
        # thống kê knob: a[b][d][l] số test mức l chạm b; n[d][l] số test mức l
        self.n = {d: np.zeros(len(v)) for d, v in dut.KNOBS.items()}
        self.a = defaultdict(lambda: {d: np.zeros(len(v)) for d, v in dut.KNOBS.items()})
        self.tries = defaultdict(int)
        self.opp = defaultdict(int); self.opp_scale = 1.0
        # hậu duệ bắc cầu theo đồ thị phụ thuộc
        ch = defaultdict(set)
        for b, ps in dut.DEPS.items():
            for p_ in ps: ch[p_].add(b)
        self.desc = {}
        for b in dut.BINS:
            seen, st = set(), [b]
            while st:
                x = st.pop()
                for y in ch[x]:
                    if y not in seen: seen.add(y); st.append(y)
            self.desc[b] = seen
        self.seeds = defaultdict(list)         # bin -> [(stim, trace)] đã chạm (tối đa 8)
        self.cut_cache = {}                    # (id seed, bin) -> chu kỳ chạm đầu tiên
        self.prefix_cut = True                 # cắt tiền tố đúng tại điểm đạt trạng thái tiền điều kiện
        self.gamma = 0.98 if bandit else 1.0   # chiết khấu bandit (môi trường không dừng)
        self.op_s = np.ones(len(self.OPS)); self.op_f = np.ones(len(self.OPS))
        self.meta = []

    # ---- chọn mục tiêu ----
    def pick_target(self):
        cov = self.ctx.covered
        unc = [b for b in self.ctx.bins if b not in cov]
        if not unc: return None
        if self.frontier:
            fr = [b for b in unc if all(p in cov for p in self.dut.DEPS.get(b, []))]
            unc = fr or unc
        if self.target == "uniform":
            return unc[self.rng.integers(len(unc))]
        # độ khó: p_b = P(chạm b | test đã đạt mọi tiền điều kiện của b), hậu nghiệm
        # Beta(1, 1 + số "cơ hội" thất bại). Bin có nhiều cơ hội mà vẫn trượt (rất khó hoặc
        # unreachable) bị hạ ưu tiên; bin ít cơ hội được ưu tiên để tạo thêm cơ hội.
        # Giá trị mở khóa: số bin chưa phủ phụ thuộc (bắc cầu) vào b. Lợi ích kỳ vọng của một
        # lần nhắm b = p_b x (1 + số bin được mở khóa). Bin khó nhưng là "cửa ngõ" vẫn được ưu tiên.
        allunc = set(x for x in self.ctx.bins if x not in cov)
        self.nsel += 1
        best, bv = None, -1
        for b in unc:
            o = self.opp[b] / self.opp_scale
            if self.selector == "ts":
                pb = self.rng.beta(1, 1 + o)
            elif self.selector == "ucb":     # UCB1 trên xác suất chạm: trung bình + độ bất định
                pb = 1 / (2 + o) + np.sqrt(2 * np.log(self.nsel + 1) / (1 + self.tries[b]))
            else:                            # tham lam, phá hòa ngẫu nhiên
                pb = 1 / (2 + o) * (1 + 1e-6 * self.rng.random())
            val = 1 + (len(self.desc[b] & allunc) if (self.use_deps and self.use_val) else 0)
            v = pb * val
            if self.use_deps and self.depth_w < 1:
                v *= self.depth_w ** self.depth(b)
            if v > bv: best, bv = b, v
        return best

    def depth(self, b):
        """Số bước từ b tới tổ tiên đã phủ gần nhất (0 nếu mọi tiền điều kiện đã phủ)."""
        deps = self.dut.DEPS.get(b, [])
        if all(p in self.ctx.covered for p in deps): return 0
        q = deque([(b, 0)]); seen = {b}
        while q:
            x, d = q.popleft()
            for p in self.dut.DEPS.get(x, []):
                if p in self.ctx.covered: return d
                if p not in seen: seen.add(p); q.append((p, d + 1))
        return 6

    # ---- suy ra ràng buộc cho mục tiêu ----
    def knobs_for(self, b):
        src = [b]
        anc = self.use_deps and not (self.mix and self.rng.random() < self.mix)
        if anc and self.ctx.hits[b] == 0:
            src = ancestors_covered(b, self.dut.DEPS, self.ctx.covered) or [b]
        if not anc and self.ctx.hits[b] == 0:
            # không có đồ thị: dùng bin hiếm nhất đã phủ làm đại diện
            c = sorted(self.ctx.covered)   # sắp xếp để không phụ thuộc thứ tự băm của set (tái lập được)
            src = [min(c, key=lambda x: self.ctx.hits[x])] if c else [b]
        s = src[self.rng.integers(len(src))]
        k = {}
        for d, lv in self.dut.KNOBS.items():
            a = self.a[s][d]; n = self.n[d]
            th = self.rng.beta(1 + a, 1 + n - a)
            k[d] = lv[int(np.argmax(th))]
        return k

    def rand_knobs(self):
        return {d: v[self.rng.integers(len(v))] for d, v in self.dut.KNOBS.items()}

    # ---- toán tử ----
    def seed_for(self, b):
        cand = [b] if self.seeds.get(b) else []
        anc = self.use_deps and not (self.mix and self.rng.random() < self.mix)
        if not cand:
            cand = [x for x in ancestors_covered(b, self.dut.DEPS, self.ctx.covered) if self.seeds.get(x)] \
                if anc else []
        if not cand:
            pool = [x for x in self.seeds if self.seeds[x]]
            if not pool: return None
            cand = [min(pool, key=lambda x: self.ctx.hits[x])]
        s = cand[self.rng.integers(len(cand))]
        L = self.seeds[s]
        stim, tr = L[self.rng.integers(len(L))]
        if not self.prefix_cut:
            return stim, int(len(stim) * self.rng.uniform(0.5, 1.0))
        return stim, self.first_hit(stim, tr, s)

    def first_hit(self, stim, tr, b):
        """Chu kỳ đầu tiên test chạm bin b: tìm nhị phân trên tiền tố của trace đã có
        (DUT nhân quả nên coverage(tiền tố) đúng bằng coverage khi chỉ chạy tiền tố)."""
        key = (id(stim), b)
        if key in self.cut_cache: return self.cut_cache[key]
        lo, hi = 1, len(stim)
        while lo < hi:
            mid = (lo + hi) // 2
            if b in self.dut.coverage(stim[:mid], tr[:mid + 1]): hi = mid
            else: lo = mid + 1
        self.cut_cache[key] = lo
        return lo

    def havoc(self, t, start=0):
        t = t.copy(); n = len(t); start = min(start, n - 1)
        for _ in range(self.rng.integers(1, 8)):
            m = self.dut.FIELD_MASKS[self.rng.integers(len(self.dut.FIELD_MASKS))]
            i = self.rng.integers(start, n); L = self.rng.integers(1, min(64, n) + 1)
            sh = (m & -m).bit_length() - 1; w = (m >> sh)
            val = np.uint32((int(self.rng.integers(0, w + 1)) << sh) & m)
            t[i:i + L] = (t[i:i + L] & np.uint32(~m & 0xffffffff)) | val
        return t

    def propose(self, k):
        out = []; self.meta = []
        for _ in range(k):
            b = self.pick_target()
            if self.selector == "ts":
                op = int(np.argmax(self.rng.beta(self.op_s, self.op_f)))
            elif self.selector == "ucb":
                n = self.op_s + self.op_f - 2; N = n.sum()
                mu = (self.op_s - 1) / np.maximum(n, 1e-9)
                op = int(np.argmin(n)) if (n < 1).any() else int(np.argmax(mu + np.sqrt(2 * np.log(N) / n)))
            else:
                op = int(self.rng.integers(len(self.OPS)))
            if b is None: op = 0
            seed = self.seed_for(b) if (b is not None and op >= 2) else None
            if op >= 2 and seed is None: op = 1
            if op == 0:
                kn = self.rand_knobs(); t = self.dut.gen(kn, self.rng)
            elif op == 1:
                kn = self.knobs_for(b); t = self.dut.gen(kn, self.rng)
            elif op == 2:   # havoc phần sau điểm đạt tiền điều kiện
                kn = None; stim, cut = seed; t = self.havoc(stim, cut)
            else:  # giữ tiền tố tới trạng thái tiền điều kiện, nối hậu tố sinh theo ràng buộc mục tiêu
                kn = self.knobs_for(b); stim, cut = seed
                suf = self.dut.gen(kn, self.rng)
                t = np.concatenate([stim[:cut], suf])
            if b is not None: self.tries[b] += 1
            out.append(t); self.meta.append((b, op, kn))
        return out

    def update(self, tests, hits):
        if self.gamma < 1:
            self.op_s = 1 + (self.op_s - 1) * self.gamma; self.op_f = 1 + (self.op_f - 1) * self.gamma
        # cơ hội thất bại: test nhắm b, đã đạt đủ tiền điều kiện của b nhưng không chạm b
        for h, (b, op, kn) in zip(hits, self.meta):
            if b is not None and b not in h and (not self.use_deps or all(p in h for p in self.dut.DEPS.get(b, []))):
                self.opp[b] += 1
        for t, tr, h, (b, op, kn), new in zip(tests, self._traces, hits, self.meta, self._new):
            if kn is not None:
                for d in self.kn:
                    li = self.dut.KNOBS[d].index(kn[d]); self.n[d][li] += 1
                    for x in h: self.a[x][d][li] += 1
            for x in sorted(h):   # thứ tự cố định: self.seeds giữ thứ tự chèn, ảnh hưởng tới chọn seed dự phòng
                if len(self.seeds[x]) < 8: self.seeds[x].append((t, tr))
                elif new and x in new: self.seeds[x][self.rng.integers(8)] = (t, tr)
            # thưởng: 1 nếu phủ bin mới; eta x tỉ lệ tiền điều kiện của mục tiêu đã đạt (near-miss)
            if new: r = 1.0
            elif self.eta > 0 and b is not None and self.dut.DEPS.get(b):
                ds = self.dut.DEPS[b]; r = self.eta * sum(p in h for p in ds) / len(ds)
            else: r = 0.0
            self.op_s[op] += r; self.op_f[op] += 1 - r


# ----------------------------------------------------------------------------
class DirectFuzz:
    """B3/B4: directed graybox fuzzing kiểu DirectFuzz và coverage-guided kiểu RFUZZ (chuyển thể).
    Corpus các test tăng functional coverage; mutation mức bit/khối/splice trên chuỗi input.
    directed=False (RFUZZ): hàng đợi FIFO, năng lượng đều.
    directed=True (DirectFuzz): hàng đợi ưu tiên theo khoảng cách trên đồ thị phụ thuộc (thay cho
    khoảng cách module d_il vì IP tự viết ít module con), năng lượng annealing, fallback ngẫu nhiên
    sau 10 lượt không tăng coverage."""
    name = "DirectFuzz"

    def __init__(self, dut, ctx, rng, n_init=20, directed=True):
        self.dut, self.ctx, self.rng = dut, ctx, rng
        self.directed = directed            # False -> RFUZZ: coverage-guided, năng lượng đều
        if not directed: self.name = "RFUZZ"
        self.corpus = []        # (test, hitset)
        self.n_init = n_init
        self.dist = dep_distance(dut.DEPS, dut.BINS)
        self.meta = []
        self.nfuzz = []; self.qpos = 0; self.cur = None; self.energy = 0
        self.stall = 0; self.round_new = False

    def seed_distance(self, h):
        unc = [b for b in self.ctx.bins if b not in self.ctx.covered]
        ds = []
        for b in unc:
            d = [self.dist[b][a] for a in h if a in self.dist[b]]
            if d: ds.append(min(d))
        return np.mean(ds) if ds else 10.0

    def mutate(self, t):
        t = t.copy(); n = len(t)
        r = self.rng.integers(5)
        if r == 0:   # lật bit ngẫu nhiên
            for _ in range(self.rng.integers(1, 16)):
                t[self.rng.integers(n)] ^= np.uint32(1 << int(self.rng.integers(22)))
        elif r == 1: # ghi đè khối bằng giá trị ngẫu nhiên
            i = self.rng.integers(n); L = self.rng.integers(1, 64)
            t[i:i + L] = self.rng.integers(0, 1 << 22, size=len(t[i:i + L]), dtype=np.uint32)
        elif r == 2: # nhân bản khối
            i = self.rng.integers(n); L = self.rng.integers(1, 128)
            blk = t[i:i + L]; j = self.rng.integers(n)
            t = np.concatenate([t[:j], blk, t[j:]])[:max(n, 2000)]
        elif r == 3: # xóa khối
            i = self.rng.integers(n); L = self.rng.integers(1, 64)
            if n - L > 50: t = np.concatenate([t[:i], t[i + L:]])
        else:        # splice với seed khác
            o, _ = self.corpus[self.rng.integers(len(self.corpus))]
            c1 = self.rng.integers(1, n); c2 = self.rng.integers(len(o))
            t = np.concatenate([t[:c1], o[c2:]])[:2000]
        return t

    # ---- lập lịch seed ----
    # RFUZZ: hàng đợi FIFO, mỗi seed được năng lượng bằng nhau (E0 đột biến), seed mới vào cuối hàng.
    # DirectFuzz: hàng đợi ưu tiên theo khoảng cách tới bin mục tiêu chưa phủ (gần trước, trong cùng
    #   một lượt duyệt), năng lượng theo khoảng cách với lịch annealing; nếu 10 lượt lập lịch liên tiếp
    #   không tăng coverage thì chuyển sang chọn seed ngẫu nhiên, năng lượng đều, cho tới khi tăng lại.
    E0, STALL = 20, 10

    def next_seed(self):
        n = len(self.corpus)
        if not self.directed:
            i = self.qpos % n; self.qpos += 1
            return i, self.E0
        if self.stall >= self.STALL:
            return int(self.rng.integers(n)), self.E0
        ds = np.array([self.seed_distance(h) for _, h in self.corpus])
        key = [(self.nfuzz[i], ds[i], self.rng.random()) for i in range(n)]
        i = min(range(n), key=lambda x: key[x])
        T = max(0.05, 1 - self.ctx.ntests / 3000)
        dn = (ds[i] - ds.min()) / (np.ptp(ds) + 1e-9)
        e = (1 - dn) * (1 - T) + 0.5 * T              # trong [0, 1]
        return i, max(1, int(round(2 * self.E0 * e)))

    def propose(self, k):
        if len(self.corpus) < 1 or self.ctx.ntests < self.n_init:
            return [self.dut.gen(self.dut.DEFAULT, self.rng) for _ in range(k)]
        out = []
        while len(out) < k:
            if self.energy <= 0:
                if self.cur is not None:              # kết thúc một lượt lập lịch
                    self.stall = 0 if self.round_new else self.stall + 1
                self.cur, self.energy = self.next_seed(); self.nfuzz[self.cur] += 1; self.round_new = False
            out.append(self.mutate(self.corpus[self.cur][0])); self.energy -= 1
        return out

    def update(self, tests, hits):
        for t, h, new in zip(tests, hits, self._new):
            if new:
                self.corpus.append((t, h)); self.nfuzz.append(0); self.round_new = True
