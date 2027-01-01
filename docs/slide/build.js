const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME || "/root/.claude/skills/synced/f8c145b3-ef68-461e-a16b-967c8a32de68_09a950f5-6331-40d2-9171-0cd92c814c80/pptx/scripts/apply_theme.js");
const FIG = process.env.FIG || require("path").join(__dirname, "..", "report", "fig") + "/";
const OUT = process.argv[2] || require("path").join(__dirname, "SlideBaoVe_DoAn2_M19.pptx");

const THEME = {
  name: "M19 Coverage",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "15232B", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EDF4F3",
    accent1: "1A9E8F", accent2: "E8892B", accent3: "7D8F95", accent4: "C2463D",
    accent5: "2F6F9F", accent6: "6B5B95", hlink: "2F6F9F", folHlink: "6B5B95",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Bảo vệ Thực tập 2 – M19";
pres.author = "Đặng Phước Tiến";
const C = pres.SchemeColor;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.0, w: 8.8, h: 1.5, fontSize: 30, bold: true, color: C.background1, valign: "top", align: "left", fontFace: "Cambria" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.75, w: 8.8, h: 2.0, fontSize: 15, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.4, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 9.0, h: 0.75, fontSize: 26, bold: true, color: C.text2, valign: "middle", align: "left", fontFace: "Cambria", margin: 0 }, text: "" } },
    { text: { text: "Thực tập 2 · M19 · Sinh stimulus hướng mục tiêu", options: { x: 0.5, y: 5.22, w: 6, h: 0.3, fontSize: 10, color: C.accent3, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.22, w: 0.5, h: 0.3, fontSize: 10, color: C.accent3, align: "right" },
});

let sec = null;
function newSlide(master, section) {
  if (section && section !== sec) { pres.addSection({ title: section }); sec = section; }
  return pres.addSlide({ masterName: master, sectionTitle: sec });
}
function T(slide, text, o) { slide.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, valign: "top", margin: 0 }, o)); }
function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: fill || C.background2, width: 0 }, objectName: name });
}
function dot(slide, x, y, label, fill, d) {
  d = d || 0.42;
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill || C.accent1 }, line: { color: fill || C.accent1, width: 0 } });
  slide.addText(label, { isTextBox: true, x, y, w: d, h: d, align: "center", valign: "middle", fontSize: 14, bold: true, color: C.background1, margin: 0 });
}
function bullets(items, size) {
  return items.map((t, i) => {
    const runs = Array.isArray(t) ? t : [{ text: t }];
    return runs.map((r, j) => ({ text: r.text, options: Object.assign({ bullet: j === 0 ? { indent: 14 } : undefined, breakLine: j === runs.length - 1 && i < items.length - 1, fontSize: size || 14, paraSpaceAfter: 6 }, r.options || {}) }));
  }).flat();
}

// ========== 1. Title ==========
{
  const s = newSlide("TITLE_DARK", "Mở đầu");
  s.addText("Sinh stimulus hướng mục tiêu để đóng functional coverage cho các IP điều khiển", { placeholder: "title" });
  s.addText([
    { text: "Thực tập 2 · Đề tài M19", options: { breakLine: true, bold: true, color: C.accent2 } },
    { text: "SVTH: Đặng Phước Tiến · MSSV 2470455", options: { breakLine: true } },
    { text: "GVHD: PGS. TS. Trần Hoàng Linh", options: { breakLine: true } },
    { text: "Khoa Điện – Điện tử, Trường ĐH Bách Khoa – ĐHQG TP.HCM · 01/2027" },
  ], { placeholder: "body" });
  s.addNotes("Em chào thầy cô. Em là Đặng Phước Tiến, MSSV 2470455. Đề tài của em là M19: sinh stimulus hướng mục tiêu để đóng functional coverage cho các IP điều khiển, GVHD là PGS. TS. Trần Hoàng Linh. Bài trình bày khoảng 12 phút, gồm: bài toán, khung kiểm chứng, phương pháp, kết quả (kể cả phần không như kỳ vọng) và kết luận.");
}

// ========== 2. Problem ==========
{
  const s = newSlide("CONTENT", "Mở đầu");
  s.addText("Đóng coverage tốn kém nhất ở phần đuôi", { placeholder: "title" });
  T(s, bullets([
    "Constrained-random (CRT) phủ nhanh phần lớn bin, rồi chững lại ở các bin cần tổ hợp cấu hình và trạng thái hiếm",
    "Kỹ sư phải sửa ràng buộc hoặc viết test có hướng bằng tay cho từng bin còn thiếu",
    "Các fuzzer phần cứng (RFUZZ, DirectFuzz) hướng tới bin mục tiêu, nhưng đột biến ở mức bit đầu vào",
  ]), { x: 0.5, y: 1.2, w: 4.6, h: 2.3 });
  card(s, 0.5, 3.6, 4.6, 1.45, C.text2, "rq-card");
  T(s, [
    { text: "Câu hỏi nghiên cứu", options: { bold: true, color: C.accent2, fontSize: 13, breakLine: true } },
    { text: "Chọn bin mục tiêu theo độ khó và quan hệ phụ thuộc trạng thái, cộng bandit phân bổ ngân sách giữa các toán tử sinh test, có rút ngắn thời gian đóng coverage so với CRT, chọn mục tiêu đều và DirectFuzz/RFUZZ không?", options: { color: C.background1, fontSize: 13 } },
  ], { x: 0.7, y: 3.72, w: 4.25, h: 1.25 });
  // stat callouts from FIFO CRT row (SUMMARY.md)
  card(s, 5.5, 1.2, 4.0, 3.85, C.background2, "crt-stat");
  T(s, "Ví dụ: CRT trên FIFO (20 seed, 600k chu kỳ)", { x: 5.75, y: 1.35, w: 3.6, h: 0.35, fontSize: 13, bold: true, color: C.text2 });
  T(s, "0/20", { x: 5.75, y: 1.8, w: 3.6, h: 0.8, fontSize: 48, bold: true, color: C.accent4, fontFace: "Cambria" });
  T(s, "seed đạt 100% bin reachable", { x: 5.75, y: 2.6, w: 3.6, h: 0.3, fontSize: 13, color: C.text1 });
  T(s, "10,6", { x: 5.75, y: 3.05, w: 3.6, h: 0.8, fontSize: 48, bold: true, color: C.accent2, fontFace: "Cambria" });
  T(s, "bin trung bình vẫn còn thiếu khi hết ngân sách (trên 161 bin reachable)", { x: 5.75, y: 3.85, w: 3.5, h: 0.6, fontSize: 13, color: C.text1 });
  s.addNotes("Đóng functional coverage là phần tốn công nhất của kiểm chứng. Constrained-random phủ phần lớn bin rất nhanh, nhưng phần đuôi gồm những bin cần cấu hình và trạng thái hiếm thì chững lại. Ví dụ trên FIFO của em, CRT với bộ ràng buộc mặc định không đóng được coverage ở seed nào trong 20 seed, trung bình còn thiếu 10,6 bin. Câu hỏi của đề tài: nếu chọn bin mục tiêu theo độ khó và theo đồ thị phụ thuộc trạng thái, kết hợp bandit để chia ngân sách cho các toán tử sinh test, thì có đóng coverage nhanh hơn CRT, chọn mục tiêu đều, và kiểu DirectFuzz/RFUZZ không.");
}

// ========== 3. Answer up front ==========
{
  const s = newSlide("CONTENT", "Mở đầu");
  s.addText("Trả lời ngắn: nhờ bandit và tiền tố, không nhờ độ khó", { placeholder: "title" });
  const cols = [
    { h: "Đã khẳng định", c: C.accent1, items: ["Các phương pháp có mục tiêu đóng coverage ở phần lớn seed; CRT cố định, RFUZZ, DirectFuzz 0 seed", "Đề xuất nhanh hơn Uniform v3 trên FIFO (50 seed, p Holm = 0,011)"] },
    { h: "Có đóng góp", c: C.accent5, items: ["Bandit chọn toán tử: so trực tiếp 50 seed, FIFO và UART (p Holm 0,010; 0,017)", "Cắt tiền tố theo trạng thái (CACHE, 20 seed, p = 0,024)"] },
    { h: "Không được xác nhận", c: C.accent4, items: ["Chọn mục tiêu theo độ khó: ngang chọn đều trên cả 6 IP, kể cả khi mục tiêu điều khiển việc sinh test", "CRT knob ngẫu nhiên ngang hoặc nhanh hơn trên IP mở"] },
  ];
  cols.forEach((k, i) => {
    const x = 0.5 + i * 3.07;
    card(s, x, 1.25, 2.86, 3.3, C.background2, "sum-" + i);
    dot(s, x + 0.2, 1.42, String(i + 1), k.c);
    T(s, k.h, { x: x + 0.75, y: 1.42, w: 2.0, h: 0.42, fontSize: 15, bold: true, color: k.c, valign: "middle" });
    T(s, bullets(k.items, 13), { x: x + 0.2, y: 2.05, w: 2.5, h: 2.9 });
  });
  s.addNotes("Em nói kết luận trước. Thứ nhất, các phương pháp có mục tiêu đóng được coverage ở phần lớn seed, trong khi CRT với ràng buộc cố định, RFUZZ và DirectFuzz bản rút gọn không đóng được ở seed nào. So với baseline chính là chọn mục tiêu đều trên cùng bộ máy (Uniform v3), đề xuất nhanh hơn có ý nghĩa trên FIFO trong vòng xác nhận 50 seed. Thứ hai, phần có đóng góp là bandit chọn toán tử, em so trực tiếp hai cấu hình chỉ khác nhau ở bandit trên 50 seed và thấy nhanh hơn có ý nghĩa trên FIFO và UART, và việc cắt tiền tố theo trạng thái. Thứ ba, giả thuyết cốt lõi là chọn mục tiêu theo độ khó thì không được xác nhận, kể cả trong một thí nghiệm bổ sung chốt trước mà ở đó mục tiêu thật sự điều khiển việc sinh test; em có phân tích vì sao ở slide 14. Và một baseline CRT hợp lý hơn, rút ngẫu nhiên bộ ràng buộc cho mỗi test, cạnh tranh rất sát. Em sẽ trình bày cả hai mặt.");
}

// ========== 4. Framework & IPs ==========
{
  const s = newSlide("CONTENT", "Khung kiểm chứng");
  s.addText("Khung kiểm chứng mở và 6 IP đánh giá", { placeholder: "title" });
  T(s, bullets([
    "Verilator 5 (Icarus kiểm tra chéo), harness C++ + Python",
    "Scoreboard theo mô hình tham chiếu, coverage plan cố định trước thí nghiệm",
    "12 lỗi cấy giữ lại mỗi IP (9 đơn + 3 sâu)",
    "Bin unreachable chứng minh bằng k-induction (yosys-smtbmc) / PDR (ABC)",
    "Cùng simulator, cùng ngân sách chu kỳ cho mọi phương pháp",
  ], 13), { x: 0.5, y: 1.2, w: 3.6, h: 3.8 });
  const ips = [
    ["FIFO", "tự viết", "164 bin · 3 unreach.", "32 phần tử, ngưỡng AF/AE, flush"],
    ["CACHE", "tự viết", "66 bin · 2 unreach.", "2-way write-back, FSM miss/evict/refill"],
    ["UART", "tự viết", "65 bin · 2 unreach.", "baud, parity, stop bit, lỗi khung"],
    ["UART_OSS", "Forencich, MIT", "64 bin · 1 unreach.", "verilog-uart, loopback"],
    ["FIFO_OSS", "Forencich, MIT", "60 bin · 4 unreach.", "axis_fifo, frame/drop"],
    ["CACHE_OSS", "lowRISC Ibex, Apache-2.0", "45 bin · 2 unreach.*", "ibex_icache"],
  ];
  ips.forEach((r, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 4.4 + col * 2.6, y = 1.2 + row * 1.25;
    card(s, x, y, 2.45, 1.1, C.background2, "ip-" + i);
    T(s, [
      { text: r[0], options: { bold: true, fontSize: 14, color: i < 3 ? C.accent1 : C.accent2, breakLine: true } },
      { text: r[1], options: { fontSize: 10, color: C.accent3, breakLine: true } },
      { text: r[2], options: { fontSize: 11, bold: true, color: C.text1, breakLine: true } },
      { text: r[3], options: { fontSize: 10, color: C.text1 } },
    ], { x: x + 0.15, y: y + 0.08, w: 2.2, h: 0.95 });
  });
  T(s, "* theo đặc tả Ibex; formal (sv2v + PDR) chỉ giới hạn độ sâu", { x: 4.4, y: 4.97, w: 5.0, h: 0.22, fontSize: 10, color: C.accent3 });
  s.addNotes("Toàn bộ khung dùng công cụ mở: Verilator 5 để mô phỏng nhanh, Icarus để kiểm tra chéo, harness C++ và Python. Mỗi IP có scoreboard theo mô hình tham chiếu, coverage plan cố định trước khi chạy thí nghiệm và 12 lỗi cấy giữ lại để đánh giá, trong đó 3 lỗi sâu. Các bin unreachable được chứng minh bằng k-induction hoặc PDR nên không tính vào mẫu số. Em đánh giá trên 6 IP: ba IP tự viết (màu xanh) và ba IP mã nguồn mở do người khác viết (màu cam): UART và axis_fifo của Alex Forencich, instruction cache của lõi Ibex. Lý do thêm IP mở là tránh nghi ngờ 'đề mình ra, mình tự giải'. Với cache Ibex, em đã chuyển RTL sang Verilog bằng sv2v và chạy PDR, nhưng PDR không hội tụ sau 40 phút; em chỉ có kết quả là không có phản ví dụ trong 100 chu kỳ đầu với bin busy và 11 chu kỳ với bin valid, nên hai bin này vẫn dựa trên đặc tả.");
}

// ========== 5. Baselines ==========
{
  const s = newSlide("CONTENT", "Khung kiểm chứng");
  s.addText("Các baseline so sánh", { placeholder: "title" });
  const b = [
    ["CRT", "Constrained-random với một bộ ràng buộc (knob) cố định, không phản hồi coverage"],
    ["CRT knob ngẫu nhiên", "Mỗi test rút một bộ knob ngẫu nhiên, không phản hồi coverage. Thêm sau chấm thử; là baseline khó nhất"],
    ["Uniform (v2, v3)", "Chọn bin thiếu ngẫu nhiên đều. v3 dùng chung bộ toán tử và cắt tiền tố với Đề xuất, chỉ bỏ độ khó, phụ thuộc và bandit"],
    ["RFUZZ", "Tái hiện rút gọn: corpus + đột biến bit/trường đầu vào, giữ test tăng coverage"],
    ["DirectFuzz", "Tái hiện rút gọn: như RFUZZ, thêm năng lượng theo khoảng cách tới bin mục tiêu trên đồ thị phụ thuộc"],
  ];
  b.forEach((r, i) => {
    const y = 1.18 + i * 0.78;
    card(s, 0.5, y, 9.0, 0.66, i === 1 || i === 2 ? C.background2 : C.background1, "bl-" + i);
    dot(s, 0.62, y + 0.12, String(i + 1), i === 1 ? C.accent2 : C.accent1);
    T(s, r[0], { x: 1.2, y: y + 0.05, w: 2.3, h: 0.56, fontSize: 14, bold: true, color: C.text2, valign: "middle" });
    T(s, r[1], { x: 3.55, y: y + 0.05, w: 5.8, h: 0.56, fontSize: 13, valign: "middle" });
  });
  s.addNotes("Em so với sáu baseline, tính hai bản Uniform riêng. CRT là cách làm công nghiệp cơ bản với bộ ràng buộc cố định. CRT knob ngẫu nhiên được thêm sau buổi chấm thử: mỗi test rút một bộ ràng buộc ngẫu nhiên, không cần phản hồi coverage; đây là baseline công bằng và khó nhất. Uniform chọn bin thiếu ngẫu nhiên đều; bản v3 dùng chung toàn bộ bộ máy với phương pháp đề xuất, chỉ khác ở chỗ không có độ khó, phụ thuộc và bandit, nên đây là phép so sánh chính. RFUZZ và DirectFuzz là bản tái hiện rút gọn ý tưởng, không dùng mã gốc FIRRTL, em sẽ nói lại ở phần hạn chế.");
}

// ========== 6. Method ==========
{
  const s = newSlide("CONTENT", "Phương pháp");
  s.addText("Phương pháp đề xuất: ba thành phần", { placeholder: "title" });
  const m = [
    ["Chọn mục tiêu (bản v3)", "Mọi bin chưa phủ. Điểm = p_b × (1 + số bin b mở khóa) × 0,5^d(b); p_b ~ Beta(1, 1 + số lần trượt khi đã ở tiền điều kiện), d(b) = độ sâu trên đồ thị; Thompson sampling. (v2 lọc cứng bin biên, bỏ vì ablation v2)"],
    ["Tái dùng tiền tố", "Lấy test từng chạm bin nguồn (v3: bin hiếm nhất đã phủ), cắt đúng chu kỳ chạm (tìm nhị phân trên trace), nối hậu tố mới"],
    ["Bandit toán tử", "Thompson sampling có chiết khấu chọn 1 trong 4 toán tử: knob ngẫu nhiên, knob học cho mục tiêu, havoc, nối hậu tố"],
  ];
  m.forEach((r, i) => {
    const y = 1.18 + i * 1.3;
    dot(s, 0.5, y + 0.05, String(i + 1), C.accent1, 0.46);
    T(s, r[0], { x: 1.1, y, w: 3.6, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
    T(s, r[1], { x: 1.1, y: y + 0.38, w: 3.7, h: 0.85, fontSize: 12 });
  });
  card(s, 5.1, 1.18, 4.4, 3.85, C.background2, "deps-card");
  T(s, "Đồ thị phụ thuộc bin (trích FIFO)", { x: 5.3, y: 1.3, w: 4.0, h: 0.3, fontSize: 13, bold: true, color: C.text2 });
  s.addImage({ path: FIG + "deps.png", x: 5.3, y: 1.75, w: 4.0, h: 4.0 * 572 / 1456, altText: "Đồ thị phụ thuộc giữa các bin của FIFO: cnt_30 → cnt_31 → cnt_32 (đầy) → các bin pushpop, overflow, drain, af_cfg_31" });
  T(s, "pushpop_full_x8 còn 1 bước tới cnt_32 thì điểm nhân 0,5. Lưu ý: ở v3 ràng buộc và tiền tố lấy từ bin hiếm nhất đã phủ, không từ chính mục tiêu (slide 14).", { x: 5.3, y: 3.5, w: 4.0, h: 1.4, fontSize: 12 });
  s.addNotes("Phương pháp có ba thành phần. Một: chọn mục tiêu. Đồ thị phụ thuộc do người viết coverage plan khai báo. Ở bản v3 được đánh giá, mọi bin chưa phủ đều có thể là mục tiêu; điểm bằng p_b nhân số bin mà nó mở khóa, nhân 0,5 mũ độ sâu d(b) trên đồ thị. p_b theo phân phối Beta, cập nhật mỗi lần nhắm mà trượt dù đã ở trạng thái tiền điều kiện, và chọn bằng Thompson sampling. Bản v2 chỉ nhắm bin biên, nhưng ablation vòng v2 cho thấy lọc cứng làm chậm FIFO và UART nên v3 đổi sang phạt mềm. Hai: tái dùng tiền tố. Em lấy test đã chạm bin nguồn, ở v3 là bin hiếm nhất đã phủ, cắt đúng chu kỳ chạm bằng tìm nhị phân trên trace (DUT nhân quả nên cắt là an toàn), rồi nối hậu tố mới. Ba: bandit chọn giữa bốn toán tử sinh test, dùng Thompson sampling có chiết khấu vì phần thưởng thay đổi theo thời gian khi coverage tăng.");
}

// ========== 7. Loop ==========
{
  const s = newSlide("CONTENT", "Phương pháp");
  s.addText("Một vòng lặp sinh test", { placeholder: "title" });
  const steps = [
    ["Chọn bin", "chưa phủ, Thompson"],
    ["Chọn toán tử", "bandit 4 nhánh"],
    ["Sinh test", "tiền tố bin hiếm nhất + hậu tố"],
    ["Mô phỏng", "Verilator, scoreboard"],
    ["Cập nhật", "coverage, Beta, bandit"],
  ];
  const w = 1.62, gap = 0.22;
  steps.forEach((r, i) => {
    const x = 0.5 + i * (w + gap);
    card(s, x, 1.45, w, 1.35, i === 4 ? C.text2 : C.background2, "loop-" + i);
    dot(s, x + (w - 0.42) / 2, 1.58, String(i + 1), i === 4 ? C.accent2 : C.accent1);
    T(s, r[0], { x: x + 0.08, y: 2.07, w: w - 0.16, h: 0.33, fontSize: 14, bold: true, align: "center", color: i === 4 ? C.background1 : C.text2 });
    T(s, r[1], { x: x + 0.08, y: 2.4, w: w - 0.16, h: 0.35, fontSize: 11, align: "center", color: i === 4 ? C.background2 : C.text1 });
    if (i < 4) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + w + 0.02, y: 2.02, w: 0.18, h: 0.22, fill: { color: C.accent3 }, line: { color: C.accent3, width: 0 } });
  });
  T(s, "↺ lặp đến khi hết ngân sách chu kỳ hoặc phủ hết bin reachable", { x: 0.5, y: 2.95, w: 9.0, h: 0.3, fontSize: 12, color: C.accent3, align: "center" });
  card(s, 0.5, 3.45, 4.4, 1.6, C.background2, "why-thompson");
  T(s, [
    { text: "Vì sao Thompson sampling?", options: { bold: true, color: C.text2, breakLine: true } },
    { text: "Cân bằng khám phá và khai thác, không cần tinh chỉnh hệ số như UCB1. Biến thể UCB1 cho kết quả ngang (FIFO p = 0,20).", options: { fontSize: 13 } },
  ], { x: 0.7, y: 3.58, w: 4.0, h: 1.4 });
  card(s, 5.1, 3.45, 4.4, 1.6, C.background2, "cost");
  T(s, [
    { text: "Chi phí tích hợp IP mới", options: { bold: true, color: C.text2, breakLine: true } },
    { text: "Khoảng 160–250 dòng Python: bộ sinh có ràng buộc, mô hình tham chiếu, coverage plan và đồ thị phụ thuộc.", options: { fontSize: 13 } },
  ], { x: 5.3, y: 3.58, w: 4.0, h: 1.4 });
  s.addNotes("Mỗi vòng: chọn bin chưa phủ bằng Thompson sampling, bandit chọn toán tử, sinh test từ tiền tố và hậu tố, chạy Verilator với scoreboard và coverage, rồi cập nhật coverage, posterior Beta của bin và phần thưởng của bandit. Em dùng Thompson sampling vì không phải tinh chỉnh hệ số khám phá; biến thể UCB1 cho kết quả ngang, nên chọn thuật toán bandit cụ thể không quan trọng. Chi phí đưa một IP mới vào khung đo được khoảng 160 đến 250 dòng Python.");
}

// ========== 8. Setup ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Thiết lập thí nghiệm", { placeholder: "title" });
  const seeds = [
    ["100–119", "tinh chỉnh", "0–9 (v1), 1000–1019 (v2): đánh giá đã xem"],
    ["2000–2019", "đánh giá chính", "20 seed · 3 IP tự viết"],
    ["3000–3019", "IP mã nguồn mở", "20 seed · 3 IP mở"],
    ["5000–5049", "xác nhận", "50 seed · 6 IP · chốt trước"],
    ["6000–6019", "thí nghiệm cơ chế", "20 seed · 6 IP · chốt trước"],
  ];
  T(s, "Tách bộ seed", { x: 0.5, y: 1.2, w: 4.3, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  seeds.forEach((r, i) => {
    const y = 1.6 + i * 0.7;
    card(s, 0.5, y, 4.3, 0.62, i >= 3 ? C.text2 : C.background2, "seed-" + i);
    T(s, r[0], { x: 0.65, y: y + 0.05, w: 1.45, h: 0.52, fontSize: 15, bold: true, fontFace: "Cambria", color: i >= 3 ? C.accent2 : C.accent1, valign: "middle" });
    T(s, [{ text: r[1], options: { bold: true, breakLine: true } }, { text: r[2], options: { fontSize: 11 } }], { x: 2.15, y: y + 0.05, w: 2.55, h: 0.52, fontSize: 13, valign: "middle", color: i >= 3 ? C.background1 : C.text1 });
  });
  T(s, "Đo và kiểm định", { x: 5.2, y: 1.2, w: 4.3, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  T(s, bullets([
    "Ngân sách 600k chu kỳ (UART_OSS: 3M), như nhau cho mọi phương pháp",
    "Chỉ số chính: số chu kỳ tới 100% bin reachable; không đạt = ngân sách + 1",
    "Mann–Whitney U hai phía; A12 = P(Đề xuất nhanh hơn), > 0,71 là hiệu ứng lớn",
    "Vòng 50 seed: phép so sánh chính và hiệu chỉnh Holm commit trước khi chạy",
    "Phụ: bin còn thiếu, lỗi cấy bắt được /12, thời gian tới lỗi sâu",
  ], 13), { x: 5.2, y: 1.65, w: 4.3, h: 3.4 });
  s.addNotes("Em tách bộ seed: seed 100 đến 119 chỉ để tinh chỉnh. Em nói rõ là trước đó có hai vòng đánh giá đã xem kết quả, seed 0 đến 9 ở bản v1 và 1000 đến 1019 ở bản v2, và phương pháp đã được sửa sau mỗi vòng; vì vậy mới cần vòng xác nhận chốt trước. Đánh giá chính dùng 20 seed 2000–2019 cho ba IP tự viết, 20 seed 3000–3019 cho IP mở. Sau buổi chấm thử, em chạy thêm vòng xác nhận 50 seed mới 5000–5049 trên cả 6 IP; thiết kế của vòng này, gồm phép so sánh chính và hiệu chỉnh Holm, được commit vào repo trước khi chạy seed nào, để tránh chọn p đẹp sau khi đã xem kết quả. Cuối cùng là thí nghiệm cơ chế với seed 6000–6019, cũng chốt trước, em trình bày ở slide 14. Chỉ số chính là số chu kỳ tới 100% bin reachable; lần chạy không đạt được tính bằng ngân sách cộng một. Kiểm định Mann–Whitney U hai phía, độ lớn hiệu ứng Vargha–Delaney A12.");
}

// ========== 9. Seeds reaching 100% (native chart) ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("20 seed: có mục tiêu thì đóng được coverage", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "Uniform v3 (baseline chính)", labels: ["FIFO", "CACHE", "UART"], values: [8, 16, 19] },
    { name: "CRT knob ngẫu nhiên", labels: ["FIFO", "CACHE", "UART"], values: [14, 11, 20] },
    { name: "Đề xuất", labels: ["FIFO", "CACHE", "UART"], values: [17, 18, 20] },
  ], {
    x: 0.4, y: 1.1, w: 5.9, h: 3.95, barDir: "col", barGapWidthPct: 60,
    chartColors: [HEX.accent3, HEX.accent2, HEX.accent1],
    showTitle: true, title: "Số seed đạt 100% bin reachable (trên 20)", titleFontSize: 12, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, valAxisLabelFontSize: 10, valAxisLabelColor: HEX.accent3, valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "DDE5E4", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: HEX.dk1, legendFontFace: "+mn-lt",
  });
  card(s, 6.6, 1.15, 2.9, 1.5, C.text2, "zero");
  T(s, [
    { text: "0/20", options: { fontSize: 36, bold: true, fontFace: "Cambria", color: C.accent2, breakLine: true } },
    { text: "CRT cố định, RFUZZ, DirectFuzz trên cả 3 IP", options: { fontSize: 12, color: C.background1 } },
  ], { x: 6.8, y: 1.25, w: 2.55, h: 1.3 });
  T(s, [
    { text: "Trung vị chu kỳ tới 100%", options: { bold: true, color: C.text2, breakLine: true } },
    { text: "FIFO: Đề xuất 408k · knob ng.n. 507k", options: { breakLine: true } },
    { text: "CACHE: Đề xuất 169k · knob ng.n. 481k", options: { breakLine: true } },
    { text: "UART: Đề xuất 270k · knob ng.n. 212k" },
  ], { x: 6.6, y: 2.9, w: 2.9, h: 1.5, fontSize: 12, paraSpaceAfter: 4 });
  T(s, "Nguồn: results/SUMMARY.md, seed 2000–2019", { x: 6.6, y: 4.75, w: 2.9, h: 0.25, fontSize: 10, color: C.accent3 });
  s.addNotes("Kết quả 20 seed trên ba IP tự viết. CRT với ràng buộc cố định, RFUZZ và DirectFuzz không đóng được coverage ở seed nào. Ba phương pháp có biểu đồ đều đóng được ở nhiều seed. Đề xuất đạt 17/20 trên FIFO, 18/20 trên CACHE, 20/20 trên UART; baseline chính Uniform v3 đạt 8, 16 và 19. Lưu ý CRT knob ngẫu nhiên: trên UART nó cũng đạt 20/20 và trung vị còn nhanh hơn (212k so với 270k). Trên CACHE thì đề xuất nhanh hơn rõ: 169k so với 481k.");
}

// ========== 10. Curves ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Đường đóng coverage: phần đuôi quyết định", { placeholder: "title" });
  s.addImage({ path: FIG + "coverage_curves.png", x: 0.5, y: 1.1, w: 9.0, h: 9.0 * 608 / 2080, altText: "Đường đóng coverage trung vị trên các seed của FIFO, CACHE, UART cho Proposed, Uniform-v3, CRT-RandKnob, DirectFuzz, CRT" });
  T(s, bullets([
    "Trừ DirectFuzz trên FIFO, mọi phương pháp đều vượt 85%; khác biệt nằm ở vài bin cuối",
    "DirectFuzz và CRT dừng ở 84–95%: đột biến bit không giữ được trạng thái sâu như FIFO đầy",
    "Đề xuất, Uniform v3 và CRT knob ngẫu nhiên gần như trùng nhau đến 95%",
  ], 13), { x: 0.5, y: 3.85, w: 9.0, h: 1.25 });
  s.addNotes("Đây là đường coverage trung vị và khoảng tứ phân vị. Đề xuất, Uniform v3 và CRT knob ngẫu nhiên lên trên 85% rất nhanh, khác biệt giữa chúng chỉ ở vài bin cuối, đúng như bài toán phần đuôi. DirectFuzz và CRT dừng ở khoảng 84 đến 95%; với FIFO, đột biến từng bit đầu vào phá trạng thái đầy nên không tới được các bin sâu. Ba đường còn lại gần như trùng nhau đến 95%, nghĩa là phải dùng kiểm định thống kê ở phần đuôi mới phân biệt được.");
}

// ========== 11. Stats table 20 seeds ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Kiểm định 20 seed: thắng rõ CRT, RFUZZ, DirectFuzz", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: "center" } });
  const good = (t) => ({ text: t, options: { color: C.accent1, bold: true, align: "center" } });
  const neu = (t) => ({ text: t, options: { color: C.text1, align: "center" } });
  const bad = (t) => ({ text: t, options: { color: C.accent4, bold: true, align: "center" } });
  const rows = [
    [hdr("Đề xuất so với"), hdr("FIFO"), hdr("CACHE"), hdr("UART")],
    [{ text: "CRT / RFUZZ / DirectFuzz", options: { bold: true } }, good("3,5e-7 · 0,93"), good("1,1e-7 · 0,95"), good("8,0e-9 · 1,00")],
    [{ text: "Uniform (v2)", options: { bold: true } }, good("0,0015 · 0,79"), neu("0,148 · 0,64"), neu("0,156 · 0,63")],
    [{ text: "Uniform v3", options: { bold: true } }, good("0,0021 · 0,78"), neu("0,155 · 0,63"), good("0,021 · 0,71")],
    [{ text: "CRT knob ngẫu nhiên", options: { bold: true } }, neu("0,055 · 0,68"), good("0,0021 · 0,78"), bad("0,068 · 0,33")],
  ];
  s.addTable(rows, { x: 0.5, y: 1.2, w: 9.0, colW: [2.85, 2.05, 2.05, 2.05], fontSize: 13, color: C.text1, rowH: 0.48, border: { type: "solid", pt: 0.5, color: "D5DFDE" }, valign: "middle" });
  T(s, "Mỗi ô: p (Mann–Whitney, chưa hiệu chỉnh) · A12 = P(Đề xuất nhanh hơn). Xanh: Đề xuất tốt hơn có ý nghĩa; đỏ: nghiêng về baseline (chưa có ý nghĩa).", { x: 0.5, y: 3.75, w: 9.0, h: 0.45, fontSize: 11, color: C.accent3 });
  card(s, 0.5, 4.3, 9.0, 0.75, C.background2, "takeaway");
  T(s, "CRT knob ngẫu nhiên là đối thủ thật: Đề xuất chỉ thắng có ý nghĩa trên CACHE; FIFO sát ngưỡng, UART nghiêng về knob ngẫu nhiên.", { x: 0.7, y: 4.38, w: 8.6, h: 0.6, fontSize: 14, bold: true, color: C.text2, valign: "middle" });
  s.addNotes("Bảng p và A12 của vòng 20 seed. So với CRT cố định, RFUZZ và DirectFuzz, đề xuất thắng rất rõ trên cả 3 IP, A12 từ 0,93 đến 1. So với Uniform, đề xuất thắng có ý nghĩa trên FIFO, còn CACHE và UART thì chưa. Hàng cuối là điểm em muốn nói thẳng: với CRT knob ngẫu nhiên, đề xuất chỉ thắng có ý nghĩa trên CACHE với p bằng 0,002; FIFO p bằng 0,055 sát ngưỡng; UART thì A12 bằng 0,33, tức là knob ngẫu nhiên nhanh hơn trong phần lớn cặp so sánh, dù chưa có ý nghĩa. Vì vậy em chạy thêm vòng xác nhận 50 seed.");
}

// ========== 12. Confirm 50 ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Vòng xác nhận 50 seed, chốt trước khi chạy", { placeholder: "title" });
  s.addImage({ path: FIG + "confirm50_box_slide.png", x: 0.5, y: 0.98, w: 8.4, h: 8.4 * 1040 / 2400, altText: "Biểu đồ hộp số chu kỳ tới 100% trên 6 IP trong vòng xác nhận 50 seed" });
  T(s, [{ text: "Vạch đứt: ngân sách.", options: { breakLine: true } }, { text: "Điểm bên phải vạch: không đạt 100%." }], { x: 8.95, y: 1.6, w: 0.9, h: 1.6, fontSize: 10, color: C.accent3 });
  const rows = [
    ["Chính: so với Uniform v3", "FIFO tốt hơn (p Holm 0,011; A12 0,68); 5 IP còn lại ngang", C.accent1],
    ["So với CRT knob ngẫu nhiên", "Tốt hơn FIFO (0,033), CACHE (0,002); kém hơn UART_OSS (0,033)", C.accent2],
    ["So với Bỏ độ khó", "Ngang trên cả 6 IP (p Holm = 1)", C.accent4],
  ];
  rows.forEach((r, i) => {
    const x = 0.5 + i * 3.03;
    card(s, x, 4.63, 2.9, 0.55, C.background2, "c50-" + i);
    T(s, [{ text: r[0], options: { bold: true, color: r[2], breakLine: true, fontSize: 11 } }, { text: r[1], options: { fontSize: 10 } }], { x: x + 0.1, y: 4.65, w: 2.72, h: 0.52, valign: "middle" });
  });
  s.addNotes("(Nguồn: results/confirm50/STATS.md; thiết kế: docs/KIEM_DINH_XAC_NHAN.md.) Vòng xác nhận 50 seed mới trên cả 6 IP. Thiết kế được commit trước khi chạy. Phép so sánh chính là đề xuất so với Uniform v3, hiệu chỉnh Holm trên 6 IP. Kết quả: đề xuất nhanh hơn có ý nghĩa trên FIFO, p sau Holm 0,011, A12 0,68; năm IP còn lại không khác biệt có ý nghĩa. So với CRT knob ngẫu nhiên: tốt hơn trên FIFO và CACHE tự viết, nhưng kém hơn có ý nghĩa trên UART_OSS, ngang trên ba IP còn lại. So với bản bỏ điểm độ khó: ngang trên cả 6 IP. Nghĩa là thành phần độ khó, vốn là giả thuyết cốt lõi, không tạo ra khác biệt đo được.");
}

// ========== 13. Ablation ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Ablation: thành phần nào thật sự có đóng góp", { placeholder: "title" });
  const a = [
    ["Bandit toán tử", "50 seed, so trực tiếp", "0,010", "p Holm, FIFO; A12 = 0,68", "UART: p Holm 0,017, A12 0,67. Ablation 20 seed: FIFO p = 0,016", C.accent1, "Có đóng góp"],
    ["Bỏ cắt tiền tố", "CACHE", "p = 0,024", "A12 = 0,71", "10/20 seed đạt 100% (Đề xuất 18/20)", C.accent1, "Có đóng góp"],
    ["Bỏ độ khó", "cả 6 IP", "ngang", "FIFO 20/20 so với 17/20", "50 seed: p Holm = 1 trên mọi IP", C.accent4, "Chưa thấy đóng góp"],
    ["Bỏ phụ thuộc", "FIFO", "p = 0,59", "A12 = 0,55", "15/20 seed đạt 100%", C.accent3, "Chưa thấy đóng góp"],
  ];
  a.forEach((r, i) => {
    const x = 0.5 + i * 2.3;
    card(s, x, 1.2, 2.15, 3.3, C.background2, "abl-" + i);
    T(s, r[6], { x: x + 0.15, y: 1.32, w: 1.9, h: 0.3, fontSize: 11, bold: true, color: r[5] });
    T(s, r[0], { x: x + 0.15, y: 1.65, w: 1.9, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
    T(s, r[1], { x: x + 0.15, y: 2.05, w: 1.9, h: 0.3, fontSize: 12, color: C.accent3 });
    T(s, r[2], { x: x + 0.15, y: 2.4, w: 1.9, h: 0.55, fontSize: 24, bold: true, fontFace: "Cambria", color: r[5] });
    T(s, r[3], { x: x + 0.15, y: 2.95, w: 1.9, h: 0.5, fontSize: 12 });
    T(s, r[4], { x: x + 0.15, y: 3.5, w: 1.9, h: 0.9, fontSize: 12 });
  });
  T(s, "Bandit: Bỏ độ khó so với Uniform v3 (chỉ khác bandit), 50 seed, Holm 6 IP, bổ sung sau. Còn lại: p chưa hiệu chỉnh, 20 seed.", { x: 0.5, y: 4.65, w: 9.0, h: 0.4, fontSize: 11, color: C.accent3 });
  s.addNotes("Ablation bỏ từng thành phần. Với bandit, em so trực tiếp hai cấu hình chỉ khác nhau ở bandit chọn toán tử, Bỏ độ khó và Uniform v3, trên dữ liệu 50 seed có sẵn: bandit nhanh hơn có ý nghĩa sau Holm trên FIFO và UART. Phép này em thêm sau khi chấm thử nên em nói rõ là không thuộc thiết kế chốt trước. Ở vòng 20 seed, bỏ bandit cũng làm FIFO chậm đi, p 0,016. Bỏ cắt tiền tố làm CACHE chậm đi, p 0,024, chỉ 10/20 seed. Ngược lại, bỏ điểm độ khó thì ngang, trên FIFO thậm chí đóng được 20/20; vòng 50 seed xác nhận ngang trên cả 6 IP. Bỏ đồ thị phụ thuộc cũng không khác biệt có ý nghĩa. Các p ở đây chưa hiệu chỉnh nhiều phép so sánh, nên em chỉ nói là có đóng góp ở mức vòng 20 seed. Kết luận: cái giúp là cơ chế sinh test (toán tử, tiền tố), không phải cách chọn mục tiêu.");
}

// ========== 13b. Why difficulty does not help ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Vì sao chọn mục tiêu theo độ khó không giúp", { placeholder: "title" });
  const F = [
    ["Ở v3, mục tiêu không điều khiển test", "mix = 1 (chọn khi tinh chỉnh): knob và tiền tố luôn lấy từ bin hiếm nhất đã phủ, không từ mục tiêu"],
    ["Bin đuôi là lá của đồ thị", "FIFO: 5 bin cuối là af_rise_cfg_k, tiền điều kiện đã phủ trước 100–145k chu kỳ, d(b) = 0. CACHE: khi chạm flush_dirty_16 không còn bin nào để chọn"],
    ["Cho mục tiêu điều khiển: vẫn không thắng", "Thí nghiệm chốt trước, seed 6000–6019: độ khó so với chọn đều, p Holm ≥ 0,55 trên 6 IP"],
  ];
  F.forEach((r, i) => {
    const y = 1.15 + i * 1.3;
    dot(s, 0.5, y + 0.05, String(i + 1), i < 2 ? C.accent5 : C.accent4, 0.42);
    T(s, r[0], { x: 1.05, y, w: 3.8, h: 0.38, fontSize: 14, bold: true, color: C.text2 });
    T(s, r[1], { x: 1.05, y: y + 0.38, w: 3.8, h: 0.85, fontSize: 12 });
  });
  s.addChart(pres.charts.BAR, [
    { name: "Gắn mục tiêu, độ khó", labels: ["FIFO", "CACHE", "UART", "FIFO_OSS", "CACHE_OSS", "UART_OSS"], values: [6, 19, 19, 20, 19, 17] },
    { name: "Gắn mục tiêu, chọn đều", labels: ["FIFO", "CACHE", "UART", "FIFO_OSS", "CACHE_OSS", "UART_OSS"], values: [11, 20, 19, 20, 19, 18] },
  ], {
    x: 5.0, y: 1.1, w: 4.5, h: 3.6, barDir: "col", barGapWidthPct: 50,
    chartColors: [HEX.accent4, HEX.accent3],
    showTitle: true, title: "Số seed đạt 100% (trên 20), seed 6000–6019", titleFontSize: 12, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 22, valAxisMajorUnit: 5, valAxisLabelFontSize: 10, valAxisLabelColor: HEX.accent3, valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 10, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "DDE5E4", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: HEX.dk1, legendFontFace: "+mn-lt",
  });
  T(s, "Nguồn: results/tail/TAIL.md, results/mechanism/STATS.md; thiết kế: docs/KIEM_DINH_CO_CHE.md", { x: 5.0, y: 4.8, w: 4.5, h: 0.3, fontSize: 10, color: C.accent3 });
  s.addNotes("Đây là phần em muốn trả lời câu hỏi vì sao độ khó không giúp. Một: đọc lại mã bản v3, em thấy với tham số mix bằng 1, được chọn ở bước tinh chỉnh, ràng buộc và tiền tố luôn lấy từ bin hiếm nhất đã phủ chứ không từ mục tiêu, vì mục tiêu chưa phủ thì chưa có thống kê. Như vậy ở v3, chọn mục tiêu nào thì test sinh ra cũng như nhau, nên ngang nhau là điều dự đoán được. Hai: em chạy lại 400 lần chạy của vòng 50 seed trên FIFO và CACHE, ghi thời điểm chạm từng bin, trùng hệt số liệu cũ. Năm bin cuối của FIFO đều là almost_full bật ở một ngưỡng cụ thể, là lá của đồ thị, tiền điều kiện đã phủ từ trước đó 100 đến 145 nghìn chu kỳ; lúc cần chọn, đồ thị không phân biệt được chúng. Với CACHE, phần đuôi gần như chỉ một bin là flush khi 16 line dirty, lúc chạm nó không còn bin nào khác để chọn. Ba: để kiểm tra đúng nghĩa, em chốt trước một thí nghiệm mới, 20 seed 6000 đến 6019, cho mục tiêu điều khiển ràng buộc và tiền tố. Chọn theo độ khó vẫn không nhanh hơn chọn đều trên IP nào, trên FIFO còn nghiêng về chậm hơn. Bài học: trên các IP này cái khó là tổ hợp hiếm của cấu hình và lưu lượng, không phải chuỗi trạng thái dài; muốn chọn mục tiêu có tác dụng thì phải suy ra ràng buộc cho bin chưa phủ từ cấu trúc, ví dụ bằng BMC.");
}

// ========== 14. OSS + UVM ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("IP mã nguồn mở và môi trường UVM", { placeholder: "title" });
  T(s, "IP mã nguồn mở (20 seed 3000–3019)", { x: 0.5, y: 1.2, w: 4.3, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  T(s, bullets([
    "Đề xuất đạt 100%: UART_OSS 19/20, FIFO_OSS 20/20, CACHE_OSS 18/20; CRT, RFUZZ, DirectFuzz 0/20",
    "So với Uniform v3 (baseline chính): UART_OSS nhanh hơn, p = 0,047 chưa hiệu chỉnh (A12 0,69), vòng 50 seed không lặp lại (p Holm 0,62); FIFO_OSS, CACHE_OSS ngang",
    "Phát hiện trên RTL gốc uart_rx.v: cờ overrun bật khi byte cũ được đọc đúng chu kỳ byte mới xong, dù không mất byte",
  ], 13), { x: 0.5, y: 1.62, w: 4.3, h: 3.4 });
  card(s, 5.1, 1.2, 4.4, 3.85, C.background2, "uvm");
  T(s, "UVM trên Verilator 5.054 và ModelSim SE", { x: 5.3, y: 1.3, w: 4.0, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  s.addImage({ path: FIG + "uvm.png", x: 5.3, y: 1.72, w: 4.0, h: 4.0 * 792 / 1928, altText: "Kiến trúc UVM: Python sinh stim.txt, sequence, driver, monitor, scoreboard SV, covergroup SV, trả kết quả về Python" });
  T(s, bullets([
    "Scoreboard + covergroup SV, Python điều khiển qua file stimulus",
    "Golden + 12 lỗi mỗi IP: trace, scoreboard, coverage trùng Python",
    "20 seed × 3 IP qua UVM, đường coverage trùng luồng gốc: Verilator 360/360 (6 phương pháp), ModelSim 420/420 (thêm Uniform v3)",
  ], 11), { x: 5.3, y: 3.45, w: 4.0, h: 1.55 });
  s.addNotes("Trên ba IP mã nguồn mở, các phương pháp có mục tiêu vẫn thắng xa CRT cố định, RFUZZ, DirectFuzz, nhưng so với baseline chính Uniform v3 thì đề xuất chỉ nhanh hơn trên UART_OSS với p bằng 0,047 chưa hiệu chỉnh, và vòng xác nhận 50 seed không lặp lại kết quả này, p Holm 0,62; FIFO_OSS và CACHE_OSS ngang. So với CRT knob ngẫu nhiên cũng không hơn. Em cũng tìm được một hành vi thật trên RTL gốc của uart_rx: cờ overrun bật khi byte cũ được đọc đúng chu kỳ byte mới hoàn tất, dù không mất byte nào. Em gọi đây là hành vi bảo thủ, chưa khẳng định là lỗi. Bên phải là môi trường UVM, chạy trên Verilator 5.054 và ModelSim SE-64 2020.4: có scoreboard và covergroup viết bằng SystemVerilog, thuật toán Python điều khiển qua file stimulus. Em kiểm chéo bản golden và 12 bản lỗi: trace, kết quả scoreboard và coverage đều trùng với luồng Python, Em chạy lại thí nghiệm 20 seed của đề xuất và 5 baseline trên ba IP tự viết qua UVM, tổng 360 lần chạy, trên cả Verilator và ModelSim: cả 360 lần đường coverage trùng hệt luồng gốc và số liệu trùng báo cáo, nên bảng kết quả không phụ thuộc simulator. Em chạy bổ sung baseline chính Uniform v3 trên ModelSim, cũng trùng 60 trên 60.");
}

// ========== 14b. Waveform ==========
{
  const s = newSlide("CONTENT", "Kết quả");
  s.addText("Dump waveform một test trên ModelSim", { placeholder: "title" });
  s.addImage({ path: FIG + "wave_msim_fifo.png", x: 0.5, y: 1.15, w: 9.0, h: 9.0 * 353 / 1888, altText: "Cửa sổ Wave của ModelSim cho một test FIFO: count tăng tới 32, almost_full bật ở 28, full bật ở 32, overflow bật khi push lúc đầy" });
  card(s, 0.5, 3.05, 4.4, 1.95, C.background2, "wave-cmd");
  T(s, [
    { text: "Lệnh (thư mục sim/)", options: { bold: true, color: C.text2, breakLine: true } },
    { text: "make wave IP=fifo", options: { fontFace: "Courier New", fontSize: 12, breakLine: true } },
    { text: "make wave-view IP=fifo", options: { fontFace: "Courier New", fontSize: 12, breakLine: true } },
    { text: "Ghi wave.wlf + wave.vcd, chấm trace bằng scoreboard: WAVE_RESULT: PASS. SIM=icarus nếu không có ModelSim.", options: { fontSize: 12 } },
  ], { x: 0.7, y: 3.15, w: 4.0, h: 1.8 });
  card(s, 5.1, 3.05, 4.4, 1.95, C.background2, "wave-read");
  T(s, [
    { text: "Đọc waveform", options: { bold: true, color: C.text2, breakLine: true } },
    { text: "cfg_af = 27: almost_full bật khi count lên 28", options: { bullet: { indent: 12 }, breakLine: true } },
    { text: "count = 32: full bật", options: { bullet: { indent: 12 }, breakLine: true } },
    { text: "push khi đầy: overflow (sticky) bật", options: { bullet: { indent: 12 }, breakLine: true } },
    { text: "pop: count giảm, almost_full tắt ở 27", options: { bullet: { indent: 12 } } },
  ], { x: 5.3, y: 3.15, w: 4.0, h: 1.8, fontSize: 12, paraSpaceAfter: 3 });
  s.addNotes("Đây là waveform một test FIFO chạy trên ModelSim SE-64 2020.4 bằng lệnh make wave, mở bằng make wave-view. Test có 400 chu kỳ, knob nạp nhanh hơn xả theo pha để thấy trạng thái góc. Ngưỡng almost-full cấu hình là 27 nên cờ bật khi count lên 28; tới 32 thì full bật; push ở chu kỳ kế tiếp khi đầy làm cờ overflow bật và giữ nguyên vì là cờ sticky; sau đó pop làm count giảm và almost_full tắt khi về 27. Lệnh này đồng thời chấm trace bằng scoreboard và cho kết quả PASS, và ghi cả VCD để xem bằng công cụ khác.");
}

// ========== 15. Limitations ==========
{
  const s = newSlide("CONTENT", "Kết luận");
  s.addText("Hạn chế cần nói rõ", { placeholder: "title" });
  const L = [
    ["Giả thuyết cốt lõi chưa đứng", "Ở v3 mục tiêu không điều khiển test; khi có điều khiển, độ khó vẫn không thắng chọn đều"],
    ["Baseline mạnh ngang ngửa", "CRT knob ngẫu nhiên ngang hoặc nhanh hơn trên UART và IP mở; trên IP mở chỉ cần đa dạng ràng buộc là đủ"],
    ["RFUZZ, DirectFuzz rút gọn", "Không dùng mã gốc: cần đưa RTL về FIRRTL và dựng lại chuỗi Scala/Rust, không vừa thời gian"],
    ["IP nhỏ, lỗi cấy", "Lỗi do mình cấy, nhãn “sâu” chưa chuẩn (cache_oss: CRT bắt ở mọi seed, trung vị 1,5k–6k chu kỳ). Không có lỗi thật"],
    ["Đồ thị phụ thuộc khai báo tay", "Người viết coverage plan phải khai báo; chưa tự trích từ RTL"],
    ["Phạm vi simulator", "ModelSim: 420 lần chạy UVM, 36 lỗi cấy; IP mở, ablation, 50 seed chỉ trên Verilator; không có bản quyền Questa/VCS"],
  ];
  L.forEach((r, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 4.6, y = 1.2 + row * 1.28;
    card(s, x, y, 4.4, 1.15, C.background2, "lim-" + i);
    dot(s, x + 0.15, y + 0.15, "!", i < 2 ? C.accent4 : C.accent3, 0.36);
    T(s, [{ text: r[0], options: { bold: true, color: C.text2, breakLine: true, fontSize: 14 } }, { text: r[1], options: { fontSize: 12 } }], { x: x + 0.65, y: y + 0.1, w: 3.6, h: 1.0 });
  });
  s.addNotes("Các hạn chế em muốn nói thẳng. Một, giả thuyết cốt lõi là chọn mục tiêu theo độ khó và phụ thuộc thì chưa đứng được: ở bản v3 mục tiêu không điều khiển nội dung test, và khi cho nó điều khiển thì vẫn không thắng chọn đều. Hai, baseline CRT knob ngẫu nhiên rất mạnh: trên IP mở chỉ cần đa dạng hóa ràng buộc là đóng được coverage, và trên UART_OSS nó còn nhanh hơn có ý nghĩa. Ba, RFUZZ và DirectFuzz là bản tái hiện rút gọn, nên kết quả 0/20 chỉ nói về bản rút gọn, không nói về công cụ gốc; chạy công cụ gốc cần đưa RTL Verilog về FIRRTL và dựng lại chuỗi công cụ Scala, Rust của bài báo, không vừa thời gian đồ án. Bốn, IP nhỏ, lỗi do em cấy, và nhãn lỗi sâu chưa chuẩn, ví dụ trên cache_oss CRT bắt được lỗi 'sâu' ở mọi seed, trung vị chỉ 1,5 đến 6 nghìn chu kỳ. Năm, đồ thị phụ thuộc phải khai báo tay. Sáu, trên ModelSim em mới chạy lại 7 phương pháp với 20 seed trên ba IP tự viết; IP mã nguồn mở, ablation và vòng 50 seed chỉ chạy trên Verilator, em không có bản quyền Questa hay VCS.");
}

// ========== 16. Conclusion ==========
{
  const s = newSlide("TITLE_DARK", "Kết luận");
  s.addText("Kết luận", { placeholder: "title" });
  s.addText([
    { text: "Khung đánh giá công bằng, tái lập: 6 IP, coverage plan chốt trước, bin unreachable có chứng minh; chạy lại qua UVM trùng luồng gốc: Verilator 360/360, ModelSim 420/420", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Kết quả âm chốt trước, có giải thích: độ khó ngang chọn đều (A12 0,46–0,55, 6 IP, 50 seed), kể cả khi mục tiêu điều khiển việc sinh test; bin đuôi là lá của đồ thị", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Hai thành phần có hiệu quả: bandit toán tử (p Holm 0,010 FIFO, 0,017 UART) và cắt tiền tố (CACHE p = 0,024)", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Hướng tiếp: tự trích đồ thị phụ thuộc từ RTL, IP lớn hơn với lỗi thật, so với RFUZZ/DirectFuzz gốc, chạy cả IP mã nguồn mở và ablation trên simulator thương mại", options: { bullet: true, color: C.accent2 } },
  ], { isTextBox: true, x: 0.6, y: 2.15, w: 8.8, h: 3.0, fontSize: 15, color: C.background2, valign: "top", margin: 0 });
  s.addNotes("Tóm lại, đồ án có ba đóng góp. Một, khung đánh giá công bằng và tái lập: 6 IP, coverage plan chốt trước, bin unreachable có chứng minh, và thí nghiệm 20 seed của 6 phương pháp chạy lại qua UVM trùng luồng gốc 360 trên 360 lần trên cả Verilator và ModelSim, thêm Uniform v3 trên ModelSim trùng 60 trên 60. Hai, một kết quả âm có thiết kế chốt trước và có giải thích: chọn mục tiêu theo độ khó ngang chọn đều trên cả 6 IP, kể cả khi mục tiêu điều khiển việc sinh test, vì bin đuôi là lá của đồ thị với tiền điều kiện đã phủ từ sớm. Ba, hai thành phần có hiệu quả đo được là bandit chọn toán tử và cắt tiền tố. Hướng phát triển: tự trích đồ thị phụ thuộc từ RTL, thử IP lớn hơn với lỗi thật, so với mã gốc RFUZZ/DirectFuzz và chạy cả IP mã nguồn mở, ablation trên simulator thương mại. Em cảm ơn thầy cô đã lắng nghe.");
}

// ========== 17. Q&A prep ==========
{
  const s = newSlide("CONTENT", "Phụ lục");
  s.addText("Phụ lục: câu hỏi bảo vệ dự kiến", { placeholder: "title" });
  const Q = [
    "Kết quả âm về độ khó thì đóng góp của đồ án là gì?",
    "Vì sao CRT knob ngẫu nhiên mới là baseline đúng?",
    "Vì sao RFUZZ, DirectFuzz 0/20? Có bất công không?",
    "Vì sao phải chốt trước vòng 50 seed và hiệu chỉnh Holm?",
    "Đồ thị phụ thuộc khai báo tay có làm lệch kết quả?",
    "Coverage định nghĩa bằng Python có đáng tin như covergroup?",
    "Lỗi cấy do mình viết thì đánh giá có khách quan?",
    "Vì sao đổi đề tài từ M17 sang M19?",
  ];
  Q.forEach((q, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 4.6, y = 1.2 + row * 0.95;
    card(s, x, y, 4.4, 0.82, C.background2, "q-" + i);
    dot(s, x + 0.15, y + 0.2, String(i + 1), C.accent1, 0.42);
    T(s, q, { x: x + 0.7, y: y + 0.06, w: 3.6, h: 0.7, fontSize: 13, valign: "middle" });
  });
  s.addNotes([
    "Gợi ý trả lời (không trình chiếu, chỉ để luyện):",
    "1. Ba ý, có số: (a) khung đánh giá công bằng, tái lập qua UVM: Verilator 360/360, ModelSim 420/420; (b) kết quả âm chốt trước có giải thích: ở v3 mục tiêu không điều khiển nội dung test (mix = 1 do tinh chỉnh chọn), và thí nghiệm cơ chế 6000–6019 cho mục tiêu điều khiển việc sinh test thì độ khó vẫn không thắng chọn đều trên IP nào; bin đuôi FIFO là af_rise_cfg_k, lá của đồ thị, tiền điều kiện phủ từ trước 100–145k chu kỳ, nên đồ thị không có thông tin lúc cần chọn; (c) bandit (p Holm 0,010 FIFO, 0,017 UART) và cắt tiền tố (CACHE). Một kết quả âm có giải thích giúp người sau khỏi đi vào cùng hướng.",
    "2. CRT cố định quá yếu, thắng nó không chứng minh được gì. Knob ngẫu nhiên là cách kỹ sư làm thật: đổi ràng buộc giữa các test. Nó không dùng phản hồi coverage, nên là đối chứng đúng cho câu hỏi 'phản hồi coverage có giúp không'.",
    "3. Đây là bản tái hiện rút gọn (đột biến bit/trường đầu vào). Đột biến bit phá trạng thái sâu như FIFO đầy, cache 16 line dirty. Kết quả chỉ nói về bản rút gọn, đã ghi trong hạn chế.",
    "4. Đã xem nhiều vòng kết quả và nhiều phép so sánh; nếu chọn p sau thì dễ có kết luận giả. Commit thiết kế trước khi chạy seed 5000–5049, Holm trên 6 phép chính.",
    "5. Có thể: chất lượng đồ thị ảnh hưởng thành phần phụ thuộc. Nhưng ablation bỏ phụ thuộc cũng ngang, nên kết luận không dựa vào đồ thị. Hướng tiếp là tự trích từ RTL.",
    "6. Coverage Python là nguồn duy nhất cho mọi simulator (ModelSim Starter không hỗ trợ covergroup). UVM có covergroup SV và kiểm chéo cho thấy trùng với Python trên golden và 12 bản lỗi.",
    "7. Lỗi cấy giữ lại, không dùng để tinh chỉnh; thêm IP mã nguồn mở do người khác viết; coverage plan IP mở commit trước khi đọc RTL. Vẫn là hạn chế vì không có lỗi thật.",
    "8. Từ 20/9 đến trước 06/12 em đăng ký M17 và chỉ đọc 3 tài liệu, chưa có sản phẩm; từ 06/12 chuyển sang M19 (trả lời theo những gì đã thống nhất với GVHD).",
  ].join("\n"));
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
