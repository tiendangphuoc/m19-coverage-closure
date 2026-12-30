// Sinh báo cáo đồ án (.docx) theo mẫu thuyết minh Khoa Điện - Điện tử, ĐH Bách khoa TP.HCM.
// Chạy: node docs/report/build_report.js  (cần docs/report/data.json và docs/report/fig/*.png)
const fs = require("fs");
const path = require("path");
const D = require("docx");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  HeadingLevel, PageBreak, Footer, PageNumber, NumberFormat, TableOfContents, StyleLevel, BorderStyle,
  ShadingType, LevelFormat, SectionType, VerticalAlign, LineRuleType,
} = D;

const HERE = __dirname;
const data = JSON.parse(fs.readFileSync(path.join(HERE, "data.json"), "utf8"));
const FONT = "Times New Roman";
const mm = (x) => Math.round((x * 1440) / 25.4);
const LINE = 312; // 1.3 dòng
const TEXT_W = mm(210 - 40 - 25); // bề rộng vùng chữ (DXA)

// ---------------------------------------------------------------- helpers
function runs(text, base = {}) {
  // hỗ trợ **đậm** và *nghiêng* đơn giản; dấu sao thật trong nội dung viết là ∗ (U+2217) và được in ra *
  const out = [], star = (x) => x.replace(/∗/g, "*");
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: star(text.slice(last, m.index)), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: star(t.slice(2, -2)), bold: true, ...base }));
    else out.push(new TextRun({ text: star(t.slice(1, -1)), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: star(text.slice(last)), ...base }));
  return out;
}
const P = (text, o = {}) => new Paragraph({ children: runs(text), alignment: AlignmentType.JUSTIFIED,
  indent: o.noIndent ? undefined : { firstLine: mm(10) }, ...o.p });
const C = (text, o = {}) => new Paragraph({ children: runs(text, o.run || {}), alignment: AlignmentType.CENTER, ...o.p });
let firstH1 = true;
const H1 = (text) => { const pb = !firstH1; firstH1 = false; return new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(text.toUpperCase())], pageBreakBefore: pb }); };
const H2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });
const H3 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(text)] });
const B = (text, level = 0) => new Paragraph({ children: runs(text), numbering: { reference: "bul", level }, alignment: AlignmentType.JUSTIFIED });
const N = (text, ref) => new Paragraph({ children: runs(text), numbering: { reference: ref, level: 0 }, alignment: AlignmentType.JUSTIFIED });
const EQ = (text) => new Paragraph({ children: [new TextRun({ text, italics: true })], alignment: AlignmentType.CENTER });
const CODE = (lines) => lines.map((l) => new Paragraph({ children: [new TextRun({ text: l || " ", font: "Courier New", size: 16 })],
  spacing: { before: 0, after: 0, line: 240 }, indent: { left: mm(5) } }));

let figNo = {}, tabNo = {};
function chap() { return state.chapter; }
const state = { chapter: 0 };
function figure(file, caption, widthMm) {
  const ch = chap(); figNo[ch] = (figNo[ch] || 0) + 1;
  const buf = fs.readFileSync(path.join(HERE, "fig", file));
  const { w, h } = pngSize(buf);
  const wpx = Math.round((Math.min(widthMm, 145) / 25.4) * 96);
  const hpx = Math.round((wpx * h) / w);
  const label = `Hình ${ch}-${figNo[ch]}`;
  return { label, nodes: [
    new Paragraph({ children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpx, height: hpx },
      altText: { title: label, description: caption, name: file } })], alignment: AlignmentType.CENTER, keepNext: true }),
    new Paragraph({ style: "FigCaption", children: [new TextRun(`${label} ${caption}`)] }),
  ] };
}
function pngSize(buf) { return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) }; }
function table(caption, header, rows, widthsMm, o = {}) {
  const ch = chap(); tabNo[ch] = (tabNo[ch] || 0) + 1;
  const label = `Bảng ${ch}-${tabNo[ch]}`;
  const total = widthsMm.reduce((a, b) => a + b, 0);
  const cw = widthsMm.map((x) => Math.round((x / total) * TEXT_W));
  cw[cw.length - 1] = TEXT_W - cw.slice(0, -1).reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const fs_ = o.size || 22;
  const cell = (t, i, head, keep) => new TableCell({
    width: { size: cw[i], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    shading: head ? { fill: "E8EEF7", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: [new Paragraph({ children: runs(String(t), { size: fs_, bold: head || undefined }),
      alignment: (o.alignLeft || []).includes(i) ? AlignmentType.LEFT : AlignmentType.CENTER, spacing: { before: 0, after: 0, line: 260 }, keepNext: keep || undefined })],
  });
  // o.keep: giữ cả bảng trên một trang (bảng ngắn), tránh dòng mồ côi khi bảng bị tách trang
  const trs = [new TableRow({ tableHeader: true, cantSplit: true, children: header.map((t, i) => cell(t, i, true, o.keep)) })]
    .concat(rows.map((r, ri) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false, o.keep && ri < rows.length - 1)) })));
  return { label, nodes: [
    new Paragraph({ style: "TabCaption", children: [new TextRun(`${label} ${caption}`)], keepNext: true }),
    new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: cw, rows: trs }),
    new Paragraph({ children: [], spacing: { before: 0, after: 60 } }),
  ] };
}

// ---------------------------------------------------------------- nội dung
const body = [];
const add = (...xs) => xs.forEach((x) => (x && x.nodes ? body.push(...x.nodes) : Array.isArray(x) ? body.push(...x) : body.push(x)));
const SUP = { "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" };
const vn = (x) => String(x).replace(".", ",");
const fmtP = (p) => { if (p >= 1e-3) return vn(p.toFixed(3)); const [m, e] = p.toExponential(1).split("e-"); return `${vn(m)}·10⁻${e.split("").map((c) => SUP[c]).join("")}`; };
const NAME = { CRT: "CRT", "CRT-RandKnob": "CRT knob ngẫu nhiên", RFUZZ: "RFUZZ", DirectFuzz: "DirectFuzz", Uniform: "Uniform bản v2", Proposed: "Đề xuất",
  "Abl-noDiff": "Bỏ độ khó", "Abl-noDeps": "Bỏ đồ thị phụ thuộc", "Abl-noBandit": "Bỏ bandit", "Abl-noPrefix": "Bỏ cắt tiền tố",
  "Var-UCB1": "Biến thể UCB1", "Var-NearMiss": "Biến thể thưởng near-miss", "Proposed-v2": "Đề xuất bản v2", "Uniform-v3": "Uniform v3 (baseline chính)" };
const CF = data.confirm; const cft = (fam, ip, vs) => CF.tests.find((t) => t.family === fam && t.ip === ip && t.vs === vs); const cfr = (ip, m) => CF.ips[ip].rows[m];
const IP6 = ["fifo", "cache", "uart", "uart_oss", "fifo_oss", "cache_oss"];
const UP = (ip) => ip.toUpperCase();
const a2 = (x) => vn(x.toFixed(2));
const cfSig = (fam, vs) => IP6.filter((ip) => { const t = cft(fam, ip, vs); return t && t.p_holm < 0.05 && t.a12 > 0.5; });
const cfWorse = (fam, vs) => IP6.filter((ip) => { const t = cft(fam, ip, vs); return t && t.p_holm < 0.05 && t.a12 < 0.5; });
const listIP = (xs) => (xs.length ? xs.map(UP).join(", ") : "không IP nào");
const cfTxt = (fam, ip, vs) => { const t = cft(fam, ip, vs); return `p = ${fmtP(t.p)}, p Holm = ${fmtP(t.p_holm)}, A12 = ${a2(t.a12)}`; };
const crk = (ip) => { const q = stat(ip, "CRT-RandKnob"); return `p = ${fmtP(q.p)}, A12 = ${a2(q.a12)}`; };

const row = (ip, m) => data[ip].rows.find((r) => r.m === m);
const cmpU = (ip) => { const r = row(ip, "Uniform-v3"), q = stat(ip, "Uniform-v3"); return `${r.n100}/20 seed so với ${row(ip, "Proposed").n100}/20, p = ${fmtP(q.p)}, A12 = ${vn(q.a12.toFixed(2))}`; };
const stat = (ip, m) => data[ip].stats.find((x) => x.m === m);
const us = (ip, m) => vn(data[ip].us_total[m].toFixed(2));
// ===== CHƯƠNG 1
state.chapter = 1;
add(H1("1. Giới thiệu"));
add(H2("1.1 Tổng quan"));
add(P("Kiểm chứng thiết kế (Design Verification, DV) là bước kiểm tra một thiết kế RTL có hoạt động đúng theo đặc tả hay không trước khi chế tạo. Ở các thiết kế số hiện nay, công sức kiểm chứng thường chiếm phần lớn chu kỳ phát triển, và kiểm chứng dựa trên mô phỏng vẫn là phương pháp chủ đạo vì áp dụng được cho thiết kế lớn."));
add(P("Trong kiểm chứng dựa trên mô phỏng, kỹ sư định nghĩa một **coverage plan** gồm các **bin** chức năng, mỗi bin là một tình huống cần được thử (ví dụ FIFO đầy và có đồng thời push, pop). Công việc kết thúc khi đạt **coverage closure**, tức là mọi bin có thể đạt đều đã được phủ. Phương pháp phổ biến trong công nghiệp là sinh stimulus ngẫu nhiên có ràng buộc (constrained-random testing, CRT). CRT phủ rất nhanh phần lớn bin, nhưng những bin khó ở phần đuôi đòi hỏi tổ hợp hiếm giữa cấu hình và trạng thái, nên tốn nhiều chu kỳ mô phỏng hoặc phải viết test có hướng bằng tay."));
add(P("Đồ án này nghiên cứu câu hỏi của đề tài M19 trong danh mục đề tài ICSLab [10]: **chọn mục tiêu và thay đổi ràng buộc stimulus theo các coverage bin còn thiếu có giảm thời gian đóng coverage trên các IP điều khiển hay không**. Đồ án xây dựng một khung kiểm chứng mở cho ba IP (FIFO, cache controller, UART), cài đặt các phương pháp đối chứng và một phương pháp đề xuất, rồi so sánh trên cùng simulator, cùng ngân sách chu kỳ và nhiều seed. Để giảm thiên vị do tự viết IP, phương pháp được kiểm tra thêm trên ba IP mã nguồn mở do người khác viết, và kết luận chính được kiểm lại bằng một kiểm định xác nhận 50 seed có phép so sánh chính chốt trước khi chạy."));
add(H2("1.2 Tình hình nghiên cứu trong và ngoài nước"));
add(P("**Sinh test hướng coverage (coverage-directed generation, CDG).** Hướng này dùng thông tin coverage để điều chỉnh bộ sinh stimulus. Fine và Ziv [4] dùng mạng Bayes để học quan hệ giữa tham số stimulus và các sự kiện coverage, sau đó suy ngược tham số cho sự kiện còn thiếu. Ý tưởng học quan hệ giữa knob của bộ sinh và bin được kế thừa trong đồ án ở dạng thống kê đơn giản hơn."));
add(P("**Fuzzing RTL có phản hồi coverage.** RFUZZ [1] áp dụng kỹ thuật fuzzing kiểu AFL cho RTL. Đầu vào là chuỗi bit gồm các chân input theo từng chu kỳ, và phản hồi là *mux control coverage*: mỗi tín hiệu chọn của bộ mux 2:1 là một điểm phủ, được tính là phủ khi nhận cả hai giá trị 0 và 1 trong cùng một test. Bài báo cho thấy fuzzing có phản hồi vượt kiểm thử ngẫu nhiên, và có thể tăng tốc mô phỏng bằng FPGA. Mã nguồn công khai của RFUZZ gồm bước chèn điểm đo vào thiết kế ở dạng FIRRTL, một trình mô phỏng Verilator đóng vai trò máy chủ, và bộ fuzzer kiểu AFL viết bằng Rust trao đổi với máy chủ qua bộ nhớ dùng chung. DirectFuzz [2] bổ sung tính có hướng cho RFUZZ. Kỹ sư chọn một module instance mục tiêu, và input càng gần mục tiêu trên đồ thị kết nối instance càng được cấp nhiều năng lượng đột biến. Trên 12 mục tiêu thuộc 8 thiết kế, DirectFuzz phủ mục tiêu nhanh hơn RFUZZ trung bình 2,23 lần, tối đa 17,5 lần."));
add(P("**Sinh stimulus có cấu trúc.** Luo và cộng sự [3] chỉ ra rằng đột biến mức bit gần như không tạo được lệnh hợp lệ cho vi xử lý. Công cụ MPFuzz của nhóm kết hợp mô phỏng ký hiệu với bộ giải SMT Z3 để nhắm từng mux chưa phủ, rồi đột biến theo văn phạm lệnh. Cùng số chu kỳ, coverage đạt được cao hơn fuzzing thuần ít nhất 4 lần. Ngoài ra, các công trình fuzzing phần cứng khác tập trung vào tìm lỗi: DifuzzRTL [5] dùng kiểm thử vi sai trên vi xử lý, còn *Fuzzing Hardware Like Software* [6] dịch RTL thành mô hình phần mềm để dùng lại fuzzer phần mềm."));
add(P("**CDG dùng học máy.** Ioannides và Eder [12] tổng quan các cách tự động hóa CDG bằng học máy, từ mạng Bayes, giải thuật di truyền tới học tăng cường. Bennett và Eder [13] cập nhật tổng quan này năm 2025 và có hai nhận xét liên quan trực tiếp tới đồ án: sinh ngẫu nhiên giả là baseline mà phần lớn công trình dùng để so sánh, và học tăng cường là nhóm kỹ thuật ít được kiểm chứng nhất cho coverage closure; trong số các công trình được tổng quan có cả cách mô hình hóa việc chọn ràng buộc như một bài toán bandit với cận tin cậy trên (UCB). Gal, Haber và Ziv [14] dùng mạng nơ-ron sâu kết hợp lấy mẫu thông minh để tăng tốc closure. Hughes và cộng sự [15] dùng mạng nơ-ron, trong đó có deep Q-network, học quan hệ giữa thiết lập mô phỏng ngẫu nhiên và kết quả coverage, rồi sinh thiết lập tốt hơn cho các lần chạy sau trên lõi RISC-V CVA6. Gần đây, LLM4DV [16] dùng mô hình ngôn ngữ lớn sinh stimulus theo phản hồi coverage và so với constrained-random đơn giản, còn HyPFuzz [17] dùng công cụ formal để đưa fuzzer tới các điểm coverage khó."));
add(P("Các công trình fuzzing ở trên chủ yếu dùng coverage cấu trúc sinh tự động (như mux toggle) và nhắm vào vi xử lý hoặc module cố định. Các công trình CDG dùng học máy thì thường học trực tiếp từ tham số của bộ sinh sang coverage. Như vậy, việc dùng bandit để phân bổ ràng buộc và dùng formal hỗ trợ sinh test đều đã có tiền lệ. Phần đồ án thử nghiệm là sự kết hợp ở mức bin của functional coverage do người dùng định nghĩa: chọn bin mục tiêu theo độ khó và đồ thị phụ thuộc giữa các bin, rồi cắt tiền tố test đúng tại chu kỳ chạm bin nguồn. Ở trong nước, trong phạm vi tìm kiếm của mình, đồ án chưa tìm thấy công bố về sinh stimulus có hướng cho functional coverage do người dùng định nghĩa. Khảo sát này vẫn chưa phải một khảo sát hệ thống; các bài ở đây được chọn vì gần nhất với câu hỏi của đề tài. Bảng 1-1 tóm tắt vị trí của đồ án so với ba bài tham khảo chính của đề tài."));
add(table("So sánh đồ án với các công trình tham khảo chính",
  ["", "RFUZZ [1]", "DirectFuzz [2]", "MPFuzz [3]", "Đồ án"],
  [["Phản hồi", "mux toggle", "mux toggle trong instance mục tiêu", "FMTC (chuỗi toggle của mux)", "functional coverage do người dùng định nghĩa"],
   ["Mục tiêu", "toàn thiết kế", "một module instance", "từng mux chưa phủ", "từng bin chưa phủ, chọn động"],
   ["Sinh đầu vào", "đột biến mức bit", "đột biến mức bit + năng lượng theo khoảng cách", "SMT + đột biến theo văn phạm lệnh", "ràng buộc học được + đột biến + tái dùng tiền tố"],
   ["Phân bổ ngân sách", "đều", "theo khoảng cách", "xen kẽ hai pha", "Thompson sampling và bandit"],
   ["Bin unreachable", "không xét", "không xét", "không xét", "chứng minh bằng formal, báo cáo riêng"]],
  [22, 25, 30, 30, 38], { size: 20, alignLeft: [0] }));
add(H2("1.3 Nhiệm vụ đồ án"));
add(P("Đồ án là bản thu gọn của đề tài M19 (lộ trình gốc dành cho luận văn khoảng 18 tháng), thực hiện từ 06/12 đến 20/12/2026. Các nhiệm vụ cụ thể:"));
add(N("**Nhiệm vụ 1:** Tìm hiểu kiểm chứng dựa trên mô phỏng, functional coverage, constrained-random và fuzzing RTL. Đọc ba bài tham khảo R64, R65, R66 của đề tài.", "nv"));
add(N("**Nhiệm vụ 2:** Thiết kế ba IP điều khiển bằng Verilog (FIFO, cache controller, UART). Mỗi IP có mô hình tham chiếu, scoreboard, coverage plan cố định trước thí nghiệm và 12 lỗi cấy giữ lại.", "nv"));
add(N("**Nhiệm vụ 3:** Chứng minh các bin không thể đạt bằng phương pháp hình thức và báo cáo riêng.", "nv"));
add(N("**Nhiệm vụ 4:** Cài đặt các phương pháp đối chứng (constrained-random ở hai mức, chọn mục tiêu đều, bản tái hiện rút gọn của RFUZZ và DirectFuzz) và phương pháp đề xuất. Phương pháp đề xuất chọn mục tiêu theo độ khó và quan hệ phụ thuộc trạng thái, kết hợp bandit phân bổ ngân sách.", "nv"));
add(N("**Nhiệm vụ 5:** Đánh giá trên cùng simulator, ngân sách và 20 seed: thời gian đạt ngưỡng coverage, bin còn thiếu, lỗi cấy phát hiện, chi phí học. Kèm kiểm định thống kê và ablation.", "nv"));
add(N("**Nhiệm vụ 6:** Xây dựng môi trường SystemVerilog/UVM (sequence, driver, monitor, scoreboard, covergroup) cho ba IP, để thuật toán sinh test điều khiển stimulus vào UVM; kèm testbench SystemVerilog đơn giản cho ModelSim. Kiểm chéo cả hai với luồng Verilator.", "nv"));
add(P("Kết quả chính và ba đóng góp của đồ án được tóm tắt ở Mục 6.1."));
add(P("**Giới hạn đề tài:** môi trường UVM được phát triển và chạy chính trên simulator mã nguồn mở Verilator 5.054, sau đó được kiểm lại trên ModelSim SE-64 2020.4 (kiểm chéo bản đúng và 36 bản lỗi cấy, kiểm phần trăm covergroup, vòng lặp đóng coverage của phương pháp đề xuất với một seed, và thí nghiệm nhiều seed đủ 20 seed: 7 phương pháp × 20 seed × 3 IP = 420 lần chạy, trùng luồng Verilator 420/420); chưa chạy trên Questa, VCS hay Xcelium vì không có bản quyền các simulator này; thí nghiệm chính chạy trên luồng Python + Verilator vì nhanh hơn, còn luồng UVM được dùng để đối chiếu. Testbench SystemVerilog đơn giản được kiểm chéo nhiều test trên cả Icarus và ModelSim. IP do đồ án tự viết, kích thước nhỏ. Lỗi được cấy thủ công, không có lỗi thật. RFUZZ và DirectFuzz là bản tái hiện rút gọn ý tưởng của bài báo, không dùng mã nguồn gốc, nên không đại diện cho công cụ gốc."));

// ===== CHƯƠNG 2
state.chapter = 2;
add(H1("2. Lý thuyết"));
add(H2("2.1 Kiểm chứng dựa trên mô phỏng"));
add(P("Một testbench mô phỏng gồm các thành phần sau:"));
add(B("**Bộ sinh stimulus** tạo chuỗi giá trị input cho DUT (Design Under Test) theo từng chu kỳ clock."));
add(B("**Monitor** ghi lại output và các tín hiệu cần quan sát thành một trace."));
add(B("**Mô hình tham chiếu** mô tả hành vi đúng theo đặc tả ở mức trừu tượng."));
add(B("**Scoreboard** so sánh output của DUT với mô hình tham chiếu để phát hiện lỗi."));
add(B("**Coverage** đo những tình huống đã được thử."));
add(P("Scoreboard trả lời câu hỏi \"những gì đã thử có đúng không\", còn coverage trả lời câu hỏi \"đã thử đủ chưa\". Một lần chạy dài không báo lỗi chỉ có ý nghĩa khi coverage cho thấy các tình huống quan trọng đã được thử."));
add(H2("2.2 Functional coverage và coverage closure"));
add(P("Code coverage (dòng, nhánh, toggle) được công cụ đo tự động nhưng không phản ánh ý nghĩa chức năng. Functional coverage do kỹ sư định nghĩa từ đặc tả dưới dạng các bin. Trong SystemVerilog, bin được khai báo bằng covergroup, coverpoint và cross. Ví dụ, với FIFO 32 phần tử, các bin *cnt_0* đến *cnt_32* biểu diễn mức đầy, còn bin *op_pushpop@full* biểu diễn việc push và pop đồng thời khi FIFO đầy."));
add(P("Tỉ lệ coverage thường tăng rất nhanh lúc đầu rồi chững lại ở phần đuôi, tương tự bài toán sưu tập phiếu (coupon collector). Một số bin không thể đạt do ràng buộc của thiết kế (unreachable). Nếu không loại ra, các bin này khiến coverage không bao giờ đạt 100%. Vì vậy chúng cần được xác minh và báo cáo riêng."));
add(H2("2.3 Sinh stimulus ngẫu nhiên có ràng buộc"));
add(P("Trong CRT, kỹ sư mô tả không gian stimulus bằng các ràng buộc, ví dụ xác suất push mỗi chu kỳ là 0,5. Đồ án gọi các tham số này là **knob**. Mỗi knob có một tập mức rời rạc, và một bộ giá trị knob xác định một phân phối stimulus. Trong thực tế, một regression CRT thường gồm nhiều test, mỗi test dùng một bộ ràng buộc hoặc cấu hình khác nhau. Đồ án dùng hai mức CRT: CRT với một bộ knob mặc định cố định, và CRT rút ngẫu nhiên một bộ knob cho mỗi test. Sinh test hướng coverage (CDG) thì thay đổi bộ knob theo các bin còn thiếu."));
add(H2("2.4 Fuzzing RTL"));
add(P("Fuzzing có phản hồi coverage duy trì một **corpus** gồm các test từng làm tăng coverage. Ở mỗi bước, fuzzer chọn một test trong corpus, đột biến nó (lật bit, ghi đè khối, nhân bản, xóa, ghép hai test) rồi chạy. Test mới được giữ lại nếu tạo thêm coverage. Fuzzing có hướng gán cho mỗi test một **năng lượng**, tức là số lần đột biến, giảm dần theo khoảng cách tới mục tiêu. Kết hợp với lịch annealing, fuzzer khám phá rộng lúc đầu rồi khai thác dần về phía mục tiêu [2]."));
add(H2("2.5 Bài toán bandit và Thompson sampling"));
add(P("Bài toán multi-armed bandit cần phân bổ lượt thử giữa K lựa chọn có xác suất thưởng chưa biết, sao cho cân bằng giữa khám phá và khai thác. Với thưởng nhị phân, niềm tin về xác suất thưởng θ của một lựa chọn được biểu diễn bằng phân phối Beta. Sau s lần thành công và f lần thất bại, xuất phát từ tiên nghiệm Beta(1, 1):"));
add(EQ("θ | s, f  ~  Beta(1 + s, 1 + f)"));
add(P("Thompson sampling rút một mẫu θ̃ từ phân phối của mỗi lựa chọn và chọn lựa chọn có θ̃ lớn nhất. Lựa chọn còn ít dữ liệu có phân phối rộng nên vẫn có cơ hội được chọn, còn lựa chọn thất bại nhiều có phân phối dồn về 0. Khi môi trường thay đổi theo thời gian, các bộ đếm được chiết khấu bằng hệ số γ < 1 sau mỗi vòng để quên dần dữ liệu cũ."));
add(H2("2.6 Kiểm chứng hình thức: BMC và k-induction"));
add(P("Bounded model checking (BMC) mã hóa hệ chuyển trạng thái trong k bước kể từ reset thành công thức SAT/SMT và tìm phản ví dụ vi phạm tính chất P. k-induction bổ sung bước quy nạp: nếu P đúng ở k trạng thái liên tiếp bất kỳ thì P cũng đúng ở trạng thái thứ k+1. Khi cả bước cơ sở (BMC) và bước quy nạp đều thành công, P đúng với mọi trạng thái đạt được. Do đó một bin vi phạm P là unreachable."));
add(H2("2.7 Kiểm định thống kê"));
add(P("Kết quả của các phương pháp ngẫu nhiên dao động theo seed, nên đồ án dùng kiểm định phi tham số Mann-Whitney U (hai phía) để so sánh phân phối thời gian đạt 100% coverage giữa hai phương pháp. Lần chạy không đạt trong ngân sách B được gán giá trị B + 1. Độ lớn hiệu ứng được đo bằng chỉ số Vargha-Delaney [9]:"));
add(EQ("A12 = P(X < Y) + 0,5 · P(X = Y)"));
add(P("Trong đó X là thời gian của phương pháp đề xuất và Y là thời gian của phương pháp đối chứng. A12 = 0,5 nghĩa là hai phương pháp ngang nhau. A12 ≥ 0,71 thường được xem là hiệu ứng lớn."));

// ===== CHƯƠNG 3
state.chapter = 3;
add(H1("3. Thiết kế và thực hiện phần cứng"));
add(P("Chương này trình bày ba IP được dùng làm DUT, bộ lỗi cấy, testbench SystemVerilog và phần chứng minh bin unreachable. Các IP được viết bằng Verilog-2005 tổng hợp được, có thêm tín hiệu quan sát nội bộ (trạng thái FSM, bộ đếm) để đo coverage."));
add(H2("3.1 Yêu cầu thiết kế"));
add(table("Yêu cầu đối với các IP thử nghiệm",
  ["Yêu cầu", "Cụ thể"],
  [["Số IP", "3, thuộc ba loại khác nhau: hàng đợi, bộ nhớ đệm, giao tiếp nối tiếp"],
   ["Tính điều khiển", "mỗi IP có cấu hình chạy được lúc hoạt động, FSM hoặc bộ đếm, và cờ lỗi"],
   ["Coverage plan", "60–170 bin mỗi IP, cố định trước thí nghiệm, có bin khó ở dạng tổ hợp cấu hình × trạng thái và chuỗi sự kiện"],
   ["Kiểm tra đúng sai", "mô hình tham chiếu độc lập, so từng chu kỳ hoặc từng giao dịch"],
   ["Lỗi cấy", "12 lỗi mỗi IP, có phân loại, trong đó 3 lỗi chỉ lộ ra ở tình huống hiếm"],
   ["Tính tất định", "reset đưa mọi thanh ghi điều khiển về giá trị xác định; trace giống nhau trên mọi simulator"]],
  [35, 110], { alignLeft: [0, 1] }));
add(H2("3.2 IP1: FIFO đồng bộ có ngưỡng cấu hình"));
add(P("FIFO có độ sâu 32 phần tử, dữ liệu 8 bit. Ngưỡng almost-full (cfg_af) và almost-empty (cfg_ae) cấu hình được trong khoảng 0–31. FIFO có lệnh flush, cờ lỗi sticky overflow và underflow, và lệnh clr_err để xóa cờ lỗi. Khi FIFO đầy, push được chấp nhận nếu có pop đồng thời. Bảng 3-2 liệt kê giao diện của FIFO."));
add(table("Giao diện của IP FIFO",
  ["Tín hiệu", "Hướng", "Mô tả"],
  [["push, pop, flush, clr_err", "vào", "lệnh ghi, đọc, xóa hàng đợi, xóa cờ lỗi"],
   ["din[7:0]", "vào", "dữ liệu ghi"], ["cfg_af[4:0], cfg_ae[4:0]", "vào", "ngưỡng almost-full (count ≥ cfg_af+1), almost-empty (count ≤ cfg_ae)"],
   ["dout[7:0]", "ra", "phần tử đầu hàng"], ["full, empty, almost_full, almost_empty", "ra", "cờ trạng thái"],
   ["overflow, underflow", "ra", "cờ lỗi sticky (push khi đầy, pop khi rỗng)"], ["count[5:0]", "ra", "số phần tử hiện có"]],
  [45, 15, 85], { alignLeft: [0, 2] }));
add(P(`Coverage plan của FIFO có ${data.fifo.bins} bin, gồm: 33 bin mức đầy; 20 bin thao tác (idle, push, pop, push+pop, flush) × vùng (rỗng, thấp, cao, đầy); 8 bin sự kiện cờ; 96 bin cờ almost-full hoặc almost-empty theo từng giá trị cấu hình; và 7 bin chuỗi như rút cạn từ đầy về rỗng, 8 lần push+pop liên tiếp khi đầy, hay con trỏ quay vòng 3 lần. Nhóm bin khó là cờ almost-full bật lên ở đúng một ngưỡng cụ thể: bộ ràng buộc phải giữ ngưỡng đó đồng thời đẩy mức đầy lên tới nó. Khi chạy thí nghiệm, các bin chạm muộn nhất là ngưỡng 17 đến 23 (Mục 5.10.2).`));
add(H2("3.3 IP2: Cache controller 2-way write-back"));
add(P("Cache có 8 set, 2 way, mỗi line 4 word 8 bit, chính sách write-back và write-allocate, thay thế LRU. Giao diện CPU gồm req, we, addr và wdata. Truy cập trúng (hit) được trả lời ngay trong chu kỳ đó qua ready và rdata. Giao diện bộ nhớ truyền từng word với tín hiệu mem_ack do testbench điều khiển, nhờ đó tạo được backpressure có độ dài tùy ý. Lệnh flush ghi lại mọi line dirty, lệnh inv vô hiệu hóa toàn bộ cache và bỏ dữ liệu dirty. Hình 3-1 là FSM điều khiển của cache."));
add(figure("fsm.png", "FSM của cache controller", 145));
add(P(`Coverage plan của cache có ${data.cache.bins} bin: trạng thái và chuyển trạng thái; hit/miss × đọc/ghi × way; loại line bị đuổi (rỗng, sạch, dirty) theo đọc/ghi; đuổi line dirty ở từng set; độ dài chờ ack trong WB và REFILL (0, 1, 2–3, 4–7, ≥ 8 chu kỳ); số line dirty khi flush (0 đến 16) và khi inv; yêu cầu CPU khi cache bận; và các tình huống tổng hợp như mọi line đều dirty, ba lần miss liên tiếp cùng set khác tag, hit ngay sau refill. Bin khó nhất là flush khi cả 16 line đều dirty.`));
add(P("Scoreboard của cache theo dõi hai bản bộ nhớ: *giá trị kiến trúc* (lần ghi gần nhất của CPU vào mỗi địa chỉ) và *bộ nhớ thật* (cập nhật từ các lần ghi quan sát được trên bus). Có ba quy tắc. Mọi lần đọc được chấp nhận phải trả về giá trị kiến trúc. Sau inv, giá trị kiến trúc được đặt lại bằng bộ nhớ thật. Khi flush kết thúc, bộ nhớ thật phải bằng giá trị kiến trúc."));
add(H2("3.4 IP3: UART cấu hình được"));
add(P("UART có bộ phát (TX) và bộ thu (RX) độc lập, mỗi bên có FIFO 4 phần tử. Cấu hình gồm: số chu kỳ mỗi bit (2, 4, 8, 16), parity (không, chẵn, lẻ), 1 hoặc 2 stop bit, 7 hoặc 8 bit dữ liệu. Cấu hình chỉ được chấp nhận khi cả TX và RX rảnh; nếu đang bận thì cờ cfg_err bật. Bộ thu phát hiện cạnh xuống, lấy mẫu giữa bit và lọc start giả. Các cờ lỗi sticky gồm parity error, framing error, break và overrun."));
add(P(`Coverage plan của UART có ${data.uart.bins} bin: khung phát và thu theo từng tốc độ × parity và theo từng định dạng; từng loại lỗi đường truyền (parity chẵn, lẻ, framing, break ở 7 bit, overrun, start giả, lỗi ở stop bit thứ hai); mức FIFO TX và RX; phát liên tiếp không nghỉ ở từng tốc độ; đổi cấu hình khi RX bận; và các tình huống đồng thời. Mô hình tham chiếu của UART được viết lại theo đặc tả ở mức chu kỳ, so sánh đường TX, dữ liệu RX và mọi cờ ở từng chu kỳ.`));
add(H2("3.5 Bộ lỗi cấy giữ lại"));
add(P("Mỗi IP có 12 lỗi, được bật bằng macro BUG_1 đến BUG_12 khi biên dịch. Lỗi được thiết kế theo các nhóm lỗi thường gặp: điều kiện biên, so sánh ngưỡng, xử lý đồng thời, reset/flush, handshake, cờ lỗi. Mỗi IP có 9 lỗi đơn và 3 lỗi \"sâu\". Một lỗi được xếp là sâu khi thỏa hai tiêu chí: (1) chỉ kích hoạt sau một chuỗi kích thích dài, gồm ít nhất 3–5 chu kỳ liên tiếp ở trạng thái góc hoặc phải tích lũy trạng thái qua nhiều giao dịch (ví dụ FIFO đầy rồi push và pop đồng thời 8 chu kỳ liên tiếp; bộ nhớ không ack ít nhất 8 chu kỳ liên tiếp khi cache đang ghi về line dirty; nhận trọn một khung lỗi framing rồi xóa cờ đúng chu kỳ lấy mẫu stop bit); (2) sai lệch lan truyền được ra ngõ ra để scoreboard phát hiện, điều được kiểm chứng bằng việc mỗi lỗi sâu đều bị scoreboard bắt ở ít nhất một lần chạy. Lỗi truyền liên tiếp ở baud cao nhất của UART (#10) ban đầu được xếp là sâu nhưng đã bị bỏ nhãn vì điều kiện kích hoạt chỉ là lưu lượng phổ biến nhất, không phải trạng thái góc. Chi tiết chuỗi kích hoạt của từng lỗi sâu ở docs/LOI_SAU.md. Bộ lỗi **không** được dùng để tinh chỉnh phương pháp trên các seed tinh chỉnh mà chỉ dùng ở các vòng đánh giá (xem thêm lưu ý ở Mục 5.1). Bảng 3-3 liệt kê đầy đủ."));
const bugRows = [];
for (let i = 1; i <= 12; i++) { const k = `BUG_${i}`; bugRows.push([String(i), data.fifo.bug_class[k], data.cache.bug_class[k], data.uart.bug_class[k]]); }
add(table("Phân loại 36 lỗi cấy", ["#", "FIFO", "Cache", "UART"], bugRows, [8, 45, 45, 47], { size: 20, alignLeft: [1, 2, 3] }));
add(H2("3.6 Testbench SystemVerilog cho ModelSim"));
add(P("Để chạy được trên ModelSim, đồ án viết testbench tb_top.sv dùng chung cho ba IP. Mỗi IP có một file include mô tả cách nối chân. Testbench đọc file stimulus dạng văn bản do Python sinh: dòng đầu là số test, mỗi test gồm số chu kỳ và các word input. Mỗi test bắt đầu bằng reset 2 chu kỳ. Ở mỗi chu kỳ, testbench áp input, lấy mẫu output trước cạnh lên rồi tạo cạnh clock. Trace được ghi ở dạng nhị phân; bit X hoặc Z, ví dụ ô nhớ FIFO chưa ghi, được quy về 0 khi đọc. Script run_modelsim.do biên dịch và chạy ở chế độ dòng lệnh."));
add(P("Functional coverage và scoreboard được cài trong Python và áp lên trace, thay cho covergroup. Có hai lý do. Thứ nhất, ModelSim bản Intel/Starter thường không hỗ trợ covergroup. Thứ hai, cách này giúp mọi simulator dùng chung đúng một định nghĩa coverage. Kiểm chéo trên Icarus Verilog 12 cho kết quả trace trùng khớp từng bit với luồng Verilator trên cả ba IP, ở bản đúng và ở cả 36 bản lỗi cấy. Testbench này đã chạy trên ModelSim SE-64 2020.4 với một test FIFO 400 chu kỳ (lệnh make wave, 14/12/2026): scoreboard Python chấm trace do ModelSim ghi và cho kết quả PASS. Bộ kiểm chéo nhiều test (make crosscheck SIM=modelsim, 31/12/2026, 20 test với knob mặc định mỗi IP) cũng đã chạy trên ModelSim SE-64 2020.4: trace trùng từng bit với Verilator trên cả ba IP, ở bản đúng và cả 36 bản lỗi cấy, và scoreboard không báo lỗi nào ở bản đúng. Kiểm chéo qua môi trường UVM ở Mục 3.7. Phiên bản có covergroup và scoreboard SystemVerilog là môi trường UVM."));
add(P("Để xem tín hiệu của một test, lệnh make wave IP=fifo (thư mục sim/) sinh một test 400 chu kỳ với knob nạp nhanh hơn xả theo pha (p_push = 0,9, p_pop = 0,3, ngưỡng almost-full cao), chạy testbench, ghi waveform dạng WLF của ModelSim và dạng VCD (đối số +VCD của tb_top.sv), chấm trace bằng scoreboard và vẽ waveform ra file PNG (sim/wave_png.py, đọc VCD trực tiếp). Lệnh make wave-view IP=fifo mở file WLF trong cửa sổ Wave với các tín hiệu chính; với SIM=icarus, cùng lệnh chạy trên Icarus và chỉ ghi VCD. Hình 3-2 là cửa sổ Wave của ModelSim cho test này: count tăng tới 28 thì almost_full bật (cfg_af = 27, cờ bật khi count ≥ cfg_af + 1), tới 32 thì full bật, push ở chu kỳ kế tiếp khi FIFO đã đầy làm cờ sticky overflow bật, sau đó các lần pop đưa count giảm dần và almost_full tắt khi count về 27."));
add(figure("wave_msim_fifo.png", "Waveform một test FIFO trên ModelSim SE-64 2020.4 (make wave, make wave-view)", 160));
add(H2("3.7 Môi trường SystemVerilog/UVM"));
add(P("Ngoài luồng Python, đồ án xây dựng một môi trường UVM [11] đặt bên cạnh (thư mục uvm/), theo giả định là bổ sung chứ không thay thế luồng cũ. Thuật toán chọn mục tiêu và bandit vẫn viết bằng Python vì cần lưu corpus test và thống kê linh hoạt; phần áp stimulus, kiểm tra và đo coverage nằm trong UVM. Hình 3-3 là kiến trúc. Python ghi lô test ra file văn bản cùng định dạng với testbench ModelSim. Sequence m19_file_seq đọc file và gửi từng chu kỳ thành một transaction. Driver tự tạo clock, reset DUT trước mỗi test và áp word input. Monitor lấy mẫu input và output qua clocking block ngay trước cạnh lên, rồi gửi transaction ra analysis port tới ba thành phần: scoreboard, coverage collector và bộ ghi trace."));
add(figure("uvm.png", "Kiến trúc môi trường UVM và cách thuật toán Python điều khiển", 150));
add(P("Scoreboard của mỗi IP là mô hình tham chiếu chu kỳ viết lại bằng SystemVerilog từ mô hình Python, ghi chu kỳ lệch đầu tiên của từng test. Coverage collector của mỗi IP có các covergroup SystemVerilog (ví dụ cross giữa thao tác và vùng đầy của FIFO, trạng thái và chuyển trạng thái FSM của cache, khung truyền theo tốc độ baud và parity của UART), đồng thời đánh dấu bin theo đúng tên trong coverage plan (164, 66 và 65 bin). Danh sách bin này được trả về Python để thuật toán chọn mục tiêu tiếp, còn trace được ghi lại để dùng cho cơ chế cắt tiền tố. Bin unreachable không được đưa vào covergroup. Ngoài ra có test m19_rand_test dùng sequence ngẫu nhiên có ràng buộc thuần UVM, chạy được mà không cần Python."));
add(P("Một chi tiết cần xử lý là mẫu cuối của mỗi test: harness Verilator gốc lấy mẫu này mà không tạo thêm cạnh clock. Nếu driver tạo thêm một cạnh, ô nhớ không reset (hàng đợi RX của UART) bị ghi khác và trace của các test sau lệch so với luồng gốc. Vì vậy monitor dùng một xung lấy mẫu riêng, trùng cạnh lên của clock ở mọi chu kỳ trừ mẫu cuối."));
add(P("Môi trường UVM đáp ứng ba yêu cầu tối thiểu của đề tài. **(1) Scoreboard:** mỗi IP có scoreboard SystemVerilog so từng chu kỳ với mô hình tham chiếu, ghi chu kỳ lệch đầu tiên của mỗi test. **(2) Coverage cố định trước thí nghiệm:** covergroup và danh sách bin của UVM là bản dịch sang SystemVerilog của coverage plan đã đóng băng trong duts/<ip>/dut.py từ trước các vòng thí nghiệm; khi viết bản SystemVerilog không thêm, bớt hay đổi bin nào, và việc hai bản trùng nhau ở từng test được kiểm tự động (Mục 5.2). Bản SystemVerilog được viết sau các vòng thí nghiệm, nên điều được cam kết là bin không đổi, không phải thời điểm viết mã. **(3) Bộ lỗi cấy giữ lại:** môi trường UVM dùng chính 36 lỗi cấy BUG_1 đến BUG_12 trong RTL, bật bằng macro khi biên dịch; lỗi cấy chỉ dùng để đánh giá, không dùng khi xây dựng hay tinh chỉnh môi trường UVM và thuật toán."));
add(P("Môi trường được biên dịch bằng Verilator 5.054 [7], bản đầu tháng 11/2026, có hỗ trợ UVM và covergroup, với thư viện UVM IEEE 1800.2-2020 bản dành cho Verilator. Bản Verilator 5.020 dùng cho thí nghiệm chính không biên dịch được UVM. Ngày 12/12/2026, môi trường được chạy thêm trên ModelSim SE-64 2020.4 (simulator thương mại), dùng thư viện UVM 1.2 biên dịch sẵn của bản cài; để chạy được cần bốn chỉnh sửa nhỏ, nêu ở Phụ lục D. Chưa thử trên Questa, VCS hay Xcelium. Kết quả kiểm chéo ở Mục 5.2."));
add(H2("3.8 Chứng minh bin unreachable"));
add(P("Mỗi bin nghi là unreachable được viết thành một assertion trong khối ifdef FORMAL của RTL, kèm một số bất biến phụ trợ (ví dụ count ≤ 32) để bước quy nạp hội tụ, và giả thiết bắt đầu từ reset. Luồng chứng minh dùng Yosys 0.33 [8] để chuyển RTL sang SMT-LIB2, sau đó yosys-smtbmc với Z3 chạy BMC và k-induction. Bảng 3-4 cho kết quả."));
add(table("Kết quả chứng minh các bin unreachable",
  ["IP", "Bin", "Tính chất chứng minh", "BMC", "k-induction"],
  [["FIFO", "full_and_empty", "¬(full ∧ empty)", "PASS", "PASS"],
   ["FIFO", "ae_cfg_0", "¬(almost_empty ∧ cfg_ae = 0 ∧ count ≠ 0)", "PASS", "PASS"],
   ["FIFO", "ovf_not_full", "overflow vừa bật ⇒ chu kỳ trước full", "PASS", "PASS"],
   ["Cache", "ready_not_idle", "ready ⇒ state = IDLE", "PASS", "PASS"],
   ["Cache", "memwrite_in_refill", "¬(state = REFILL ∧ mem_we)", "PASS", "PASS"],
   ["UART", "tx_low_idle", "2 chu kỳ liền ở IDLE ⇒ tx_line = 1", "PASS", "PASS"],
   ["UART", "rx_push_full_no_ovr", "khung xong khi FIFO RX đầy, không đọc, không xóa ⇒ ovr", "PASS", "PASS"]],
  [15, 35, 65, 15, 20], { size: 20, alignLeft: [1, 2] }));
add(P("Để kiểm tra công cụ không báo PASS sai, đồ án thay một assertion bằng tính chất sai (count ≤ 2 với FIFO, ¬ready với cache). Solver đều tìm được phản ví dụ. Các bin unreachable được tách khỏi mẫu số khi tính tỉ lệ coverage, và các phương pháp sinh test không được biết trước danh sách này."));

add(H2("3.9 Ba IP mã nguồn mở dùng làm bộ kiểm tra độc lập"));
add(P("Ba IP ở trên do đồ án tự viết, nên người viết RTL cũng là người viết coverage plan và lỗi cấy. Để giảm thiên vị này, đồ án bổ sung ba IP mã nguồn mở do người khác viết, mỗi loại IP mà đề tài yêu cầu một IP, và giữ ba IP tự viết làm bộ đối chứng. RTL gốc được giữ nguyên trong thư mục upstream/ của từng IP. Lỗi cấy được thêm bằng khối ifdef BUG_n, và công cụ strip_bugs.py xác nhận rằng khi bỏ các khối này thì mã trùng từng byte với bản gốc. Bảng 3-5 tóm tắt nguồn gốc."));
add(table("Ba IP mã nguồn mở",
  ["IP", "Nguồn (commit)", "Giấy phép", "Cấu hình trong đồ án", "Bin (unreachable)"],
  [["UART_OSS", "alexforencich/verilog-uart (1b867e5)", "MIT", "uart.v + uart_tx.v + uart_rx.v, AXI-Stream, prescale 1–8, chế độ loopback", "64 (1)"],
   ["FIFO_OSS", "alexforencich/verilog-axis, axis_fifo.v (48ff7a7)", "MIT", "DEPTH 16, FRAME_FIFO, DROP_OVERSIZE_FRAME, DROP_BAD_FRAME, PAUSE", "60 (4)"],
   ["CACHE_OSS", "lowRISC/ibex, ibex_icache.sv (743aa1a)", "Apache-2.0", "icache của lõi Ibex, RAM tag/data và bộ nhớ lệnh do wrapper cung cấp, vùng lỗi bus 0xF000–0xFFFF, không ECC", "45 (2)"]],
  [26, 33, 20, 47, 29], { size: 19, alignLeft: [1, 3] }));
add(P("Thứ tự thực hiện được ghi lại bằng lịch sử git: coverage plan và đồ thị phụ thuộc của mỗi IP được commit **trước** khi đọc thân RTL, chỉ dựa trên README, tài liệu (với Ibex là icache.rst) và danh sách cổng; sau đó mới đọc RTL, cấy 12 lỗi (3 lỗi được gắn nhãn sâu) và viết scoreboard mức giao dịch theo tài liệu. Như vậy coverage plan được chốt trước thí nghiệm nhưng không hoàn toàn độc lập với IP, còn lỗi cấy và scoreboard được viết sau khi đã đọc RTL. Trước khi chạy seed đánh giá, một số lỗi cấy được thay vì là đột biến tương đương (UART BUG_1, FIFO BUG_5 và BUG_8), một số lỗi sâu của FIFO được làm khó hơn, và ngân sách của UART được tăng lên 3 triệu chu kỳ kèm một knob phát định kỳ, dựa trên các seed tinh chỉnh 100–102. Chi tiết nằm trong docs/IP_MA_NGUON_MO.md."));
add(P("Bin unreachable của UART_OSS (overrun và frame error cùng lúc) được chứng minh bằng k-induction như Mục 3.8. Bốn bin của FIFO_OSS (khung vừa tốt vừa lỗi, overflow cùng khung tốt, số từ đã commit vượt độ sâu, khoảng trống giữa khung ở đầu ra) cần bất biến quy nạp phức tạp hơn, nên được chứng minh bằng thuật toán PDR của ABC [8] sau khi Yosys chuyển mạch sang AIGER; việc thay một tính chất bằng tính chất sai cho ra phản ví dụ, xác nhận tính chất không bị chứng minh rỗng. Hai bin của CACHE_OSS (busy thấp khi còn yêu cầu bus, valid rơi khi chưa được nhận) **chưa được chứng minh không giới hạn**. Đồ án đã chuyển RTL gốc của Ibex sang Verilog bằng sv2v 0.0.13 và viết khung chứng minh formal/cache_oss_unreach.sv với môi trường rộng hơn wrapper (mọi input tự do, dữ liệu đọc RAM tag/data và dữ liệu, cờ lỗi của bus tự do, chỉ giữ giao thức bus tối đa 8 yêu cầu chờ; flip-flop không reset được khởi tạo tùy ý), nên tính chất nào đúng ở đây thì cũng đúng với wrapper thật. Kết quả có ba phần. (1) Không có giả thiết gì về lõi, BMC tìm được phản ví dụ 4 chu kỳ cho bin valid rơi: lõi đưa req mà chưa từng branch sau reset. Vì vậy cần giả thiết giao thức \"chu kỳ đầu sau reset luôn có branch_i\", cũng chính là ràng buộc của bộ sinh stimulus (br[0] = 1 ở mỗi test); các toán tử đột biến có thể phá ràng buộc này, nhưng bin không bị chạm ở bất kỳ lần chạy nào. (2) Với giả thiết đó, PDR của ABC (formal/cache_oss.sh, 40 phút mỗi tính chất) không hội tụ, tức là không tìm được bất biến quy nạp. (3) Trong thời gian đó PDR đã loại mọi phản ví dụ dài tới 100 chu kỳ sau reset với bin busy thấp, và tới 11 chu kỳ với bin valid rơi. Như vậy hai bin này vẫn được coi là unreachable dựa trên đặc tả của Ibex, kèm bằng chứng giới hạn độ sâu nêu trên và việc không lần chạy nào chạm chúng."));

// ===== CHƯƠNG 4
state.chapter = 4;
add(H1("4. Thiết kế và thực hiện phần mềm"));
add(H2("4.1 Yêu cầu đặt ra cho phần mềm"));
add(B("Mọi phương pháp dùng chung giao diện propose (sinh một lô test) và update (nhận coverage của lô vừa chạy), chạy trên cùng simulator và cùng ngân sách chu kỳ."));
add(B("Định nghĩa coverage và scoreboard dùng chung cho Verilator, Icarus và testbench ModelSim (bản Python). Môi trường UVM có bản SystemVerilog riêng, được kiểm tự động là cho cùng kết quả với bản Python ở từng test."));
add(B("Kết quả tái lập được theo seed. Seed dùng để tinh chỉnh (từ 100 trở lên) tách khỏi seed đánh giá (2000–2019)."));
add(B("Tốc độ đủ để chạy 3 IP × 14 cấu hình × 20 seed × 600.000 chu kỳ trong thời gian ngắn."));
add(H2("4.2 Kiến trúc tổng quát"));
add(P("Hình 4-1 là kiến trúc của khung kiểm chứng. Một test là một mảng số 32 bit, mỗi phần tử là giá trị các chân input trong một chu kỳ. Với Verilator [7], một harness C++ chung đọc lô test ở dạng nhị phân, reset DUT trước mỗi test và ghi trace. Giống kiến trúc fuzz server của RFUZZ và DirectFuzz, mỗi IP được biên dịch thành một tiến trình C++ chạy thường trú: Python gửi lô stimulus qua pipe (stdin), tiến trình reset nhanh DUT giữa các test và trả trace qua stdout, nên không phải khởi động lại simulator ở mỗi lô. So với cách cũ (mỗi lô một tiến trình, trao đổi qua file), phần thời gian mô phỏng giảm, rõ nhất ở các lần chạy có nhiều lô ngắn (theo số đo trong results, khoảng 2 lần với CRT trên FIFO, ít hơn trên cache và UART). Python tính coverage và chạy scoreboard trên trace, rồi đưa thông tin phản hồi về cho phương pháp sinh test."));
add(figure("arch.png", "Kiến trúc khung kiểm chứng", 150));
add(H2("4.3 Lưu đồ giải thuật tổng quát"));
add(P("Mọi phương pháp chạy theo cùng một vòng lặp (Hình 4-2). Mỗi vòng sinh một lô 20 test, mô phỏng lô test, tính coverage và các bin mới, rồi cập nhật thống kê. Vòng lặp dừng khi hết ngân sách B = 600.000 chu kỳ hoặc khi đã phủ hết bin reachable. Sau đó toàn bộ tập test đã sinh được chạy lại theo đúng thứ tự trên 12 bản lỗi cấy để đo số chu kỳ cần để phát hiện từng lỗi."));
add(figure("loop.png", "Lưu đồ vòng lặp sinh test và đánh giá", 75));
add(H2("4.4 Các phương pháp đối chứng"));
add(table("Các phương pháp đối chứng",
  ["Phương pháp", "Mô tả"],
  [["CRT", "constrained-random với bộ knob mặc định cố định, không dùng phản hồi"],
   ["CRT knob ngẫu nhiên", "constrained-random không dùng phản hồi, nhưng mỗi test rút ngẫu nhiên đều một mức cho từng knob trong cùng bảng knob mà các phương pháp có mục tiêu dùng (Phụ lục C); tương ứng với một regression CRT gồm nhiều biến thể ràng buộc. Bổ sung sau khi chấm thử báo cáo, không có tham số để tinh chỉnh"],
   ["Uniform v3 (baseline chính)", "giống hệt phương pháp đề xuất bản v3 (cùng bốn toán tử, thống kê knob, bin nguồn, cắt tiền tố) nhưng chọn mục tiêu ngẫu nhiên đều trong các bin chưa phủ và chọn toán tử đều. Đây là baseline \"chọn mục tiêu đều\" công bằng nhất mà đề tài yêu cầu, nên được dùng làm so sánh chính"],
   ["Uniform bản v2", "mỗi test chọn ngẫu nhiên đều một bin biên (mọi tiền điều kiện đã phủ) còn thiếu làm mục tiêu, chọn toán tử đều; dùng chung bộ toán tử, thống kê knob và cơ chế tiền tố với phương pháp đề xuất. Baseline này được giữ nguyên từ vòng v2: nó chỉ nhắm bin biên và lấy bin nguồn là tổ tiên trên đồ thị, trong khi phương pháp đề xuất bản v3 đã bỏ hai điểm đó. Vì vậy Uniform khác bản v3 ở bốn điểm (cách chọn mục tiêu, bandit toán tử, lọc bin biên, bin nguồn); cấu hình chỉ khác bản v3 ở cách chọn mục tiêu là biến thể \"Bỏ độ khó\" ở Bảng 4-2. Giữ lại để đối chiếu với các vòng trước, không dùng làm so sánh chính"],
   ["RFUZZ (rút gọn)", "chuyển thể [1]: corpus các test tăng coverage, khởi tạo bằng 20 test CRT; seed được duyệt theo hàng đợi FIFO, mỗi seed nhận năng lượng bằng nhau (20 đột biến), test mới tăng coverage vào cuối hàng; đột biến mức bit và mức khối chu kỳ (lật bit, ghi đè khối bằng giá trị ngẫu nhiên, nhân bản khối, xóa khối, ghép hai test)"],
   ["DirectFuzz (rút gọn)", "chuyển thể [2]: như RFUZZ nhưng dùng hàng đợi ưu tiên: trong mỗi lượt duyệt, seed gần các bin chưa phủ hơn (khoảng cách trên đồ thị phụ thuộc, thay cho khoảng cách module d_il vì IP tự viết ít module con) được chọn trước; năng lượng từ 1 đến 40 đột biến theo khoảng cách với lịch annealing; nếu 10 lượt lập lịch liên tiếp không tăng coverage thì chuyển sang chọn seed ngẫu nhiên, năng lượng đều, cho tới khi coverage tăng lại"]],
  [25, 120], { alignLeft: [0, 1] }));
add(P("Hai bản tái hiện RFUZZ và DirectFuzz là **bản rút gọn**, khác bản gốc ở nhiều điểm, nên kết quả của chúng không đại diện cho công cụ gốc và chỉ cho biết đột biến mức bit hoạt động thế nào trên giao diện IP của đồ án. Thứ nhất, chúng dùng functional coverage làm phản hồi thay cho mux toggle, để mọi phương pháp được so trên cùng thước đo. Thứ hai, chúng không dùng mã nguồn gốc của RFUZZ (chèn điểm đo trên FIRRTL, fuzzer viết bằng Rust) và không tăng tốc bằng FPGA. Thứ ba, chúng chỉ có giai đoạn đột biến ngẫu nhiên với năm toán tử nêu trên, không có giai đoạn đột biến tất định kiểu AFL (lật lần lượt từng bit, cộng trừ số học, giá trị đặc biệt). Thứ tư, bản DirectFuzz thay đồ thị kết nối instance bằng đồ thị phụ thuộc giữa các bin; hàng đợi ưu tiên và cơ chế chuyển sang ngẫu nhiên sau 10 lượt không tiến triển được cài theo mô tả của bài báo chứ không theo mã gốc."));
add(H2("4.5 Phương pháp đề xuất"));
add(H3("4.5.1 Đồ thị phụ thuộc giữa các bin"));
add(P("Khi viết coverage plan, kỹ sư khai báo thêm tiền điều kiện trạng thái cho mỗi bin: những bin phải đạt trước thì mới có thể đạt bin này. Ví dụ, muốn có op_pushpop@full thì phải có cnt_32 trước. Các quan hệ này tạo thành đồ thị phụ thuộc (Hình 4-3). Một bin được gọi là **bin biên** nếu chưa phủ nhưng mọi tiền điều kiện của nó đã phủ. Gọi H(b) là tập hậu duệ bắc cầu của b trong đồ thị, và d(b) là **độ sâu** của b: số bước từ b tới tổ tiên đã phủ gần nhất (d(b) = 0 với bin biên)."));
add(figure("deps.png", "Một phần đồ thị phụ thuộc của FIFO", 150));
add(H3("4.5.2 Chọn mục tiêu theo độ khó và giá trị mở khóa"));
add(P("Với mỗi bin b, gọi n_b là số lần một test nhắm vào b đã đạt đủ tiền điều kiện của b mà vẫn không chạm b. n_b là bằng chứng về độ khó của b khi đã ở đúng trạng thái. Xác suất đạt p_b được ước lượng bằng hậu nghiệm Beta, và mục tiêu được chọn bằng Thompson sampling:"));
add(EQ("p̃_b ~ Beta(1, 1 + n_b),     điểm(b) = p̃_b × (1 + |H(b) ∩ U|) × 0,5^d(b),     b* = argmax_{b ∈ U} điểm(b)"));
add(P("Trong đó U là tập bin chưa phủ. Như vậy điểm độ khó của bin gồm hai phần như đề xuất của đề tài: lịch sử chạm gần (near-miss, n_b) và độ sâu trên đồ thị phụ thuộc (d(b)). Ở bản trước (v2), mục tiêu chỉ được chọn trong tập bin biên, tương đương phạt độ sâu tuyệt đối; thí nghiệm ablation của bản đó cho thấy việc lọc cứng này làm chậm FIFO và UART, nên bản hiện tại (v3) thay bằng phạt mềm 0,5^d(b) để bin sâu vẫn có cơ hội được nhắm khi knob có thể đưa thẳng tới nó. Thừa số thứ hai ưu tiên các bin \"cửa ngõ\" mở khóa được nhiều bin khác. Các bin thử nhiều lần mà vẫn trượt, bao gồm cả bin unreachable chưa biết, sẽ tự giảm ưu tiên. Chỉ những lần đã đạt tiền điều kiện mới được tính vào n_b, nên bin không bị phạt chỉ vì test không đi tới đúng trạng thái."));
add(H3("4.5.3 Tái dùng tiền tố theo trạng thái"));
add(P("Phương pháp lưu tối đa 8 test đã chạm mỗi bin, kèm trace của test đó. Để nhắm b∗, phương pháp lấy một test đã chạm chính b∗ nếu có, nếu chưa thì lấy test đã chạm một bin nguồn a (ở bản v3, a là bin hiếm nhất đã phủ; ở bản v2, a là một tổ tiên của b∗ trên đồ thị), rồi cắt test đúng tại chu kỳ đầu tiên chạm a. Chu kỳ này được tìm bằng tìm kiếm nhị phân trên trace sẵn có. Vì DUT là tất định và nhân quả, coverage của tiền tố [0, t) bằng coverage tính trên t chu kỳ đầu của trace, nên không cần mô phỏng lại. Với test dài 2.000 chu kỳ, chỉ cần khoảng 11 lần tính coverage. Phần sau điểm cắt được sinh mới, nhờ đó DUT bắt đầu khám phá từ trạng thái vừa chạm bin nguồn. Lưu ý rằng ở bản v3 bin nguồn là bin hiếm nhất đã phủ, không nhất thiết là tiền điều kiện của b∗; chỉ ở bản v2 điểm cắt mới đúng là trạng thái tiền điều kiện. Hệ quả của lựa chọn này chỉ được nhận ra khi phân tích sau vòng xác nhận (Mục 5.10): mục tiêu b∗ luôn là bin chưa phủ, nên chưa có test nào chạm nó và chưa có thống kê knob của nó; vì vậy ở bản v3 cả knob của knobopt lẫn tiền tố của mut_havoc, mut_suffix đều lấy từ bin hiếm nhất đã phủ, **không phụ thuộc b∗**. Ở bản v3, việc chọn mục tiêu không làm thay đổi nội dung test được sinh."));
add(H3("4.5.4 Bộ toán tử và bandit phân bổ ngân sách"));
add(P("Phương pháp có bốn toán tử sinh test. **randknob** sinh test từ một bộ knob ngẫu nhiên. **knobopt** chọn từng knob theo Thompson sampling trên thống kê \"mức knob đã chạm bin\" của b∗, hoặc của bin nguồn a nếu b∗ chưa có dữ liệu. Tách trường điều khiển khỏi dữ liệu theo tinh thần sinh có văn phạm của [3]: knob chỉ điều chỉnh xác suất và tham số của các trường điều khiển (ví dụ tỉ lệ push/pop, ngưỡng cấu hình, độ dài chờ ack), còn dữ liệu sinh ngẫu nhiên, nên test luôn là chuỗi giao dịch hợp lệ. **mut_havoc** đột biến các trường input chỉ ở phần sau điểm cắt. **mut_suffix** ghép tiền tố tới bin nguồn với hậu tố sinh theo knob của knobopt. Toán tử được chọn bằng bandit Thompson với thưởng bằng 1 nếu test tạo bin mới. Bộ đếm được chiết khấu với γ = 0,98 sau mỗi lô, vì toán tử hiệu quả ở đầu quá trình chưa chắc còn hiệu quả ở phần đuôi. Hình 4-4 là lưu đồ chi tiết."));
add(H3("4.5.5 Hai biến thể của bandit"));
add(P("Ngoài Thompson sampling, đồ án cài hai biến thể được định nghĩa trước khi chạy seed đánh giá. **UCB1** thay Thompson sampling ở cả hai tầng: chọn mục tiêu theo chỉ số 1/(2 + n_b) + √(2 ln N / (1 + t_b)) nhân giá trị mở khóa và phạt độ sâu (N là số lần chọn, t_b số lần đã nhắm b), và chọn toán tử theo UCB1 trên tỉ lệ thành công có chiết khấu. **Thưởng near-miss** giữ Thompson sampling nhưng dùng hàm thưởng có định hình cho bandit toán tử: thưởng 1 khi test phủ bin mới, thưởng η × (tỉ lệ tiền điều kiện của b∗ mà test đạt được) với η = 0,3 khi test chưa phủ bin mới nhưng đưa DUT tới gần trạng thái tiền điều kiện; thưởng phân số được cộng vào bộ đếm Beta (α += r, β += 1 − r)."));
add(figure("prop.png", "Lưu đồ chi tiết của phương pháp đề xuất cho một test", 140));
add(H2("4.6 Thí nghiệm loại bỏ thành phần (ablation)"));
add(table("Các biến thể ablation",
  ["Biến thể", "Thay đổi so với phương pháp đề xuất"],
  [["Bỏ độ khó", "chọn mục tiêu đều trong mọi bin chưa phủ (không độ khó, không phạt độ sâu, không giá trị mở khóa; giữ bandit toán tử và tiền tố)"],
   ["Bỏ đồ thị phụ thuộc", "giữ độ khó near-miss và bandit, bỏ phạt độ sâu và giá trị mở khóa; n_b đếm mọi lần nhắm trượt, không kiểm tra tiền điều kiện"],
   ["Bỏ bandit", "chọn mục tiêu tham lam theo trung bình hậu nghiệm thay cho lấy mẫu, chọn đều giữa bốn toán tử"],
   ["Bỏ cắt tiền tố", "điểm cắt ngẫu nhiên trong khoảng 50–100% độ dài test thay vì đúng tại chu kỳ chạm bin nguồn"],
   ["Đề xuất bản v2", "bản trước: chỉ nhắm bin biên, suy knob và chọn seed từ tổ tiên trên đồ thị (để so sánh với bản v3)"]],
  [35, 110], { alignLeft: [0, 1] }));

// ===== CHƯƠNG 5
state.chapter = 5;
add(H1("5. Kết quả thực hiện"));
add(H2("5.1 Môi trường và cách thức thí nghiệm"));
add(table("Môi trường và thiết lập thí nghiệm",
  ["Mục", "Giá trị"],
  [["Simulator chính", "Verilator 5.020 (biên dịch -O3), harness C++ chung"],
   ["Simulator kiểm chéo", "Icarus Verilog 12.0 và ModelSim SE-64 2020.4, testbench tb/ (kiểm chéo trace từng bit)"],
   ["Môi trường UVM", "Verilator 5.054 + UVM 1800.2-2020 (bản cho Verilator), +define+UVM_NO_DPI (đã chạy); ModelSim SE-64 2020.4 + UVM 1.2 biên dịch sẵn (đã chạy, Bảng 5-2 và Phụ lục D); Questa, VCS (chưa chạy: không có bản quyền)"],
   ["Formal", "Yosys 0.33, yosys-smtbmc, Z3 (gói z3-solver của pip) cho BMC và k-induction; ABC cho PDR; sv2v 0.0.13 cho icache Ibex"],
   ["Phần mềm", "Python 3.13, NumPy 2.5, SciPy 1.18, Matplotlib"],
   ["Ngân sách", "600.000 chu kỳ mô phỏng mỗi lần chạy (3.000.000 với UART_OSS), lô 20 test"],
   ["Seed", "tinh chỉnh: 100–119 (IP tự viết), 100–102 (IP mở); đánh giá sơ bộ đã xem: 0–9 (v1), 1000–1019 (v2); đánh giá: 2000–2019 (IP tự viết), 3000–3019 (IP mở); kiểm định xác nhận: 5000–5049 (cả 6 IP, chốt trước); thí nghiệm cơ chế: 6000–6019 (chốt trước, Mục 5.10)"],
   ["Phương pháp", "14 cấu hình: 6 đối chứng (CRT, CRT knob ngẫu nhiên, Uniform v2, Uniform v3, RFUZZ rút gọn, DirectFuzz rút gọn), đề xuất, 2 biến thể bandit, 4 ablation, bản v2"],
   ["Chỉ số", "số seed đạt 100%; chu kỳ tới 95% và 100% bin reachable (trung vị); bin còn thiếu; lỗi cấy phát hiện; thời gian chạy"]],
  [35, 110], { alignLeft: [0, 1] }));
add(P("Thí nghiệm được tiến hành theo các bước sau. Đầu tiên, xác nhận bản RTL đúng qua được scoreboard. Tiếp theo, chứng minh các bin unreachable. Sau đó, phương pháp được tinh chỉnh trên các seed từ 100 trở lên. Cuối cùng, cấu hình được cố định và chạy đánh giá trên 20 seed 2000–2019 chưa từng dùng. Các bước này tránh việc phương pháp khớp riêng với seed đánh giá."));
add(P("Ngân sách được kiểm sau mỗi lô 20 test, nên lô cuối có thể vượt mốc 600.000 chu kỳ. Một số ít lần chạy đạt 100% trong chính lô cuối này (6 trong 840 lần của thí nghiệm chính, 8 trong 1.800 lần của vòng xác nhận, đều không phải của phương pháp đề xuất) và vẫn được tính là đạt. Tính lại với mốc cắt đúng ngân sách thì kết luận của các phép so sánh với Uniform v2, Uniform v3 và CRT knob ngẫu nhiên không đổi."));
add(P("Cần lưu ý một điểm về quy trình. Trước vòng đánh giá cuối, đồ án đã chạy một vòng đánh giá sơ bộ trên 10 seed 0–9 với phiên bản đầu của khung thí nghiệm (kết quả lưu ở results/v1). Ở vòng đó phương pháp đề xuất chưa hơn Uniform trên FIFO và cache. Phương pháp sau đó được chỉnh tiếp trên seed tinh chỉnh rồi mới đánh giá lại trên seed 1000–1019. Vì vậy 20 seed đánh giá là mới, nhưng ba IP, coverage plan và bộ lỗi cấy thì đã được dùng ở vòng sơ bộ, nên vẫn có nguy cơ phương pháp được chỉnh cho hợp với chính ba IP này."));
add(P("Vòng thứ hai (bản v2) được đánh giá trên seed 1000–1019 (lưu ở results/v2_seed1000). Kết quả vòng này cho thấy biến thể bỏ đồ thị phụ thuộc tốt hơn bản v2 trên FIFO và UART. Dựa trên kết quả đó, phương pháp được thiết kế lại thành bản v3 (phạt độ sâu mềm thay cho lọc bin biên, học ràng buộc từ bin hiếm nhất đã phủ), đồng thời thêm hai biến thể UCB1 và thưởng near-miss. Cấu hình v3 và hai biến thể được chốt chỉ dựa trên 12 seed tinh chỉnh 100–111 (core/tune_v3.py), trước khi chạy seed 2000–2019. Vì vậy seed 1000–1019 cũng đã thành seed \"đã xem\", và sau ba vòng, bộ lỗi cấy không còn là bộ giữ kín theo nghĩa chặt: người thực hiện đã thấy kết quả phát hiện lỗi của các vòng trước, dù không dùng nó để chọn cấu hình. Kết quả dưới đây là của vòng 2000–2019."));
add(H2("5.2 Kiểm tra khung kiểm chứng"));
add(B("Bản RTL đúng của ba IP không có sai lệch nào với mô hình tham chiếu trên các lô test kiểm tra."));
add(B("Trace của Icarus và của ModelSim SE-64 2020.4 (testbench tb/) trùng khớp từng bit với Verilator trên ba IP, cả bản đúng lẫn 36 bản lỗi cấy."));
add(B("Môi trường UVM, với 30 test mỗi IP (nửa knob mặc định, nửa knob ngẫu nhiên) trên bản đúng và 36 bản lỗi cấy: trace do monitor UVM ghi trùng khớp từng bit với harness Verilator; scoreboard SystemVerilog báo đúng cùng chu kỳ lỗi như scoreboard Python; danh sách bin của coverage collector SystemVerilog trùng với coverage Python ở từng test (uvm/crosscheck_uvm.py, log ở results/uvm). Bộ 30 test này kích hoạt 29 trong 36 lỗi cấy; ở 7 lỗi còn lại, hai scoreboard cùng báo không có lỗi."));
add(B("Phương pháp đề xuất điều khiển môi trường UVM, dùng coverage do UVM trả về (seed 2000, ngân sách 600.000 chu kỳ): cả ba IP đạt 100% bin reachable, và đường coverage trùng hệt khi chạy cùng seed trên luồng gốc. Luồng UVM chậm hơn khoảng 15 đến 70 lần do mỗi lô test là một lần khởi động UVM, nên thí nghiệm 20 seed được chạy trên luồng gốc."));
add(B("Bảy bin unreachable được chứng minh bằng k-induction (Bảng 3-4)."));
add(B("Với ba IP mã nguồn mở: bản RTL gốc qua được scoreboard trên các lô kiểm tra; strip_bugs.py xác nhận RTL dùng trong thí nghiệm trùng từng byte với bản gốc khi tắt lỗi; 5 bin unreachable được chứng minh (1 bằng k-induction, 4 bằng PDR), 2 bin của cache chỉ có kết quả giới hạn độ sâu (Mục 3.9). Môi trường UVM có thêm FIFO_OSS; với 30 test trên bản đúng và 12 bản lỗi, trace, kết quả scoreboard và danh sách bin của UVM trùng với luồng Python (results/uvm/crosscheck_uvm_fifo_oss.log); phương pháp đề xuất điều khiển UVM (seed 3000) đạt 100% bin reachable tại 6.400 chu kỳ, đường coverage trùng hệt luồng gốc."));
add(P("Bảng 5-2 tóm tắt các lần kiểm chéo môi trường trên simulator khác. Chi tiết từng lần chạy trên ModelSim (lệnh, các chỉnh sửa cần thiết để chạy được, thời gian) ở Phụ lục D."));
add(table("Tóm tắt kiểm chéo môi trường giữa các simulator",
  ["Kiểm tra", "Simulator", "Phạm vi", "Kết quả"],
  [["Trace testbench SV so với Verilator", "Icarus Verilog 12; ModelSim SE-64 2020.4", "3 IP, bản đúng + 36 lỗi cấy", "trùng từng bit"],
   ["Testbench tb/ (make wave)", "ModelSim SE-64 2020.4", "1 test FIFO, 400 chu kỳ", "scoreboard PASS; waveform Hình 3-2"],
   ["UVM: trace, scoreboard, bin", "Verilator 5.054", "30 test × 3 IP × 13 biến thể; FIFO_OSS", "trùng luồng Python"],
   ["UVM: trace, scoreboard, bin, % covergroup", "ModelSim SE-64 2020.4", "50 test × 3 IP (bản đúng); 30 test × 39 biến thể", "trùng luồng Python, Verilator"],
   ["Đóng coverage qua UVM (Đề xuất, seed 2000)", "Verilator 5.054; ModelSim", "3 IP", "100% bin reachable, đường coverage trùng luồng gốc"],
   ["6 phương pháp × 20 seed qua UVM", "Verilator 5.054; ModelSim", "3 IP tự viết, 360 lần chạy mỗi simulator", "trùng luồng gốc 360/360 và trùng số liệu Mục 5.3 360/360"],
   ["Uniform v3 (baseline chính) × 20 seed qua UVM", "ModelSim SE-64 2020.4", "3 IP tự viết, 60 lần chạy", "trùng luồng gốc 60/60 và trùng số liệu Mục 5.3 60/60"]],
  [42, 30, 45, 45], { size: 18, alignLeft: [0, 2, 3] }));
add(H2("5.3 Kết quả đóng coverage"));
add(P("Bảng 5-3 đến Bảng 5-5 tổng hợp kết quả của từng IP trên 20 seed đánh giá. Ô \"–\" nghĩa là trung vị không đạt được trong ngân sách, tức là quá nửa số seed không chạm ngưỡng đó."));
for (const ip of ["fifo", "cache", "uart"]) {
  const d = data[ip];
  add(table(`Kết quả trên ${ip.toUpperCase()} (${d.reach} bin reachable, ${d.unreach.length} bin unreachable)`,
    ["Phương pháp", "Đạt 100% (seed)", "Chu kỳ tới 95%", "Chu kỳ tới 100%", "Bin còn thiếu (TB)", "Lỗi bắt được (/12)", `Lỗi sâu (/${d.deep.length})`],
    d.rows.map((r) => [r.m === "Proposed" ? "**Đề xuất**" : NAME[r.m], `${r.n100}/${r.n}`, r.t95, r.t100, vn(r.miss.toFixed(1)), vn(r.bugs.toFixed(1)), vn(r.deep.toFixed(1))]),
    [34, 18, 18, 18, 18, 18, 18], { size: 20, alignLeft: [0], keep: true }));
}
add(P("Hình 5-1 là đường coverage theo số chu kỳ của các phương pháp chính, lấy trung vị và khoảng tứ phân vị trên 20 seed. Hình 5-2 so sánh số seed đạt 100% của tất cả các phương pháp."));
add(figure("coverage_curves.png", "Đường đóng coverage theo số chu kỳ mô phỏng (trung vị và khoảng tứ phân vị, 20 seed)", 160));
add(figure("seeds100.png", "Số seed đạt 100% coverage reachable trong ngân sách 600.000 chu kỳ", 160));
add(P("**Nhận xét.** Trong ngân sách 600.000 chu kỳ, CRT với bộ knob cố định, RFUZZ rút gọn và DirectFuzz rút gọn không đóng được coverage ở seed nào trên cả ba IP. Đường coverage của ba phương pháp này đi ngang ở 82–95%. Với CRT, nguyên nhân là bộ knob cố định gần như không bao giờ tạo được tổ hợp hiếm, ví dụ mức đầy cao kèm ngưỡng cao. Với RFUZZ và DirectFuzz, đột biến mức bit phá cấu trúc giao dịch. Chẳng hạn, toán tử ghi đè khối bằng giá trị ngẫu nhiên làm bit flush của FIFO bật ở khoảng một nửa số chu kỳ trong khối đó, nên FIFO bị xóa liên tục và khó giữ được mức đầy cao. Kết quả này phù hợp với nhận định của [3], nhưng chỉ nói về bản tái hiện mức bit trong đồ án (xem các điểm khác bản gốc ở Mục 4.4), không phải đánh giá công cụ gốc. Hàng đợi ưu tiên và cơ chế chuyển sang ngẫu nhiên sau 10 lượt giúp DirectFuzz phủ thêm khoảng 2,5 bin so với RFUZZ trên FIFO, nhưng không đủ để vượt CRT. Các phương pháp có chọn mục tiêu và sinh có cấu trúc (Uniform v2, Đề xuất và các ablation) đều đóng được coverage ở phần lớn seed."));
add(P(`Kết luận \"CRT không đóng được coverage\" chỉ đúng với CRT dùng một bộ knob cố định. Baseline **CRT knob ngẫu nhiên**, được thêm sau khi chấm thử báo cáo, chỉ khác CRT ở chỗ mỗi test rút một bộ knob ngẫu nhiên từ cùng bảng knob mà các phương pháp có mục tiêu dùng. Không có phản hồi coverage, baseline này vẫn đóng được coverage ở ${row("fifo","CRT-RandKnob").n100}/20 seed trên FIFO, ${row("cache","CRT-RandKnob").n100}/20 trên cache và ${row("uart","CRT-RandKnob").n100}/20 trên UART; trên UART, trung vị thời gian đạt 100% của nó (${row("uart","CRT-RandKnob").t100}) còn ngắn hơn phương pháp đề xuất (${row("uart","Proposed").t100}). Như vậy phần lớn khoảng cách giữa CRT knob cố định và các phương pháp có mục tiêu đến từ việc **đa dạng hóa ràng buộc**, tức là chính bảng knob do người viết bộ sinh thiết kế, chứ không phải từ phản hồi coverage. Phần đóng góp thật của phản hồi coverage là khoảng cách giữa CRT knob ngẫu nhiên và phương pháp đề xuất, được kiểm định ở Mục 5.4 và Mục 5.9.`));
add(P(`So với Uniform bản v2, phương pháp đề xuất có số seed đạt 100% bằng hoặc nhiều hơn trên cả ba IP (FIFO ${row("fifo","Proposed").n100} so với ${row("fifo","Uniform").n100}, cache ${row("cache","Proposed").n100} so với ${row("cache","Uniform").n100}, UART ${row("uart","Proposed").n100} so với ${row("uart","Uniform").n100}). Trung vị thời gian đạt 100% cũng ngắn hơn: trên FIFO là ${row("fifo","Proposed").t100} chu kỳ trong khi Uniform v2 không đạt trung vị; trên cache là ${row("cache","Proposed").t100} so với ${row("cache","Uniform").t100}; trên UART là ${row("uart","Proposed").t100} so với ${row("uart","Uniform").t100}. Trên cache và UART mức chênh nhỏ, nên cần xem cùng kiểm định ở Mục 5.4. So sánh với Uniform v3 (baseline chính) và CRT knob ngẫu nhiên quan trọng hơn so sánh này, vì Uniform bản v2 khác phương pháp đề xuất ở nhiều điểm (Mục 4.4).`));
add(H2("5.4 Kiểm định thống kê"));
const stRows = [];
for (const ip of ["fifo", "cache", "uart"]) for (const s of data[ip].stats)
  stRows.push([ip.toUpperCase(), NAME[s.m], fmtP(s.p), vn(s.a12.toFixed(2)), s.p < 0.05 ? (s.a12 >= 0.5 ? "Đề xuất tốt hơn" : "Đề xuất kém hơn") : "chưa có ý nghĩa"]);
add(table("Kiểm định Mann-Whitney U và A12 cho thời gian đạt 100% (Đề xuất so với từng phương pháp)",
  ["IP", "So với", "p-value", "A12", "Kết luận (α = 0,05)"], stRows, [15, 40, 25, 15, 35], { size: 20 }));
add(P(`Phương pháp đề xuất tốt hơn có ý nghĩa thống kê so với CRT knob cố định, RFUZZ rút gọn và DirectFuzz rút gọn trên cả ba IP (p < 10⁻⁶, A12 từ 0,93 đến 1,00, hiệu ứng lớn). So với CRT knob ngẫu nhiên, kết quả phụ thuộc IP: cache ${crk("cache")}; FIFO ${crk("fifo")}; UART ${crk("uart")}. A12 dưới 0,5 trên UART nghĩa là CRT knob ngẫu nhiên thường nhanh hơn phương pháp đề xuất trên IP này.`));
add(P("So với Uniform bản v2, khác biệt có ý nghĩa trên FIFO (p = " + fmtP(stat("fifo","Uniform").p) + ", A12 = " + vn(stat("fifo","Uniform").a12.toFixed(2)) + "). Trên cache (p = " + fmtP(stat("cache","Uniform").p) + ", A12 = " + vn(stat("cache","Uniform").a12.toFixed(2)) + ") và UART (p = " + fmtP(stat("uart","Uniform").p) + ", A12 = " + vn(stat("uart","Uniform").a12.toFixed(2)) + "), phương pháp đề xuất có trung vị tốt hơn nhưng với 20 seed chưa đủ bằng chứng để kết luận. Khác với vòng v2, không còn biến thể ablation nào tốt hơn có ý nghĩa so với phương pháp đề xuất."));
add(P("Bảng 5-6 gồm " + stRows.length + " phép so sánh (33 phép đăng ký trước, 3 phép với Uniform v3 và 3 phép với CRT knob ngẫu nhiên bổ sung sau) và các p-value chưa được hiệu chỉnh cho so sánh bội. Nếu chỉ xét ba phép so sánh với Uniform v2 và hiệu chỉnh theo Holm, khác biệt trên FIFO vẫn có ý nghĩa (p hiệu chỉnh = " + fmtP(data.fifo.holm_uniform) + "). Nếu hiệu chỉnh Bonferroni trên cả " + stRows.length + " phép so sánh (ngưỡng " + vn((0.05/stRows.length).toFixed(5)) + ") thì chỉ các so sánh với CRT, RFUZZ và DirectFuzz còn có ý nghĩa; so sánh với Uniform v2 trên FIFO (p = " + vn(stat("fifo","Uniform").p.toFixed(5)) + ") nằm ngay trên ngưỡng (nếu chỉ tính 33 phép đăng ký trước thì vừa qua ngưỡng " + vn((0.05/33).toFixed(5)) + "), nên không nên coi là bằng chứng mạnh."));
add(P("Cần đọc so sánh với Uniform v2 một cách thận trọng, vì Uniform v2 khác bản v3 ở bốn điểm chứ không chỉ ở cách chọn mục tiêu (Mục 4.4). Biến thể \"Bỏ độ khó\", tức là chọn mục tiêu đều trên đúng bộ máy của bản v3, cũng hơn Uniform v2 trên FIFO và còn rõ hơn (p = " + fmtP(data.fifo.extra.noDiff_vs_Uniform.p) + ", A12 = " + vn(data.fifo.extra.noDiff_vs_Uniform.a12.toFixed(2)) + "), trong khi bản v2 (cùng bộ máy với Uniform v2) chưa hơn Uniform v2 có ý nghĩa trên FIFO ở bộ seed này (p = " + fmtP(data.fifo.extra.v2_vs_Uniform.p) + "). Như vậy khác biệt với Uniform v2 trên FIFO không đến từ việc chọn mục tiêu theo độ khó."));
add(P("Để có một so sánh sạch, đồ án bổ sung baseline **Uniform trên bộ máy v3**: giống hệt bản v3 (cùng toán tử, bin nguồn, cắt tiền tố, không lọc bin biên) nhưng chọn mục tiêu đều và chọn toán tử đều. Baseline này được thêm **sau khi đã xem kết quả seed 2000–2019**, theo góp ý rà soát, nên kết quả của nó trên bộ seed này chỉ là phân tích bổ sung; so sánh chính thức với Uniform v3 là kiểm định xác nhận 50 seed ở Mục 5.9, được chốt trước khi chạy. So với baseline này, bản v3 tốt hơn có ý nghĩa trên FIFO (" + cmpU("fifo") + ") và UART (" + cmpU("uart") + "), chưa có ý nghĩa trên cache (" + cmpU("cache") + "). Kết hợp với việc biến thể \"Bỏ độ khó\" (chọn mục tiêu đều nhưng giữ bandit toán tử) ngang bản v3 trên cả ba IP, có thể kết luận phần chênh lệch này đến từ bandit chọn toán tử, còn chọn mục tiêu theo độ khó chưa cho thấy đóng góp đo được."));
add(H2("5.5 Phát hiện lỗi cấy"));
const det = [];
for (const ip of ["fifo", "cache", "uart"]) for (const b of data[ip].deep)
  det.push([ip.toUpperCase(), `${b.replace("BUG_", "#")}: ${data[ip].bug_class[b].replace(" (sâu)", "")}`, ...["CRT", "CRT-RandKnob", "RFUZZ", "DirectFuzz", "Uniform-v3", "Proposed"].map((m) => `${data[ip].det[m][b]}/20`)]);
add(table("Số seed phát hiện từng lỗi sâu (20 seed đánh giá)", ["IP", "Lỗi", "CRT", "CRT knob NN", "RFUZZ", "DirectFuzz", "Uniform v3", "Đề xuất"], det, [17, 36, 12, 14, 16, 22, 15, 14], { size: 18, alignLeft: [1], keep: true }));
add(P("Các lỗi thông thường được mọi phương pháp phát hiện sớm. Lỗi sâu tách các phương pháp rõ hơn. Trên FIFO và cache, CRT, RFUZZ và DirectFuzz chỉ bắt được khoảng 1/3 đến 2/5 số lỗi sâu, vì các lỗi này nằm đúng ở vùng coverage mà các phương pháp đó không với tới (ví dụ push+pop 8 chu kỳ liên tiếp khi đầy, flush khi mọi line dirty, chờ ack ≥ 8 chu kỳ). Trên UART, CRT bắt được khoảng 2/3 vì lưu lượng ngẫu nhiên thường xuyên tạo khung lỗi; lỗi đổi cấu hình trong cửa sổ start bit thì CRT không bắt được ở seed nào, RFUZZ và DirectFuzz chỉ bắt ở " + data.uart.det.RFUZZ.BUG_11 + " và " + data.uart.det.DirectFuzz.BUG_11 + " trên 20 seed, CRT knob ngẫu nhiên bắt ở " + data.uart.det["CRT-RandKnob"].BUG_11 + " seed. Uniform v3 và Đề xuất bắt gần đủ, và số lỗi phát hiện của hai phương pháp gần như bằng nhau. CRT knob ngẫu nhiên cũng bắt được phần lớn lỗi sâu (trung bình " + vn(row("fifo","CRT-RandKnob").deep.toFixed(1)) + ", " + vn(row("cache","CRT-RandKnob").deep.toFixed(1)) + " và " + vn(row("uart","CRT-RandKnob").deep.toFixed(1)) + " trên 3 lỗi sâu của FIFO, cache, UART), nên ưu thế về phát hiện lỗi của phương pháp đề xuất so với một CRT hợp lý là nhỏ. Riêng lỗi watchdog ack của cache, Đề xuất bắt ở " + data.cache.det.Proposed.BUG_9 + "/20 seed so với " + data.cache.det["Uniform-v3"].BUG_9 + "/20 của Uniform v3 và " + data.cache.det["CRT-RandKnob"].BUG_9 + "/20 của CRT knob ngẫu nhiên. Kết quả này cho thấy coverage cao hơn không tự động đồng nghĩa với phát hiện nhiều lỗi hơn, đúng như lưu ý của đề tài."));
add(H2("5.6 Phân tích ablation và chi phí"));
add(P("Theo Bảng 5-3 đến 5-5 và Bảng 5-6, phần lớn so sánh giữa phương pháp đề xuất và từng biến thể ablation chưa có ý nghĩa thống kê, và chiều của khác biệt thay đổi theo IP. Số trong ngoặc là của biến thể so với của phương pháp đề xuất:"));
const nd = (t) => (t === "–" ? "không đạt" : t);
const cmp = (ip, m) => `${row(ip, m).n100} so với ${row(ip, "Proposed").n100} seed, trung vị ${nd(row(ip, m).t100)} so với ${nd(row(ip, "Proposed").t100)}`;
add(B(`**Bỏ độ khó:** không khác biệt có ý nghĩa trên cả ba IP (FIFO ${cmp("fifo", "Abl-noDiff")}; cache ${cmp("cache", "Abl-noDiff")}; UART ${cmp("uart", "Abl-noDiff")}). Trên FIFO biến thể này còn nhỉnh hơn về số seed.`));
add(B(`**Bỏ đồ thị phụ thuộc:** không còn tốt hơn phương pháp đề xuất như ở vòng v2 (FIFO ${cmp("fifo", "Abl-noDeps")}; cache ${cmp("cache", "Abl-noDeps")}; UART ${cmp("uart", "Abl-noDeps")}), nhưng cũng chưa kém hơn có ý nghĩa.`));
add(B(`**Bỏ bandit:** kém hơn có ý nghĩa trên FIFO (${cmp("fifo", "Abl-noBandit")}, p = ${fmtP(stat("fifo", "Abl-noBandit").p)}), kém hơn về số seed trên cache (${cmp("cache", "Abl-noBandit")}), ngang trên UART (${cmp("uart", "Abl-noBandit")}).`));
add(B(`**Bỏ cắt tiền tố:** kém hơn có ý nghĩa trên cache (${cmp("cache", "Abl-noPrefix")}, p = ${fmtP(stat("cache", "Abl-noPrefix").p)}), kém hơn sát ngưỡng trên FIFO (${cmp("fifo", "Abl-noPrefix")}, p = ${fmtP(stat("fifo", "Abl-noPrefix").p)}), ngang trên UART (${cmp("uart", "Abl-noPrefix")}).`));
add(B(`**UCB1 và thưởng near-miss:** không khác biệt có ý nghĩa so với Thompson sampling trên IP nào (UCB1: FIFO ${cmp("fifo", "Var-UCB1")}; near-miss: FIFO ${cmp("fifo", "Var-NearMiss")}, cache ${cmp("cache", "Var-NearMiss")}). Trên seed tinh chỉnh, thưởng near-miss còn làm FIFO chậm đi; một cách giải thích là thưởng một phần khiến bandit ưu tiên toán tử đưa DUT tới tiền điều kiện mà không thật sự phủ bin mới.`));
add(B(`**Bản v2 so với v3:** bản v2 kém hơn về trung vị trên FIFO (${cmp("fifo", "Proposed-v2")}, p = ${fmtP(stat("fifo", "Proposed-v2").p)}) và UART (${cmp("uart", "Proposed-v2")}), ngang trên cache (${cmp("cache", "Proposed-v2")}).`));
add(P("Như vậy, bandit và cắt tiền tố đúng tại chu kỳ chạm bin nguồn là hai thành phần có bằng chứng đóng góp, mỗi thành phần rõ trên một IP. Riêng biến thể \"Bỏ bandit\" đổi cùng lúc hai thứ (chọn mục tiêu tham lam thay cho lấy mẫu, và chọn toán tử đều), nên riêng ablation này chưa tách được hai phần. Phân tích ở Mục 5.10.1 cho thấy ở bản v3 cách chọn mục tiêu không làm thay đổi test được sinh, và kiểm định trực tiếp ở Mục 5.9 giữ nguyên cách chọn mục tiêu đều, nên khác biệt nhiều khả năng đến từ phần chọn toán tử. Chọn mục tiêu theo độ khó và đồ thị phụ thuộc (ở dạng phạt độ sâu mềm) không còn gây hại như ở v2 nhưng cũng chưa cho thấy lợi ích riêng: bỏ từng phần đi không làm kết quả xấu đi có ý nghĩa. Đây vẫn là hạn chế chính của phương pháp: đóng góp của ý tưởng \"quan hệ phụ thuộc trạng thái\" chưa được khẳng định trong thí nghiệm này."));
add(P(`Về chi phí, các lần chạy dừng sớm khi đã đóng coverage nên thời gian của mỗi lần chạy không so sánh trực tiếp được; đồ án tính chi phí theo thời gian thực trên mỗi chu kỳ mô phỏng, gồm cả mô phỏng, tính coverage và học. Phương pháp đề xuất tốn ${us("fifo","Proposed")}, ${us("cache","Proposed")} và ${us("uart","Proposed")} µs mỗi chu kỳ trên FIFO, cache và UART; Uniform v2 tốn ${us("fifo","Uniform")}, ${us("cache","Uniform")} và ${us("uart","Uniform")} µs; CRT tốn ${us("fifo","CRT")}, ${us("cache","CRT")} và ${us("uart","CRT")} µs. Như vậy chi phí học và chọn mục tiêu của phương pháp đề xuất xấp xỉ Uniform v2, và các phương pháp có mục tiêu đắt hơn CRT trên FIFO và cache. Phần mô phỏng Verilator chỉ chiếm ${vn(data.fifo.us_sim.Proposed.toFixed(2))}, ${vn(data.cache.us_sim.Proposed.toFixed(2))} và ${vn(data.uart.us_sim.Proposed.toFixed(2))} µs mỗi chu kỳ; phần còn lại là Python (tính coverage, scoreboard và học); nhờ tiến trình Verilator thường trú, mô phỏng chỉ còn khoảng 5–20% tổng thời gian. Các con số này đo một lần trên một máy nên chỉ có ý nghĩa tương đối. Đồ án chưa đo tách riêng chi phí của từng bước học.`));
add(H2("5.7 Thảo luận"));
add(P("Kết quả trên ba IP tự viết trả lời câu hỏi nghiên cứu theo ba mức, từ chắc nhất tới kém chắc nhất."));
add(B("**Mức 1: đa dạng hóa ràng buộc là yếu tố lớn nhất.** CRT với bộ knob cố định không đóng được coverage, nhưng chỉ cần rút ngẫu nhiên bộ knob cho mỗi test (CRT knob ngẫu nhiên) là đã đóng được ở phần lớn seed, và trên UART còn nhanh hơn phương pháp đề xuất về trung vị. Vì vậy khoảng cách rất lớn giữa phương pháp đề xuất và CRT knob cố định (p < 10⁻⁶) chủ yếu đo giá trị của bảng knob, không phải của thuật toán."));
add(B("**Mức 2: phản hồi coverage giúp ích trên một phần IP.** So với CRT knob ngẫu nhiên, phương pháp đề xuất nhanh hơn rõ trên cache, sát ngưỡng trên FIFO và không nhanh hơn trên UART. Các bin khó của cache và FIFO đòi hỏi giữ một cấu hình trong khi đưa thiết kế tới trạng thái sâu (16 line dirty rồi flush; mức đầy cao kèm ngưỡng cao), là loại bin mà chọn knob theo thống kê và cắt tiền tố có lợi. Bin khó của UART chủ yếu là tổ hợp cấu hình, nên rút ngẫu nhiên bộ knob đã đủ."));
add(B("**Mức 3: chọn mục tiêu theo độ khó và đồ thị phụ thuộc chưa có đóng góp đo được.** Đây là câu hỏi cốt lõi của đề tài. Biến thể Bỏ độ khó (chọn mục tiêu đều trên cùng bộ máy) ngang phương pháp đề xuất trên cả ba IP. Ablation cho thấy bandit và cắt tiền tố là hai thành phần có đóng góp. Mục 5.10 phân tích vì sao, bằng mã nguồn, bin đuôi và một thí nghiệm bổ sung chốt trước."));
add(P("Ở vòng v2 (seed 1000–1019), kết quả so với Uniform v2 lại có ý nghĩa trên cache thay vì FIFO, nên mọi khác biệt nhỏ giữa các phương pháp có mục tiêu cần được xem là chưa ổn định giữa các phiên bản và bộ seed. Mục 5.8 kiểm tra lại trên IP do người khác viết, Mục 5.9 kiểm định lại câu hỏi cốt lõi bằng 50 seed mới với phép so sánh chốt trước, Mục 5.10 phân tích vì sao độ khó không giúp, và Mục 5.11 liệt kê các yếu tố có thể làm kết luận sai."));

add(H2("5.8 Kết quả trên ba IP mã nguồn mở"));
add(P("Mười một cấu hình (6 đối chứng, đề xuất và 4 ablation; không gồm hai biến thể bandit và bản v2) được chạy lại trên ba IP mã nguồn mở với **20 seed mới 3000–3019**, chưa từng dùng ở bất kỳ vòng nào. Ngân sách là 600.000 chu kỳ cho FIFO_OSS và CACHE_OSS, và 3.000.000 chu kỳ cho UART_OSS vì khung UART dài (một byte ở prescale 8 mất khoảng 640 chu kỳ). Cấu hình phương pháp giữ nguyên như bản v3, không tinh chỉnh lại cho các IP này."));
for (const ip of ["uart_oss", "fifo_oss", "cache_oss"]) {
  const d = data[ip];
  add(table(`Kết quả trên ${ip.toUpperCase()} (${d.reach} bin reachable, ${d.unreach.length} bin unreachable)`,
    ["Phương pháp", "Đạt 100% (seed)", "Chu kỳ tới 95%", "Chu kỳ tới 100%", "Bin còn thiếu (TB)", "Lỗi bắt được (/12)", `Lỗi sâu (/${d.deep.length})`],
    d.rows.map((r) => [r.m === "Proposed" ? "**Đề xuất**" : NAME[r.m], `${r.n100}/${r.n}`, r.t95, r.t100, vn(r.miss.toFixed(1)), vn(r.bugs.toFixed(1)), vn(r.deep.toFixed(1))]),
    [34, 18, 18, 18, 18, 18, 18], { size: 20, alignLeft: [0], keep: true }));
}
add(figure("coverage_oss.png", "Đường đóng coverage trên ba IP mã nguồn mở (trung vị và khoảng tứ phân vị, 20 seed 3000–3019)", 160));
const stO = [];
for (const ip of ["uart_oss", "fifo_oss", "cache_oss"]) for (const m of ["CRT", "CRT-RandKnob", "RFUZZ", "DirectFuzz", "Uniform", "Abl-noDiff", "Abl-noDeps", "Abl-noBandit", "Abl-noPrefix", "Uniform-v3"]) {
  const q = stat(ip, m); stO.push([ip.toUpperCase(), NAME[m], fmtP(q.p), vn(q.a12.toFixed(2)), q.p < 0.05 ? (q.a12 >= 0.5 ? "Đề xuất tốt hơn" : "Đề xuất kém hơn") : "chưa có ý nghĩa"]);
}
add(table("Kiểm định Mann-Whitney U và A12 trên IP mã nguồn mở (Đề xuất so với từng phương pháp, p chưa hiệu chỉnh)",
  ["IP", "So với", "p-value", "A12", "Kết luận (α = 0,05)"], stO, [27, 35, 22, 13, 33], { size: 20 }));
add(P(`**Nhận xét.** CRT knob cố định, RFUZZ rút gọn và DirectFuzz rút gọn không đóng được coverage ở seed nào trên cả ba IP, còn đề xuất đóng được ở ${row("uart_oss","Proposed").n100}/20, ${row("fifo_oss","Proposed").n100}/20 và ${row("cache_oss","Proposed").n100}/20 seed (p ≤ ${fmtP(Math.max(stat("uart_oss","CRT").p, stat("fifo_oss","CRT").p, stat("cache_oss","CRT").p))}). Kết luận thứ hai thì **không** lặp lại: so với Uniform v2, đề xuất không khác biệt có ý nghĩa trên cả ba IP (UART_OSS p = ${fmtP(stat("uart_oss","Uniform").p)}, A12 = ${vn(stat("uart_oss","Uniform").a12.toFixed(2))}; FIFO_OSS p = ${fmtP(stat("fifo_oss","Uniform").p)}, A12 = ${vn(stat("fifo_oss","Uniform").a12.toFixed(2))}; CACHE_OSS p = ${fmtP(stat("cache_oss","Uniform").p)}, A12 = ${vn(stat("cache_oss","Uniform").a12.toFixed(2))}), và trên CACHE_OSS Uniform v2 còn đạt 100% ở nhiều seed hơn (${row("cache_oss","Uniform").n100} so với ${row("cache_oss","Proposed").n100}). Trên UART_OSS, đề xuất nhanh hơn biến thể bỏ bandit (p = ${fmtP(stat("uart_oss","Abl-noBandit").p)}) và Uniform v3 (p = ${fmtP(stat("uart_oss","Uniform-v3").p)}); hai p này chưa hiệu chỉnh và không còn ý nghĩa sau hiệu chỉnh cho nhiều phép so sánh, nên chỉ là xu hướng ủng hộ vai trò của bandit đã thấy ở Mục 5.6.`));
add(P(`Baseline CRT knob ngẫu nhiên thay đổi đáng kể cách đọc kết quả trên IP mã nguồn mở. Nó đóng coverage ở ${row("uart_oss","CRT-RandKnob").n100}/20 seed trên UART_OSS (trung vị ${row("uart_oss","CRT-RandKnob").t100} so với ${row("uart_oss","Proposed").t100} của đề xuất), ${row("fifo_oss","CRT-RandKnob").n100}/20 trên FIFO_OSS (${row("fifo_oss","CRT-RandKnob").t100} so với ${row("fifo_oss","Proposed").t100}) và ${row("cache_oss","CRT-RandKnob").n100}/20 trên CACHE_OSS (${row("cache_oss","CRT-RandKnob").t100} so với ${row("cache_oss","Proposed").t100}). Kiểm định cho UART_OSS ${crk("uart_oss")}; FIFO_OSS ${crk("fifo_oss")}; CACHE_OSS ${crk("cache_oss")}. Không có khác biệt nào có ý nghĩa trên 20 seed này: trên cả ba IP mã nguồn mở, một regression CRT đa dạng ràng buộc đóng coverage được ở mọi seed, và phản hồi coverage chưa đem lại lợi ích đo được. Kiểm định xác nhận 50 seed ở Mục 5.9 cho kết quả tương tự, và trên UART_OSS còn cho thấy CRT knob ngẫu nhiên nhanh hơn có ý nghĩa.`));
add(P(`Về phát hiện lỗi, các phương pháp có mục tiêu bắt khoảng 10–11 trên 12 lỗi, nhiều hơn CRT, nhưng đề xuất và Uniform v2 gần như bằng nhau. Có hai điểm cần nêu thẳng. Thứ nhất, lỗi sâu FIFO_OSS BUG_10 (ít nhất 3 khung trong FIFO khi FIFO đầy) không phương pháp nào bắt được, kể cả khi coverage đã đạt 100%: coverage plan viết trước khi đọc RTL không có bin nào đòi đúng tổ hợp này. Thứ hai, ba lỗi được gắn nhãn sâu của CACHE_OSS thực tế lại dễ: CRT bắt được cả ba ở mọi seed, trung vị từ 1.500 đến 6.000 chu kỳ và muộn nhất là 13.500 chu kỳ. Như vậy nhãn \"sâu\" do người cấy lỗi đặt khi đọc RTL chưa phản ánh đúng độ khó thực tế.`));
add(P("Trong quá trình viết scoreboard cho UART_OSS, đồ án ghi nhận một hành vi của uart_rx.v gốc: khi byte cũ được đọc đúng vào chu kỳ byte mới hoàn tất, cờ overrun vẫn bật dù không có byte nào bị mất. Tài liệu của IP không nói rõ trường hợp này, nên scoreboard chấp nhận cả hai cách và đồ án chỉ ghi nhận đây là hành vi bảo thủ, chưa kết luận là lỗi."));

add(H2("5.9 Kiểm định xác nhận trên 50 seed mới"));
add(P("Các mục trên dựa trên nhiều vòng đánh giá, và một số baseline (Uniform v3, CRT knob ngẫu nhiên) được thêm sau khi đã xem kết quả. Để trả lời câu hỏi cốt lõi một cách sạch, đồ án chạy thêm một vòng xác nhận với thiết kế được ghi vào docs/KIEM_DINH_XAC_NHAN.md và commit lên kho mã **trước** khi chạy seed đầu tiên của vòng này. Thiết kế gồm: 50 seed mới 5000–5049 chưa từng dùng; cả sáu IP với ngân sách như cũ; sáu phương pháp (Đề xuất, Uniform v3, Bỏ độ khó, Uniform bản v2, CRT knob ngẫu nhiên, CRT); không tinh chỉnh gì thêm. Phép so sánh chính là Đề xuất với Uniform v3 trên từng IP, hiệu chỉnh Holm trên sáu phép; kết luận \"tốt hơn\" chỉ được phát biểu khi p sau Holm dưới 0,05 và A12 lớn hơn 0,5. Các họ so sánh phụ (với Bỏ độ khó, với hai mức CRT, với Uniform bản v2) được hiệu chỉnh Holm trong từng họ."));
const CM = ["Proposed", "Uniform-v3", "Abl-noDiff", "Uniform", "CRT-RandKnob", "CRT"];
add(table("Kiểm định xác nhận: số seed đạt 100% (trên 50) và trung vị chu kỳ tới 100%",
  ["IP", "Đề xuất", "Uniform v3", "Bỏ độ khó", "Uniform v2", "CRT knob NN", "CRT"],
  IP6.map((ip) => [UP(ip), ...CM.map((m) => { const r = cfr(ip, m); return `${r.n100}/${r.n} · ${r.t100}`; })]),
  [22, 22, 22, 22, 22, 22, 18], { size: 18, alignLeft: [0] }));
add(figure("confirm50_box.png", "Phân bố chu kỳ tới 100% coverage của sáu phương pháp trên 50 seed 5000–5049", 160));
const cfRows = [];
const FAM = { primary: "chính", noDiff: "phụ: độ khó", crt: "phụ: CRT", uniform_v2: "phụ: Uniform v2" };
for (const fam of ["primary", "noDiff", "crt", "uniform_v2"]) for (const ip of IP6) for (const t of CF.tests.filter((x) => x.family === fam && x.ip === ip && !x.a))
  cfRows.push([FAM[fam], UP(ip), NAME[t.vs].replace(" (baseline chính)", ""), fmtP(t.p), fmtP(t.p_holm), a2(t.a12), t.p_holm < 0.05 ? (t.a12 > 0.5 ? "Đề xuất tốt hơn" : "Đề xuất kém hơn") : "chưa có ý nghĩa"]);
add(table("Kiểm định xác nhận: Mann-Whitney U, p hiệu chỉnh Holm trong từng họ, A12 = P(Đề xuất nhanh hơn)",
  ["Họ", "IP", "Đề xuất so với", "p", "p Holm", "A12", "Kết luận"], cfRows, [19, 24, 26, 17, 17, 11, 26], { size: 17 }));
const sigP = cfSig("primary", "Uniform-v3"), sigD = cfSig("noDiff", "Abl-noDiff"), worseD = cfWorse("noDiff", "Abl-noDiff");
const sigC = cfSig("crt", "CRT-RandKnob"), worseC = cfWorse("crt", "CRT-RandKnob");
add(P(`**Phép so sánh chính.** So với Uniform v3, phương pháp đề xuất nhanh hơn có ý nghĩa sau hiệu chỉnh Holm trên ${listIP(sigP)} (${sigP.map((ip) => cfTxt("primary", ip, "Uniform-v3")).join("; ")}). Trên các IP còn lại khác biệt chưa có ý nghĩa: ${IP6.filter((ip) => !sigP.includes(ip)).map((ip) => `${UP(ip)} (${cfTxt("primary", ip, "Uniform-v3")})`).join("; ")}. Phương pháp đề xuất có A12 trên 0,5 ở cả sáu IP, nên chiều của khác biệt là nhất quán, nhưng với 50 seed chỉ FIFO đủ bằng chứng.`));
add(P(`**Đóng góp của điểm độ khó.** So với biến thể Bỏ độ khó (chọn mục tiêu đều nhưng giữ bandit chọn toán tử và mọi thành phần khác), ${sigD.length || worseD.length ? `phương pháp đề xuất tốt hơn có ý nghĩa trên ${listIP(sigD)} và kém hơn có ý nghĩa trên ${listIP(worseD)}` : "phương pháp đề xuất không khác biệt có ý nghĩa trên IP nào"}; A12 nằm trong khoảng ${a2(Math.min(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))}–${a2(Math.max(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))}, tức là hai phương pháp gần như ngang nhau. Họ so sánh với Uniform bản v2 cũng có trong thiết kế chốt trước: phương pháp đề xuất tốt hơn có ý nghĩa trên ${listIP(cfSig("uniform_v2", "Uniform"))} (${cfSig("uniform_v2", "Uniform").map((ip) => cfTxt("uniform_v2", ip, "Uniform")).join("; ")}).`));
const BH = (ip) => CF.tests.find((t) => t.family === "bandit_posthoc" && t.ip === ip);
const sigB = IP6.filter((ip) => BH(ip).p_holm < 0.05 && BH(ip).a12 > 0.5);
add(P(`**Kiểm định trực tiếp vai trò của bandit (bổ sung sau khi chấm thử, không thuộc thiết kế chốt trước).** Bỏ độ khó và Uniform v3 chỉ khác nhau ở một điểm: Bỏ độ khó chọn toán tử bằng bandit có chiết khấu, Uniform v3 chọn đều. So hai cấu hình này trên chính dữ liệu 50 seed (không chạy thêm mô phỏng), Holm trên 6 IP, A12 = P(Bỏ độ khó nhanh hơn): bandit nhanh hơn có ý nghĩa trên ${listIP(sigB)} (${sigB.map((ip) => `${UP(ip)} p Holm = ${fmtP(BH(ip).p_holm)}, A12 = ${a2(BH(ip).a12)}`).join("; ")}); các IP còn lại: ${IP6.filter((ip) => !sigB.includes(ip)).map((ip) => `${UP(ip)} p Holm = ${fmtP(BH(ip).p_holm)}, A12 = ${a2(BH(ip).a12)}`).join("; ")}. A12 trên 0,5 ở 5/6 IP. Đây là bằng chứng trực tiếp rằng phần chênh lệch giữa Đề xuất và Uniform v3 đến từ bandit chọn toán tử.`));
add(P(`**So với constrained-random.** Phương pháp đề xuất tốt hơn CRT knob cố định có ý nghĩa trên cả sáu IP. So với CRT knob ngẫu nhiên, phương pháp đề xuất tốt hơn có ý nghĩa trên ${listIP(sigC)}, kém hơn có ý nghĩa trên ${listIP(worseC)}, và chưa khác biệt có ý nghĩa trên các IP còn lại (${IP6.filter((ip) => !sigC.includes(ip) && !worseC.includes(ip)).map((ip) => `${UP(ip)}: ${cfTxt("crt", ip, "CRT-RandKnob")}`).join("; ")}).`));
add(H2("5.10 Vì sao chọn mục tiêu theo độ khó không giúp"));
add(P("Một kết quả âm chỉ có ích khi biết vì sao nó âm. Mục này trình bày ba phân tích, đều làm sau khi chấm thử báo cáo: đọc lại mã của bản v3, phân tích các bin chạm cuối cùng trên dữ liệu 50 seed, và một thí nghiệm bổ sung có thiết kế chốt trước khi chạy."));
add(H3("5.10.1 Ở bản v3, mục tiêu không điều khiển việc sinh test"));
add(P("Cấu hình v3 (core/runner.py: frontier = False, depth_w = 0,5, mix = 1,0) được chọn trên seed tinh chỉnh 100–111. Với mix = 1, hai hàm knobs_for và seed_for luôn lấy bin hiếm nhất đã phủ làm nguồn khi mục tiêu chưa có test nào chạm, mà mục tiêu do pick_target chọn thì luôn là bin chưa phủ. Vì vậy nội dung test (bộ knob, tiền tố, vùng đột biến) không phụ thuộc vào bin được chọn; mục tiêu chỉ còn tác động tới sổ sách (số lần nhắm, số cơ hội trượt) và tới dòng số ngẫu nhiên. Với cấu hình này, điểm độ khó và đồ thị phụ thuộc không thể làm phân phối kết quả khác đi so với chọn mục tiêu đều, nên việc Đề xuất ngang Bỏ độ khó ở Mục 5.9 là điều dự đoán được từ mã, chưa phải một phép thử của giả thuyết. Đáng chú ý là chính bước tinh chỉnh đã chọn cấu hình tắt đường đi từ mục tiêu tới test, tức là trên seed tinh chỉnh, học ràng buộc từ bin hiếm nhất đã phủ cho kết quả tốt hơn học từ tổ tiên của mục tiêu trên đồ thị."));
add(H3("5.10.2 Bin đuôi"));
const TL = data.tail, TM = ["Proposed", "Abl-noDiff", "Uniform-v3", "CRT-RandKnob"];
const tcell = (ip, r, m) => (r.med[m] > TL[ip].budget ? "–" : `${Math.round(r.med[m] / 1000)}k`) + ` (${r.n[m]}/50)`;
add(table("Năm bin chạm cuối cùng của FIFO và CACHE: trung vị chu kỳ chạm lần đầu (số seed chạm trên 50), seed 5000–5049",
  ["IP", "Bin", "Tiền điều kiện", "Đề xuất", "Bỏ độ khó", "Uniform v3", "CRT knob NN", "Chờ sau tiền điều kiện"],
  ["fifo", "cache"].flatMap((ip) => TL[ip].rows.map((r) => [UP(ip), r.bin, r.deps.join(", ") || "–", ...TM.map((m) => tcell(ip, r, m)), `${Math.round(r.gap / 1000)}k`])),
  [17, 31, 31, 19, 19, 19, 19, 17], { size: 16, alignLeft: [1, 2], keep: true }));
add(P(`Bảng trên được lấy bằng cách chạy lại đúng 400 lần chạy của bốn phương pháp trên FIFO và CACHE ở vòng 50 seed, có ghi chu kỳ chạm lần đầu của từng bin (core/tail_bins.py); cả 400 lần chạy trùng số liệu đã lưu ở results/confirm50 về chu kỳ tới 100% và số bin phủ cuối. Cột cuối là trung vị, trên các lần chạy của Đề xuất, khoảng chu kỳ từ lúc mọi tiền điều kiện của bin đã phủ tới lúc chạm bin. Hai điều rút ra. Thứ nhất, trên FIFO, cả năm bin đuôi đều là bin \"almost_full bật ở ngưỡng k\" (af_rise_cfg_k), mỗi bin có một tiền điều kiện đã phủ từ trước đó khoảng 100.000–145.000 chu kỳ và không có hậu duệ nào trên đồ thị. Lúc chúng là mục tiêu, độ sâu d(b) = 0 và giá trị mở khóa bằng 1 với mọi bin đuôi, nên đồ thị phụ thuộc không phân biệt được chúng; khi mỗi bin này được chạm vẫn còn khoảng ${Math.min(...TL.fifo.rows.map((r) => r.remaining))}–${Math.max(...TL.fifo.rows.map((r) => r.remaining))} bin reachable khác chưa phủ (trung vị), nên bài toán chọn mục tiêu có tồn tại, nhưng cái khó là một tổ hợp hiếm giữa ngưỡng cấu hình và lưu lượng ở cùng một trạng thái, không phải một chuỗi trạng thái dài. Bốn phương pháp, kể cả CRT knob ngẫu nhiên không có phản hồi, chạm các bin này trong cùng khoảng thời gian. Thứ hai, trên CACHE, ở 10% ngân sách mọi phương pháp chỉ còn khoảng ${TL.cache.unc10.Proposed} bin reachable chưa phủ, và phần đuôi gần như chỉ là một bin: flush khi cả 16 line đều dirty. Khi Đề xuất chạm bin này thì không còn bin reachable nào khác chưa phủ, tức là không còn gì để chọn. Ưu thế của các phương pháp có mục tiêu so với CRT knob ngẫu nhiên ở bin này (${TL.cache.rows[0].n.Proposed}/50 so với ${TL.cache.rows[0].n["CRT-RandKnob"]}/50 seed chạm) đến từ việc tái dùng tiền tố đã đạt trạng thái mọi line dirty, khớp với kết quả ablation Bỏ cắt tiền tố trên cache.`));
add(H3("5.10.3 Thí nghiệm cơ chế: khi mục tiêu thật sự điều khiển việc sinh test"));
add(P("Để kiểm tra giả thuyết một cách đúng nghĩa, đồ án chạy thêm một thí nghiệm có thiết kế ghi vào docs/KIEM_DINH_CO_CHE.md và commit lên kho mã trước khi chạy seed đầu tiên: 20 seed mới 6000–6019, cả sáu IP, ngân sách như cũ, chỉ đo coverage. Hai cấu hình mới đặt mix = 0 để ràng buộc và tiền tố được lấy từ tổ tiên đã phủ của chính mục tiêu trên đồ thị phụ thuộc: Gắn mục tiêu, độ khó (chọn mục tiêu như Đề xuất) và Gắn mục tiêu, đều (chọn mục tiêu đều); cả hai giữ bandit chọn toán tử. Đề xuất và Bỏ độ khó (bản v3) được chạy lại trên cùng seed để đối chiếu. Phép so sánh chính là hai cấu hình gắn mục tiêu với nhau, Holm trên 6 IP. Không có tham số nào được tinh chỉnh."));
const MR = data.mech.rows, MT = data.mech.tests, MM = ["Coupled-Diff", "Coupled-Uniform", "Proposed", "Abl-noDiff"];
const mt = (fam, ip) => MT.find((t) => t.family === fam && t.ip === ip);
const mcell = (ip, m) => `${MR[ip][m].n100}/20 · ${MR[ip][m].med > (ip === "uart_oss" ? 3e6 : 6e5) ? "–" : Math.round(MR[ip][m].med / 1000) + "k"}`;
add(table("Thí nghiệm cơ chế (seed 6000–6019): số seed đạt 100% · trung vị chu kỳ tới 100%, và kiểm định (p Holm, A12)",
  ["IP", "Gắn mục tiêu, độ khó", "Gắn mục tiêu, đều", "Đề xuất (v3)", "Bỏ độ khó (v3)", "Chính: độ khó so với đều", "Gắn mục tiêu so với v3"],
  IP6.map((ip) => [UP(ip), ...MM.map((m) => mcell(ip, m)), `${fmtP(mt("primary", ip).p_holm)} · ${a2(mt("primary", ip).a12)}`, `${fmtP(mt("coupled_vs_v3", ip).p_holm)} · ${a2(mt("coupled_vs_v3", ip).a12)}`]),
  [20, 20, 20, 18, 18, 22, 22], { size: 17, alignLeft: [0] }));
const mA = IP6.map((ip) => mt("primary", ip).a12), mSig = IP6.filter((ip) => mt("primary", ip).p_holm < 0.05);
const cWorse = IP6.filter((ip) => mt("coupled_vs_v3", ip).p_holm < 0.05 && mt("coupled_vs_v3", ip).a12 < 0.5);
add(P(`**Kết quả.** Khi mục tiêu điều khiển việc sinh test, chọn mục tiêu theo độ khó vẫn không nhanh hơn chọn mục tiêu đều trên ${mSig.length ? "đa số IP" : "IP nào"} (p Holm ≥ ${fmtP(Math.min(...IP6.map((ip) => mt("primary", ip).p_holm)))}, A12 từ ${a2(Math.min(...mA))} đến ${a2(Math.max(...mA))}); trên FIFO, chọn theo độ khó còn nghiêng về chậm hơn (${MR.fifo["Coupled-Diff"].n100}/20 so với ${MR.fifo["Coupled-Uniform"].n100}/20 seed đạt 100%, A12 = ${a2(mt("primary", "fifo").a12)}), dù chưa có ý nghĩa. Phép so sánh phụ cho thấy gắn mục tiêu vào việc sinh test làm FIFO chậm đi có ý nghĩa so với bản v3 (${cWorse.map((ip) => `${UP(ip)}: p Holm = ${fmtP(mt("coupled_vs_v3", ip).p_holm)}, A12 = ${a2(mt("coupled_vs_v3", ip).a12)}`).join("; ") || "không IP nào"}) và không khác biệt trên các IP còn lại. Đề xuất và Bỏ độ khó tiếp tục ngang nhau trên cả sáu IP, đúng như dự đoán ở Mục 5.10.1.`));
add(H3("5.10.4 Ý nghĩa của kết quả âm"));
add(P("Ba phân tích trên biến kết quả \"không thấy khác biệt\" thành một hiểu biết cụ thể. (1) Ở bản v3 được đánh giá, chọn mục tiêu không tác động tới test, nên kết quả ngang nhau là do cấu hình. (2) Khi cho mục tiêu điều khiển việc sinh test, chọn theo độ khó và đồ thị phụ thuộc vẫn không thắng chọn đều, và học ràng buộc từ tổ tiên của mục tiêu còn kém hơn học từ bin hiếm nhất trên FIFO. (3) Lý do nằm ở cấu trúc phần đuôi của các IP này: bin đuôi là lá của đồ thị, tiền điều kiện đã phủ từ rất sớm, nên tại thời điểm cần quyết định, đồ thị không mang thêm thông tin; còn ước lượng độ khó từ số lần trượt n_b cần nhiều lần nhắm mới phân biệt được các bin, trong khi số bin còn lại đã ít. Ngoài ra, mục tiêu chưa phủ thì chưa có thống kê knob của chính nó (khởi đầu lạnh), nên dù chọn đúng bin khó, phương pháp cũng phải mượn thống kê của bin khác. Những gì giúp đóng coverage nhanh hơn trên các IP này là các cơ chế thay đổi cách sinh test, tức bandit chọn toán tử (Mục 5.9) và cắt tiền tố (Mục 5.6), chứ không phải cách chọn bin. Để chọn mục tiêu có tác dụng, cần một cách suy ra ràng buộc cho bin chưa phủ không dựa vào thống kê của chính bin đó, ví dụ từ cấu trúc RTL hoặc bằng BMC; đây là hướng phát triển ở Mục 6.3."));
add(H2("5.11 Các yếu tố đe dọa tính hợp lệ của kết luận"));
add(P("Mục này gom các điểm có thể làm kết luận sai, để người đọc tự đánh giá mức tin cậy."));
add(B("**Nhiều vòng đánh giá và baseline thêm sau.** Phương pháp đã qua ba phiên bản (v1, v2, v3) và các bộ seed 0–9, 1000–1019, 2000–2019 đều đã được xem trước khi chốt bản v3. Uniform v3 và CRT knob ngẫu nhiên được thêm sau khi đã xem kết quả. Vòng xác nhận 50 seed ở Mục 5.9 được chốt trước để giảm rủi ro này, nhưng ba IP tự viết và bảng knob thì vẫn là những thứ đã được dùng trong quá trình phát triển phương pháp."));
add(B("**Thiết kế bản v3 tách mục tiêu khỏi việc sinh test.** Như Mục 5.10.1, ở bản v3 việc chọn mục tiêu không làm thay đổi nội dung test, nên các so sánh Đề xuất với Bỏ độ khó ở Mục 5.6 và 5.9 chỉ đo ảnh hưởng của dòng số ngẫu nhiên. Giả thuyết về độ khó được kiểm tra đúng nghĩa ở thí nghiệm cơ chế (Mục 5.10.3), với 20 seed."));
add(B("**Baseline mạnh hay yếu.** CRT knob cố định là baseline yếu, và kết quả 0/20 của nó không nên dùng để kết luận về giá trị của phương pháp. RFUZZ và DirectFuzz là bản rút gọn, khác công cụ gốc ở phản hồi coverage, toán tử đột biến và mã nguồn (Mục 4.4); kết quả của chúng không phải đánh giá công cụ gốc. Đồ án không làm bản đầy đủ hơn vì chạy công cụ gốc cần đưa RTL Verilog về dạng FIRRTL (RFUZZ chèn điểm đo mux trên FIRRTL), dựng lại chuỗi công cụ Scala và Rust của bài báo, rồi chạy lại trên sáu IP; khối lượng này không vừa thời gian còn lại của đồ án. Thêm riêng giai đoạn đột biến tất định kiểu AFL vào bản rút gọn cũng không giải quyết điểm khác biệt chính là phản hồi mux toggle, nên đồ án giữ nguyên bản rút gọn và ghi rõ giới hạn. Baseline mạnh nhất trong đồ án là CRT knob ngẫu nhiên và Uniform v3."));
add(B("**Bảng knob do người viết thiết kế.** Mọi phương pháp có mục tiêu và CRT knob ngẫu nhiên đều dựa trên cùng một bảng knob. Chất lượng bảng knob quyết định phần lớn kết quả; với một bảng knob khác, thứ hạng giữa các phương pháp có thể đổi."));
add(B("**IP và lỗi.** IP nhỏ (100–1.900 dòng RTL); lỗi là lỗi cấy, không phải lỗi thật; với IP mã nguồn mở, coverage plan viết trước khi đọc RTL nhưng sau khi đọc tài liệu, còn lỗi cấy và scoreboard viết sau khi đọc RTL. Nhãn \"lỗi sâu\" của CACHE_OSS đã được thực nghiệm cho thấy là sai."));
add(B("**Bin unreachable.** 12 bin unreachable đã được chứng minh hình thức; 2 bin của CACHE_OSS chỉ có bằng chứng giới hạn độ sâu (không có phản ví dụ tới 100 và 11 chu kỳ, Mục 3.9) và cần một giả thiết giao thức của lõi. Nếu một trong hai bin này thật ra đạt được, tỉ lệ coverage của CACHE_OSS sẽ phải tính lại."));
add(B("**Simulator.** Thí nghiệm chính chạy trên Verilator 5.020; môi trường UVM chạy trên Verilator 5.054 và đã được kiểm lại trên ModelSim SE-64 2020.4 (kiểm chéo bản đúng và 36 bản lỗi cấy, đóng coverage của phương pháp đề xuất với seed 2000, và thí nghiệm nhiều seed qua UVM). Phần 20 seed của 6 phương pháp trên ba IP tự viết đã chạy lại qua UVM trên cả Verilator 5.054 và ModelSim SE-64 2020.4 (trùng 360/360 trên mỗi simulator), và baseline chính Uniform v3 đã chạy lại trên ModelSim (trùng 60/60); các cấu hình còn lại (biến thể bandit, ablation, bản v2), ba IP mã nguồn mở, vòng xác nhận 50 seed và thí nghiệm cơ chế chỉ chạy trên luồng Verilator. Không có kết quả trên Questa hay VCS vì đồ án không có bản quyền các simulator này; ModelSim SE-64 2020.4 là simulator thương mại duy nhất được dùng. Vì các IP là tất định và trace đã được kiểm chéo từng bit giữa Verilator, Icarus và UVM, điều này ảnh hưởng tới tính tổng quát của môi trường hơn là tới số liệu."));
add(B("**Đo chi phí.** Thời gian chạy đo trên một máy, một lần; chi phí học chưa được tách riêng theo từng bước."));

// ===== CHƯƠNG 6
state.chapter = 6;
add(H1("6. Kết luận và hướng phát triển"));
add(H2("6.1 Kết luận"));
add(P("Đối chiếu với các nhiệm vụ đặt ra ở Mục 1.3:"));
add(B("**Nhiệm vụ 1 và 2:** đã đọc ba bài tham khảo và xây dựng được ba IP. Mỗi IP có scoreboard, coverage plan cố định (164, 66 và 65 bin) và 12 lỗi cấy có phân loại."));
add(B("**Nhiệm vụ 3:** đã chứng minh 7 bin unreachable của ba IP tự viết bằng k-induction và 5/7 bin của ba IP mã nguồn mở bằng k-induction hoặc PDR, báo cáo riêng; 2 bin của CACHE_OSS chưa chứng minh được không giới hạn dù đã chuyển Ibex qua sv2v (PDR không hội tụ), chỉ có kết quả giới hạn độ sâu."));
add(B("**Nhiệm vụ 4:** đã cài đặt 6 phương pháp đối chứng (CRT với knob cố định, CRT knob ngẫu nhiên, Uniform bản v2 và v3, bản rút gọn của RFUZZ và DirectFuzz), phương pháp đề xuất, 2 biến thể bandit (UCB1, thưởng near-miss) và 4 biến thể ablation trên cùng một giao diện."));
add(B(`**Nhiệm vụ 5:** đã đánh giá trên 6 IP với ba vòng seed tách khỏi seed tinh chỉnh (20 seed cho IP tự viết, 20 seed cho IP mã nguồn mở, 50 seed xác nhận cho cả 6 IP), có kiểm định thống kê, hiệu chỉnh so sánh bội và ablation. Phương pháp đề xuất đóng coverage ở phần lớn seed trên mọi IP và tốt hơn rất rõ CRT với knob cố định. Tuy nhiên so với CRT knob ngẫu nhiên, ở vòng xác nhận phương pháp đề xuất chỉ tốt hơn có ý nghĩa trên ${listIP(cfSig("crt", "CRT-RandKnob"))}, kém hơn trên ${listIP(cfWorse("crt", "CRT-RandKnob"))}, và ngang trên các IP còn lại. So với baseline chính Uniform v3, phương pháp đề xuất tốt hơn có ý nghĩa sau hiệu chỉnh Holm trên ${listIP(cfSig("primary", "Uniform-v3"))}.`));
add(B("**Bổ sung IP mã nguồn mở:** đã thêm UART và axis_fifo của Alex Forencich (MIT) và icache của Ibex (Apache-2.0), mỗi IP có coverage plan chốt trước khi đọc RTL, 12 lỗi cấy và scoreboard. Trên 20 seed mới, phương pháp có mục tiêu vẫn đóng được coverage còn CRT knob cố định và fuzzing mức bit rút gọn thì không; nhưng phương pháp đề xuất không hơn Uniform v2, Uniform v3 hay CRT knob ngẫu nhiên có ý nghĩa trên IP nào sau hiệu chỉnh cho nhiều phép so sánh (riêng so với Uniform v3 trên UART_OSS, p chưa hiệu chỉnh là 0,047)."));
add(B("**Nhiệm vụ 6:** đã có môi trường UVM cho ba IP tự viết và FIFO_OSS, gồm scoreboard và covergroup SystemVerilog, do thuật toán Python điều khiển, kiểm chéo với luồng Python trên Verilator 5.054 và ModelSim SE-64 2020.4 ở bản đúng và cả 36 bản lỗi (Bảng 5-2). Testbench SystemVerilog đơn giản được kiểm chéo nhiều test trên Icarus và ModelSim, ở bản đúng và cả 36 bản lỗi, kèm dump waveform trên ModelSim (make wave, Hình 3-2)."));
add(P(`**Trả lời câu hỏi nghiên cứu (tóm tắt).** Chọn test và thay đổi ràng buộc theo các bin còn thiếu có rút ngắn thời gian đóng coverage, nhưng mức rút ngắn phụ thuộc mạnh vào baseline: rất lớn so với CRT dùng một bộ ràng buộc cố định, có ý nghĩa trên hai IP tự viết (FIFO, cache) so với CRT rút ngẫu nhiên ràng buộc cho từng test, và không có trên UART tự viết cùng ba IP mã nguồn mở (trên UART_OSS, CRT rút ngẫu nhiên ràng buộc còn nhanh hơn). Phần đóng góp riêng mà đề tài đặt ra, tức là chọn bin mục tiêu theo độ khó và quan hệ phụ thuộc trạng thái, **không được xác nhận**: trong vòng xác nhận 50 seed, phương pháp đề xuất và biến thể chọn mục tiêu đều trên cùng bộ máy không khác biệt có ý nghĩa trên IP nào (A12 từ ${a2(Math.min(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))} đến ${a2(Math.max(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))}). Thí nghiệm cơ chế (Mục 5.10) cho thấy điều này đúng cả khi mục tiêu điều khiển việc sinh test.`));
add(P("**Ba đóng góp của đồ án:**", { noIndent: true }));
add(B("**Khung đánh giá công bằng, tái lập được trên hai simulator.** Cùng simulator, cùng ngân sách, seed tinh chỉnh tách khỏi seed đánh giá, coverage plan chốt trước, 12 bin unreachable có chứng minh hình thức; thí nghiệm 20 seed của 6 phương pháp trên 3 IP chạy lại qua môi trường UVM cho đường coverage trùng luồng gốc 360/360 trên cả Verilator 5.054 và ModelSim SE-64 2020.4; baseline chính Uniform v3 chạy lại trên ModelSim cũng trùng 60/60."));
add(B(`**Kết quả âm có thiết kế chốt trước và có giải thích.** Chọn mục tiêu theo độ khó và đồ thị phụ thuộc không giúp: A12 so với chọn mục tiêu đều từ ${a2(Math.min(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))} đến ${a2(Math.max(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))} trên 6 IP (50 seed), và p Holm ≥ ${fmtP(Math.min(...IP6.map((ip) => data.mech.tests.find((t) => t.family === "primary" && t.ip === ip).p_holm)))} trên 6 IP khi mục tiêu điều khiển việc sinh test (20 seed mới). Nguyên nhân (phân tích trên FIFO và cache): bin đuôi là lá của đồ thị với tiền điều kiện đã phủ từ sớm, và mục tiêu chưa phủ không có thống kê ràng buộc của riêng nó.`));
add(B(`**Hai thành phần có hiệu quả đo được.** Bandit chọn toán tử: so trực tiếp hai cấu hình chỉ khác nhau ở bandit trên 50 seed, nhanh hơn có ý nghĩa sau Holm trên ${listIP(IP6.filter((ip) => { const t = CF.tests.find((x) => x.family === "bandit_posthoc" && x.ip === ip); return t.p_holm < 0.05 && t.a12 > 0.5; }))} (A12 ${IP6.filter((ip) => { const t = CF.tests.find((x) => x.family === "bandit_posthoc" && x.ip === ip); return t.p_holm < 0.05 && t.a12 > 0.5; }).map((ip) => a2(CF.tests.find((x) => x.family === "bandit_posthoc" && x.ip === ip).a12)).join(" và ")}). Cắt tiền tố đúng tại chu kỳ chạm bin nguồn: bỏ đi làm cache chậm hơn (20 seed, p = ${fmtP(stat("cache", "Abl-noPrefix").p)}, A12 = ${a2(stat("cache", "Abl-noPrefix").a12)}) và là lý do các phương pháp có mục tiêu chạm bin flush khi mọi line dirty ở nhiều seed hơn CRT knob ngẫu nhiên.`));
add(P("**Ưu điểm:** khung kiểm chứng hoàn toàn mở, tái lập được, và có quy trình đánh giá chặt: seed tinh chỉnh tách khỏi seed đánh giá, kiểm định xác nhận được chốt trước, có baseline constrained-random đủ mạnh, kiểm tra trên IP do người khác viết, bin unreachable có chứng minh hình thức. Phương pháp không cần biết trước bin unreachable mà tự giảm ưu tiên các bin này. Cơ chế tái dùng tiền tố không cần mô phỏng lại. **Khuyết điểm:** ý tưởng chính (độ khó và đồ thị phụ thuộc) chưa cho thấy lợi ích, và ở bản v3 được đánh giá, mục tiêu không điều khiển việc sinh test; ưu thế so với CRT đa dạng ràng buộc chỉ có trên hai IP tự viết; đồ thị phụ thuộc phải khai báo tay; IP nhỏ; lỗi là lỗi cấy; RFUZZ và DirectFuzz chỉ là bản rút gọn; trên ModelSim mới chạy lại 7 phương pháp × 20 seed trên ba IP tự viết; biến thể bandit, ablation, IP mã nguồn mở và vòng 50 seed chưa chạy trên simulator thương mại; không có Questa hay VCS."));
add(P("Qua đồ án, người thực hiện rút ra ba kinh nghiệm. Thứ nhất, cần tách seed tinh chỉnh khỏi seed đánh giá. Thứ hai, coverage cần được đánh giá cùng với khả năng phát hiện lỗi, vì coverage cao không tự động đồng nghĩa với phát hiện được nhiều lỗi hơn. Thứ ba, kết luận phụ thuộc rất mạnh vào việc chọn baseline: một baseline constrained-random hợp lý đã làm mất phần lớn ưu thế tưởng như rất lớn của phương pháp có mục tiêu."));
add(H2("6.2 Khả năng ứng dụng"));
add(P("Đề tài M19 không gắn với một sản phẩm ứng dụng cụ thể như các đề tài kiến trúc trong cùng danh mục; \"ứng dụng\" của nó là vị trí trong quy trình kiểm chứng của một nhóm thiết kế IP. Mục này nêu đồ án có thể dùng vào đâu, cần bỏ ra bao nhiêu công sức để áp dụng cho một IP mới, và khi nào thì không nên dùng. Các nhận định dựa trên kết quả đo ở Chương 5; những gì chưa đo được ghi rõ là chưa đo."));
add(H3("6.2.1 Vị trí trong quy trình kiểm chứng"));
add(P("Trong một dự án thực, quy trình closure thường gồm: viết verification plan và covergroup; chạy regression constrained-random hằng đêm; gộp cơ sở dữ liệu coverage; kỹ sư đọc danh sách bin còn trống (coverage hole), rồi chỉnh ràng buộc hoặc viết test có hướng bằng tay cho từng hole; bin không thể đạt được thì phải chứng minh và đưa vào danh sách loại trừ. Đồ án tự động hóa ba bước cuối của vòng này:"));
add(B("**Sinh test cho phần đuôi.** Đầu vào là danh sách bin còn thiếu và bảng knob của bộ sinh; đầu ra là tập test (chuỗi input theo chu kỳ) phủ các bin đó. Tập test được lưu ở dạng file văn bản mà cả testbench SystemVerilog (Mục 3.6) và sequence m19_file_seq của môi trường UVM (Mục 3.7) đọc được, nên có thể đưa thẳng vào regression và chạy lại trên simulator khác mà không cần Python."));
add(B("**Gợi ý ràng buộc cho từng bin khó.** Thống kê \"mức knob đã chạm bin\" mà phương pháp học được cho biết bộ knob nào thường dẫn tới bin đó (ví dụ cfg_af cao kết hợp tỉ lệ push cao cho cờ almost-full ở ngưỡng cao của FIFO). Kỹ sư có thể chuyển bộ knob này thành một lớp ràng buộc SystemVerilog cho test có hướng. Đồ án chưa tự động hóa bước chuyển đổi này."));
add(B("**Danh sách loại trừ có chứng minh.** Bin mà phương pháp nhắm nhiều lần không đạt tự giảm ưu tiên (Mục 4.5.2) và là ứng viên unreachable; luồng formal ở Mục 3.8 và 3.9 chứng minh từng ứng viên bằng k-induction hoặc PDR. Kết quả tương đương một file loại trừ (waiver) có bằng chứng, thay cho việc kỹ sư tự khẳng định bin không thể đạt."));
add(P("Ngoài ra, bộ công cụ cấy lỗi có kiểm tra (khối ifdef BUG_n cùng strip_bugs.py chứng minh RTL gốc không bị đổi) dùng được để đánh giá chất lượng một môi trường kiểm chứng: một testbench tốt phải bắt được các lỗi cấy khi coverage đã đạt. Trường hợp lỗi sâu BUG_10 của FIFO_OSS (Mục 5.8) là ví dụ: coverage đạt 100% nhưng lỗi không bị bắt, cho thấy coverage plan còn thiếu một bin. Đây là thông tin có ích cho người viết coverage plan, độc lập với thuật toán sinh test."));
add(H3("6.2.2 Quy trình áp dụng cho một IP mới"));
add(P("Để dùng khung này cho một IP khác, kỹ sư cần cung cấp năm thành phần, tất cả nằm trong một file dut.py cho mỗi IP: (1) ánh xạ input/output của IP vào word 32 bit (pack/unpack) và wrapper Verilog nếu IP dùng nhiều chân; (2) hàm coverage tính tập bin trên trace; (3) scoreboard so với mô hình tham chiếu; (4) bảng knob và hàm gen sinh một test từ một bộ knob; (5) tùy chọn, đồ thị phụ thuộc giữa các bin. Thuật toán chọn mục tiêu, bandit, cắt tiền tố và luồng mô phỏng không phải sửa. Bảng 6-1 đo công sức này trên sáu IP của đồ án bằng số dòng mã (không tính dòng trống và chú thích)."));
add(table("Công sức tích hợp một IP vào khung (số dòng mã, không tính dòng trống và chú thích)",
  ["IP", "RTL (dòng)", "dut.py (dòng)", "Số bin", "Số knob", "Ghi chú"],
  [["FIFO", "99", "157", "164", "7", "tự viết"], ["Cache", "159", "164", "66", "8", "tự viết"], ["UART", "164", "253", "65", "10", "tự viết, mô hình tham chiếu mức chu kỳ"],
   ["FIFO_OSS", "541", "186", "60", "9", "axis_fifo, scoreboard mức giao dịch"], ["CACHE_OSS", "1.861", "223", "45", "10", "icache Ibex kèm các file prim_*"],
   ["UART_OSS", "421", "249", "64", "9", "verilog-uart, chế độ loopback"]],
  [31, 18, 20, 14, 14, 50], { size: 20, alignLeft: [0, 5] }));
add(P("Phần mã phải viết cho mỗi IP nằm trong khoảng 160–250 dòng Python và không tăng theo kích thước RTL: icache của Ibex dài gấp hơn mười lần FIFO tự viết nhưng file dut.py chỉ dài hơn khoảng 40%. Phần tốn công nhất trong thực tế là scoreboard và việc chọn bảng knob, không phải phần nối với thuật toán. Trong môi trường UVM, coverage và scoreboard đã có sẵn ở dạng SystemVerilog nên chỉ còn bảng knob và hàm gen cần viết thêm. Con số này đo trên IP nhỏ và một người viết, nên chỉ là ước lượng thô cho IP công nghiệp."));
add(H3("6.2.3 Khi nào nên dùng, khi nào không"));
add(P("Kết quả ở Chương 5 cho một hướng dẫn thực tế. Bước đầu nên chạy constrained-random rút ngẫu nhiên bộ ràng buộc cho mỗi test (CRT knob ngẫu nhiên): baseline này không cần học, không có tham số, và trong kiểm định xác nhận 50 seed nó ngang phương pháp đề xuất trên UART tự viết, FIFO_OSS, CACHE_OSS, còn nhanh hơn có ý nghĩa trên UART_OSS. Phương pháp có mục tiêu đáng dùng khi bin khó đòi hỏi giữ một cấu hình cụ thể trong khi đưa thiết kế tới một trạng thái sâu, ví dụ flush khi cả 16 line của cache đều dirty, hay cờ almost-full bật ở một ngưỡng cụ thể của FIFO; đây là hai IP (FIFO và cache tự viết) mà phương pháp đề xuất hơn CRT knob ngẫu nhiên có ý nghĩa sau hiệu chỉnh Holm. Với loại bin này, cơ chế cắt tiền tố cho phép bắt đầu lại từ trạng thái sâu đã đạt mà không phải mô phỏng lại từ reset."));
add(P("Về chi phí, phần học và chọn mục tiêu xấp xỉ chi phí của Uniform v2 (Mục 5.6), còn tổng thời gian bị chi phối bởi phần Python tính coverage trên trace. Với thiết kế lớn chạy trên simulator thương mại, thời gian mô phỏng mỗi chu kỳ lớn hơn nhiều so với IP nhỏ trên Verilator, nên tỉ trọng chi phí học có thể giảm; đồ án chưa đo điều này. Khung hiện tại cũng chưa xử lý được trường hợp không mô phỏng được từng lô ngắn, ví dụ khi mỗi lần khởi động simulator mất nhiều phút; luồng UVM đã cho thấy chi phí khởi động làm chậm 15 đến 70 lần (Mục 5.2)."));
add(H3("6.2.4 Ứng dụng trong đào tạo"));
add(P("Toàn bộ khung chạy bằng công cụ mã nguồn mở, có script cài đặt và Makefile (thư mục sim/), và tái lập được theo seed. Vì vậy nó dùng được làm bài thực hành cho môn kiểm chứng thiết kế: sinh viên có thể viết coverage plan cho một IP, cấy lỗi, so sánh CRT với sinh test có hướng, và tự thấy vì sao coverage cao không đồng nghĩa với tìm được lỗi. Đây là đề xuất, chưa được thử với sinh viên."));
add(H2("6.3 Hướng phát triển"));
add(B("Suy ra ràng buộc cho bin chưa phủ mà không dựa vào thống kê của chính bin đó (Mục 5.10.4), ví dụ từ cấu trúc RTL hoặc bằng BMC, để việc chọn mục tiêu thật sự có tác dụng; và tìm IP có phần đuôi là chuỗi trạng thái dài, nơi đồ thị phụ thuộc có thể mang thông tin."));
add(B("Tự học đồ thị phụ thuộc từ trace: bin nào luôn xuất hiện trước bin nào."));
add(B("Kết hợp: chạy CRT knob ngẫu nhiên trước, chỉ chuyển sang sinh test có mục tiêu cho phần đuôi, và đo xem cách phối hợp này có nhanh hơn từng phương pháp riêng không."));
add(B("Dùng BMC/SMT, mô hình đã có sẵn ở phần formal, để sinh tiền tố cho các bin khó, theo tinh thần của [3]."));
add(B("Áp dụng cho IP lớn hơn như bộ điều khiển AXI hay cache nhiều cấp; chạy môi trường UVM trên Questa; giữ simulator UVM chạy thường trú giữa các lô để giảm chi phí khởi động."));
add(B("Chứng minh không giới hạn 2 bin unreachable của icache Ibex: khung sv2v + PDR đã có (formal/cache_oss.sh) nhưng PDR không hội tụ; cần thêm bất biến phụ trợ về bộ đệm nạp hoặc dùng công cụ k-induction có bất biến; thêm nhánh UVM cho UART_OSS và CACHE_OSS."));
add(B("Đánh giá bằng lỗi thật từ lịch sử sửa lỗi của các IP mã nguồn mở, tăng số seed và so sánh với mã nguồn gốc của RFUZZ và DirectFuzz."));

// ===== TÀI LIỆU THAM KHẢO
add(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("7. TÀI LIỆU THAM KHẢO")], pageBreakBefore: true }));
const refs = [
  "[1] K. Laeufer, J. Koenig, D. Kim, J. Bachrach, K. Sen, \"RFUZZ: Coverage-Directed Fuzz Testing of RTL on FPGAs,\" in Proc. IEEE/ACM Int. Conf. Computer-Aided Design (ICCAD), San Diego, CA, 2018. doi:10.1145/3240765.3240842. Mã nguồn: https://github.com/ekiwi/rfuzz.",
  "[2] S. Canakci, L. Delshadtehrani, F. Eris, M. B. Taylor, M. Egele, A. Joshi, \"DirectFuzz: Automated Test Generation for RTL Designs using Directed Graybox Fuzzing,\" in Proc. 58th ACM/IEEE Design Automation Conf. (DAC), 2021.",
  "[3] D. Luo, T. Li, L. Chen, H. Zou, M. Shi, \"Grammar-based fuzz testing for microprocessor RTL design,\" Integration, the VLSI Journal, vol. 86, pp. 64–73, 2022. doi:10.1016/j.vlsi.2022.05.001.",
  "[4] S. Fine, A. Ziv, \"Coverage directed test generation for functional verification using Bayesian networks,\" in Proc. 40th Design Automation Conf. (DAC), 2003.",
  "[5] J. Hur, S. Song, D. Kwon, E. Baek, J. Kim, B. Lee, \"DifuzzRTL: Differential Fuzz Testing to Find CPU Bugs,\" in Proc. IEEE Symp. Security and Privacy (S&P), 2021.",
  "[6] T. Trippel, K. G. Shin, A. Chernyakhovsky, G. Kelly, D. Rizzo, M. Hicks, \"Fuzzing Hardware Like Software,\" in Proc. 31st USENIX Security Symp., 2022.",
  "[7] W. Snyder, \"Verilator,\" https://www.veripool.org/verilator/.",
  "[8] C. Wolf, \"Yosys Open SYnthesis Suite,\" https://yosyshq.net/yosys/.",
  "[9] A. Vargha, H. D. Delaney, \"A critique and improvement of the CL common language effect size statistics of McGraw and Wong,\" Journal of Educational and Behavioral Statistics, vol. 25, no. 2, pp. 101–132, 2000.",
  "[10] ICSLab, Trường ĐH Bách khoa – ĐHQG TP.HCM, \"Danh mục đề tài luận văn thạc sĩ 2026,\" đề tài M19.",
  "[11] IEEE, \"IEEE Standard for Universal Verification Methodology Language Reference Manual,\" IEEE Std 1800.2-2020. Thư viện dùng trong đồ án: https://github.com/verilator/uvm.",
  "[12] C. Ioannides, K. I. Eder, \"Coverage-directed test generation automated by machine learning – a review,\" ACM Transactions on Design Automation of Electronic Systems, vol. 17, no. 1, 2012.",
  "[13] C. Bennett, K. Eder, \"Review of machine learning for micro-electronic design verification,\" arXiv:2503.11687, 2025.",
  "[14] R. Gal, E. Haber, A. Ziv, \"Using DNNs and smart sampling for coverage closure acceleration,\" in Proc. ACM/IEEE Workshop on Machine Learning for CAD (MLCAD), 2020.",
  "[15] W. Hughes, S. Srinivasan, R. Suvarna, M. Kulkarni, \"Optimizing design verification using machine learning: Doing better than random,\" arXiv:1909.13168, 2019.",
  "[16] Z. Zhang, B. Szekely, P. Gimenes, G. Chadwick, H. McNally, J. Cheng, R. Mullins, Y. Zhao, \"LLM4DV: Using large language models for hardware test stimuli generation,\" arXiv:2310.04535, 2023.",
  "[17] C. Chen, R. Kande, N. Nguyen, F. Andersen, A. Tyagi, A.-R. Sadeghi, J. Rajendran, \"HyPFuzz: Formal-assisted processor fuzzing,\" in Proc. 32nd USENIX Security Symp., 2023.",
];
refs.forEach((r) => add(new Paragraph({ children: [new TextRun(r)], alignment: AlignmentType.JUSTIFIED, indent: { left: mm(8), hanging: mm(8) } })));

// ===== PHỤ LỤC
add(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("8. PHỤ LỤC")], pageBreakBefore: true }));
add(H2("A. Mã nguồn và cách chạy"));
add(P("Mã nguồn được lưu trong kho GitHub riêng của sinh viên (m19-coverage-closure). Cấu trúc thư mục:"));
add(CODE(["duts/{fifo,cache,uart}/   RTL (.v), harness Verilator, dut.py: coverage, scoreboard, knob",
  "duts/*_oss/               3 IP mã nguồn mở: RTL gốc (upstream/), lỗi cấy, wrapper, dut.py",
  "methods/strategies.py     CRT, CRT knob ngẫu nhiên, Uniform (v2, v3), RFUZZ, DirectFuzz, đề xuất",
  "core/                     runner, sim (Verilator/Icarus/ModelSim), bugeval, exp_full, plots",
  "uvm/                      môi trường UVM: agent, scoreboard SV, covergroup SV, crosscheck_uvm.py",
  "tb/                       tb_top.sv, io_*.svh, run_modelsim.do, crosscheck.py",
  "formal/                   run_formal.sh, pdr.sh, cache_oss.sh: chứng minh bin unreachable",
  "results/                  kết quả JSON, SUMMARY.md, STATS.md, hình"]));
add(P("Lệnh chạy chính:", { noIndent: true }));
add(CODE(["python core/exp_full.py 20 600000 \"\" 2000      # thí nghiệm chính (seed 2000-2019)",
  "APPEND=1 METHODS=CRT-RandKnob python core/exp_full.py 20 600000 \"\" 2000   # baseline CRT knob ngẫu nhiên",
  "M19_RESULTS=results/confirm50 METHODS=Proposed,Uniform-v3,Abl-noDiff,Uniform,CRT,CRT-RandKnob \\",
  "    python core/exp_full.py 50 600000 fifo 5000   # kiểm định xác nhận (tương tự cho 5 IP còn lại)",
  "python core/stats_confirm.py                      # bảng và kiểm định Holm của vòng xác nhận",
  "python core/tail_bins.py fifo,cache && python core/tail_report.py   # bin đuôi (Mục 5.10.2)",
  "python core/exp_mechanism.py 2                    # thí nghiệm cơ chế, seed 6000-6019 (Mục 5.10.3)",
  "cd sim && make wave IP=fifo && make wave-view IP=fifo   # dump waveform 1 test trên ModelSim (SIM=icarus nếu không có)",
  "python core/summarize.py && python core/plots.py",
  "bash formal/run_formal.sh",
  "python tb/crosscheck.py icarus 10",
  "python uvm/crosscheck_uvm.py 30 --bugs          # cần UVM_HOME, UVM_VERILATOR",
  "cd sim && make uvm-msim-all                      # UVM trên ModelSim SE/Questa",
  "cd sim && make uvm-msim-multiseed NS=20          # 6 phương pháp × 20 seed × 3 IP qua UVM trên ModelSim",
  "cd sim && make crosscheck SIM=modelsim           # testbench tb/ trên ModelSim, 36 lỗi cấy",
  "python uvm/run_closure_uvm.py fifo Proposed 2000 600000",
  "SIM_BACKEND=modelsim python core/exp_smoke.py uart 200000 3",
  "vsim -c -do \"do tb/run_modelsim.do fifo stim.txt trace.txt\""]));
add(H2("B. Trích mã chọn mục tiêu"));
add(CODE(["def pick_target(self):            # bản v3",
  "    U = [b for b in bins if b not in covered]",
  "    best, bv = None, -1",
  "    for b in U:",
  "        pb  = rng.beta(1, 1 + opp[b])          # opp[b] = n_b (near-miss)",
  "        val = 1 + len(desc[b] & set(U))        # giá trị mở khóa",
  "        v   = pb * val * 0.5 ** depth(b)       # phạt độ sâu trên đồ thị",
  "        if v > bv: best, bv = b, v",
  "    return best"]));
add(H2("C. Knob của bộ sinh stimulus"));
state.chapter = "PL";
add(table("Knob và các mức của từng IP",
  ["IP", "Knob (mức)"],
  [["FIFO", "p_push, p_pop {0,1; 0,3; 0,5; 0,7; 0,9}; p_flush {0; 0,002; 0,01; 0,05}; p_clr {0; 0,01; 0,05}; cfg {ngẫu nhiên theo test, theo chu kỳ, thấp, cao}; burst {0, 1}; len {100, 400, 1600}"],
   ["Cache", "p_req {0,3; 0,6; 0,9}; hold {1, 4, 16}; p_we {0,1; 0,3; 0,6; 0,9}; addr {uniform, local, conflict, seq}; p_ack {0,15; 0,4; 0,8; 1}; p_flush, p_inv {0; 0,003; 0,02}; len {200, 800, 2000}"],
   ["UART", "cfg_mode {keep, once, often}; div {ngẫu nhiên, 0–3}; par {ngẫu nhiên, 0–2}; fmt {ngẫu nhiên, 4 định dạng}; p_tx {0; 0,01; 0,05; 0,3}; rx_mode {idle, frames, noisy, random}; p_err {0; 0,1; 0,4}; p_rd {0,005; 0,05; 0,5}; p_clr {0; 0,002; 0,02}; len {500, 2000, 6000}"]],
  [18, 127], { size: 20, alignLeft: [1] }));

add(H2("D. Chi tiết các lần chạy trên ModelSim"));
add(P("Phụ lục này giữ nguyên chi tiết các lần chạy môi trường UVM trên ModelSim SE-64 2020.4 được tóm tắt ở Bảng 5-2."));
add(P("Môi trường UVM trên ModelSim SE-64 2020.4 (12/12/2026, lệnh make uvm-msim-all): với mỗi IP FIFO, cache và UART, Python sinh 50 test (nửa knob mặc định, nửa knob ngẫu nhiên), ModelSim chạy m19_file_test và ghi trace, kết quả scoreboard và danh sách bin coverage; uvm/check_uvm_out.py so ba thứ này với luồng Python. Cả ba IP đạt: scoreboard SystemVerilog báo cùng chu kỳ lỗi như Python (không test nào lệch ở bản đúng), danh sách bin SystemVerilog trùng Python ở từng test, và trace của ModelSim trùng từng bit với Verilator. Lần chạy này chỉ dùng bản đúng; các bản lỗi cấy được kiểm ở lần chạy dưới đây. Để chạy được trên ModelSim cần bốn chỉnh sửa không đổi chức năng: đổi tên hàm check() của scoreboard thành ref_check() vì trùng hàm có sẵn của uvm_component trong UVM 1.2; chạy vsim với -nodpiexports vì bản cài không kèm trình biên dịch C cho DPI; khai báo biến tsh_full trong uart.v trước khi dùng (trace Verilator trước và sau khi sửa trùng nhau); và in thông báo log bằng tiếng Việt không dấu cho cửa sổ Transcript."));
add(P("Phương pháp đề xuất điều khiển môi trường UVM chạy trên ModelSim SE-64 2020.4 (lệnh make uvm-msim-closure-all, seed 2000, ngân sách 600.000 chu kỳ): mỗi lô test là một lần chạy vsim, coverage của lô lấy từ coverage collector SystemVerilog. Cả ba IP đạt 100% bin reachable (FIFO 161/161 tại chu kỳ 265.266; cache 64/64 tại 198.008; UART 63/63 tại 280.711), đường coverage trùng hệt khi chạy cùng seed trên luồng Verilator gốc. Thời gian 78 s, 43 s và 36 s, so với dưới 1 s trên luồng gốc. Lần chạy này chỉ có phương pháp đề xuất với một seed; lần chạy nhiều seed ở mục dưới mở rộng sang các baseline."));
add(P("Thí nghiệm nhiều seed qua UVM (lệnh make uvm-msim-multiseed, script uvm/run_multiseed_uvm.py; ngân sách 600.000 chu kỳ): phương pháp đề xuất và 5 baseline (CRT, CRT-RandKnob, Uniform v2, RFUZZ, DirectFuzz) cho 3 IP FIFO, cache và UART, mỗi lô test là một lần chạy UVM và coverage lấy từ coverage collector SystemVerilog. Với mỗi lần chạy, script chạy lại cùng seed trên luồng Verilator gốc và so toàn bộ đường coverage (số chu kỳ và số bin phủ sau từng test), rồi so số chu kỳ tới 100% và số bin phủ cuối với số liệu của thí nghiệm chính (Mục 5.3). Trên Verilator 5.054, bản đầy đủ 20 seed (2000-2019, 360 lần chạy, 1,67 giờ mô phỏng UVM với 4 luồng song song) cho đường coverage trùng luồng gốc 360/360 và trùng số liệu thí nghiệm chính 360/360. Trên ModelSim SE-64 2020.4 (13/12/2026, lệnh make uvm-msim-multiseed NS=20 JOBS=4, 4 luồng song song sau khi đã chạy bản rút gọn 2 seed), bản đầy đủ 20 seed (2000-2019, 6 phương pháp × 20 seed × 3 IP = 360 lần chạy) cho MULTISEED_RESULT: PASS: đường coverage trùng luồng Verilator gốc 360/360, số chu kỳ tới 100% và số bin phủ cuối trùng số liệu thí nghiệm chính 360/360 (bằng đúng bảng của UVM-Verilator). Vì đường coverage trùng hệt, toàn bộ bảng kết quả 20 seed của 6 phương pháp này trên ba IP tự viết lặp lại đúng khi dùng ModelSim làm simulator. Cộng dồn thời gian của từng lần chạy là 88,09 giờ (không phải thời gian chờ thực tế, vì các lần chạy song song); trong đó 4 lần chạy RFUZZ trên cache (seed 2015-2018) mỗi lần mất khoảng 15,6 giờ, trong khi các lần RFUZZ trên cache khác chỉ khoảng 11 phút, nhiều khả năng do máy bị tạm dừng giữa chừng; 356 lần còn lại mất 25,6 giờ. Bản rút gọn 2 seed (make uvm-msim-multiseed-quick, 36/36 trùng) chạy trước đó cho cùng kết luận."));
add(P("Đêm 30 rạng 31/12/2026, baseline chính Uniform v3 được chạy bổ sung trên ModelSim với cùng lệnh (thêm Uniform-v3 vào MS_METHODS, 4 luồng): 3 IP × 20 seed = 60 lần chạy, đường coverage trùng luồng Verilator gốc 60/60 và trùng số liệu thí nghiệm chính 60/60. Như vậy trên ModelSim có tổng cộng 7 phương pháp, 420 lần chạy, trùng 420/420. 60 lần chạy này cộng dồn 22,7 giờ, trong đó 4 lần trên UART (seed 2004, 2005, 2006, 2008) mỗi lần khoảng 4,4 giờ, cũng nhiều khả năng do máy tạm dừng; 56 lần còn lại mất 5,1 giờ. Cùng dịp này, bộ kiểm chéo testbench tb/ (make crosscheck SIM=modelsim) cho trace ModelSim trùng Verilator ở bản đúng và 36/36 bản lỗi cấy."));
add(P("Lỗi cấy và phần trăm covergroup trên ModelSim SE-64 2020.4 (lệnh make uvm-msim-bugs): cùng bộ 30 test như kiểm chéo trên Verilator, cho 3 IP × (bản đúng + 12 bản lỗi cấy) = 39 biến thể. Ở cả 39 biến thể, trace của ModelSim trùng từng bit với Verilator, scoreboard SystemVerilog báo cùng chu kỳ lỗi như scoreboard Python, và danh sách bin SystemVerilog trùng Python ở từng test. Cùng 7 lỗi như trên Verilator (FIFO 6, 9, 10; cache 9, 10, 11; UART 11) không bị bộ test này kích hoạt. Phần trăm của từng covergroup do ModelSim in ra bằng đúng giá trị tính trước từ danh sách bin theo tên (uvm/cg_expect.py: trung bình coverage các coverpoint và cross, mỗi cái bằng số bin trúng chia số bin, theo IEEE 1800): FIFO 100,0 / 100,0 / 53,1 / 92,3%, cache 100,0 / 100,0 / 92,0 / 83,3%, UART 97,0 / 100,0 / 100,0 / 100,0%. Đây là kiểm chéo môi trường, không phải thí nghiệm 20 seed."));

// ---------------------------------------------------------------- trang sơ bộ
const cover = [
  C("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", { run: { bold: true } }),
  C("TRƯỜNG ĐẠI HỌC BÁCH KHOA", { run: { bold: true } }),
  C("KHOA ĐIỆN – ĐIỆN TỬ", { run: { bold: true } }),
  C("---------------o0o---------------"),
  ...Array(3).fill(new Paragraph({ children: [] })),
  C("THỰC TẬP 2", { run: { bold: true, size: 32 } }),
  new Paragraph({ children: [] }),
  C("SINH STIMULUS HƯỚNG MỤC TIÊU ĐỂ ĐÓNG FUNCTIONAL COVERAGE CHO CÁC IP ĐIỀU KHIỂN", { run: { bold: true, size: 30 } }),
  C("(Goal-directed stimulus generation for functional coverage closure of control IPs)", { run: { italics: true } }),
  ...Array(3).fill(new Paragraph({ children: [] })),
  new Paragraph({ children: [new TextRun("SVTH: Đặng Phước Tiến")], indent: { left: mm(65) } }),
  new Paragraph({ children: [new TextRun("MSSV: 2470455")], indent: { left: mm(65) } }),
  new Paragraph({ children: [new TextRun("GVHD: PGS. TS. Trần Hoàng Linh")], indent: { left: mm(65) } }),
  ...Array(3).fill(new Paragraph({ children: [] })),
  C("TP. HỒ CHÍ MINH, THÁNG 12 NĂM 2026", { run: { bold: true } }),
];
const pre = [
  new Paragraph({ style: "PreTitle", children: [new TextRun("TÓM TẮT")] }),
  P("Đóng functional coverage là một trong những công việc tốn kém nhất của kiểm chứng thiết kế, vì phần đuôi gồm các bin khó cần những tổ hợp cấu hình và trạng thái hiếm. Đồ án nghiên cứu câu hỏi của đề tài M19: chọn mục tiêu và thay đổi ràng buộc stimulus theo các bin còn thiếu có rút ngắn thời gian đóng coverage hay không."),
  P("Đồ án xây dựng một khung kiểm chứng mở (Verilator, Icarus, Python), kèm môi trường SystemVerilog/UVM có scoreboard và covergroup do thuật toán điều khiển, và đánh giá trên sáu IP điều khiển: ba IP tự thiết kế (FIFO 32 phần tử có ngưỡng cấu hình, cache controller 2-way write-back, UART cấu hình được) và ba IP mã nguồn mở do người khác viết. Mỗi IP có scoreboard theo mô hình tham chiếu, coverage plan cố định trước thí nghiệm và 12 lỗi cấy giữ lại. Các bin unreachable được chứng minh bằng k-induction hoặc PDR, trừ 2 bin của icache Ibex mới có kết quả giới hạn độ sâu. Phương pháp đề xuất gồm ba thành phần: chọn bin mục tiêu bằng Thompson sampling theo điểm độ khó (xác suất đạt bin khi đã ở trạng thái tiền điều kiện, phạt theo độ sâu trên đồ thị phụ thuộc trạng thái) nhân với số bin được mở khóa; tái dùng tiền tố test cắt đúng tại chu kỳ đầu tiên chạm một bin nguồn đã phủ, tìm bằng tìm kiếm nhị phân trên trace; và bandit có chiết khấu phân bổ ngân sách giữa bốn toán tử sinh test."),
  P(`Ba IP mã nguồn mở là UART và axis_fifo của Alex Forencich (giấy phép MIT) và instruction cache của lõi Ibex (Apache-2.0). Các bộ seed đánh giá tách khỏi seed tinh chỉnh, và kết luận chính được kiểm lại bằng một vòng xác nhận 50 seed mới trên cả sáu IP, có phép so sánh chính và hiệu chỉnh Holm được chốt trước khi chạy.`),
  P(`Các phương pháp có mục tiêu đóng được coverage ở phần lớn seed, trong khi constrained-random dùng một bộ ràng buộc cố định và bản rút gọn của RFUZZ, DirectFuzz không đóng được ở seed nào. Nhưng khi so với một baseline constrained-random hợp lý hơn, rút ngẫu nhiên bộ ràng buộc cho từng test, phương pháp đề xuất chỉ nhanh hơn có ý nghĩa trên ${listIP(cfSig("crt", "CRT-RandKnob"))} tự viết, chậm hơn trên ${listIP(cfWorse("crt", "CRT-RandKnob"))} và ngang trên các IP còn lại. So với baseline chính chọn mục tiêu đều trên cùng bộ máy (Uniform v3), phương pháp đề xuất nhanh hơn có ý nghĩa trên ${listIP(cfSig("primary", "Uniform-v3"))}. Giả thuyết cốt lõi của đề tài, rằng chọn mục tiêu theo độ khó và quan hệ phụ thuộc trạng thái giúp đóng coverage nhanh hơn, không được xác nhận.`),
  P(`Đóng góp của đồ án gồm ba ý. **(1) Một khung đánh giá công bằng và tái lập được:** cùng simulator, cùng ngân sách, seed tinh chỉnh tách khỏi seed đánh giá, coverage plan chốt trước, bin unreachable có chứng minh hình thức; thí nghiệm 20 seed của 6 phương pháp trên 3 IP chạy lại qua môi trường UVM cho đường coverage trùng luồng gốc 360/360 trên cả Verilator 5.054 và ModelSim SE-64 2020.4, và baseline chính Uniform v3 trên ModelSim trùng 60/60. **(2) Một kết quả âm có thiết kế chốt trước và có giải thích cơ chế:** trong vòng 50 seed, Đề xuất ngang biến thể chọn mục tiêu đều trên cả sáu IP (A12 từ ${a2(Math.min(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))} đến ${a2(Math.max(...IP6.map((ip) => cft("noDiff", ip, "Abl-noDiff").a12)))}); phân tích mã cho thấy ở bản v3 mục tiêu không điều khiển việc sinh test, và một thí nghiệm bổ sung chốt trước (20 seed mới) cho thấy kể cả khi mục tiêu điều khiển việc sinh test, chọn theo độ khó vẫn không nhanh hơn chọn đều trên IP nào; trên FIFO và cache, bin đuôi là lá của đồ thị với tiền điều kiện đã phủ từ sớm, nên đồ thị không mang thêm thông tin lúc cần chọn. **(3) Hai thành phần có hiệu quả đo được:** bandit chọn toán tử (so trực tiếp trên 50 seed, nhanh hơn có ý nghĩa sau Holm trên ${listIP(IP6.filter((ip) => { const t = CF.tests.find((x) => x.family === "bandit_posthoc" && x.ip === ip); return t.p_holm < 0.05 && t.a12 > 0.5; }))}) và cắt tiền tố đúng tại chu kỳ chạm bin nguồn (ablation trên cache, p = ${fmtP(stat("cache", "Abl-noPrefix").p)}).`),
  P("Đồ án cũng trình bày cách đưa khung này vào quy trình kiểm chứng thực tế (sinh test cho phần đuôi, gợi ý ràng buộc, danh sách loại trừ có chứng minh hình thức), công sức tích hợp đo được cho một IP mới (khoảng 160–250 dòng Python), và hướng dẫn khi nào nên dùng hoặc không nên dùng sinh test có mục tiêu thay cho constrained-random."),
  new Paragraph({ style: "PreTitle", children: [new TextRun("MỤC LỤC")], pageBreakBefore: true }),
  new TableOfContents("MỤC LỤC", { hyperlink: true, headingStyleRange: "1-2" }),
  new Paragraph({ style: "PreTitle", children: [new TextRun("DANH SÁCH HÌNH MINH HỌA")], pageBreakBefore: true }),
  new TableOfContents("Hình", { hyperlink: true, stylesWithLevels: [new StyleLevel("FigCaption", 1)] }),
  new Paragraph({ style: "PreTitle", children: [new TextRun("DANH SÁCH BẢNG SỐ LIỆU")], pageBreakBefore: true }),
  new TableOfContents("Bảng", { hyperlink: true, stylesWithLevels: [new StyleLevel("TabCaption", 1)] }),
];

const pageProps = { page: { size: { width: mm(210), height: mm(297) }, margin: { left: mm(40), right: mm(25), top: mm(40), bottom: mm(25), footer: mm(12) } } };
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT] })] })] });

const doc = new Document({
  creator: "Đặng Phước Tiến", title: "Thực tập 2 – M19: Sinh stimulus hướng mục tiêu để đóng functional coverage",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 26 }, paragraph: { spacing: { before: 120, after: 120, line: LINE, lineRule: LineRuleType.AUTO } } } },
    paragraphStyles: [
      // mục lục: giãn dòng gọn để vừa hai trang
      { id: "TOC1", name: "toc 1", basedOn: "Normal", next: "Normal", paragraph: { spacing: { before: 0, after: 40, line: 320 } } },
      { id: "TOC2", name: "toc 2", basedOn: "Normal", next: "Normal", paragraph: { indent: { left: 240 }, spacing: { before: 0, after: 40, line: 320 } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, allCaps: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, italics: true }, paragraph: { spacing: { before: 180, after: 100 }, keepNext: true, outlineLevel: 2 } },
      { id: "FigCaption", name: "FigCaption", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 24, italics: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 } } },
      { id: "TabCaption", name: "TabCaption", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 24, italics: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 200, after: 60 }, keepNext: true } },
      { id: "PreTitle", name: "Prelim Title", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 28, bold: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360 } } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(5) } } } },
      { level: 1, format: LevelFormat.BULLET, text: "o", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(18), hanging: mm(5) } } } }] },
    { reference: "nv", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(6) } } } }] },
  ] },
  sections: [
    { properties: { ...pageProps }, children: cover },
    { properties: { ...pageProps, type: SectionType.NEXT_PAGE, page: { ...pageProps.page, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
      footers: { default: footer }, children: pre },
    { properties: { ...pageProps, type: SectionType.NEXT_PAGE, page: { ...pageProps.page, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
      footers: { default: footer }, children: body.map((x, i) => (i === 0 && x instanceof Paragraph ? x : x)) },
  ],
});
Packer.toBuffer(doc).then((buf) => {
  const out = process.argv[2] || path.join(HERE, "BaoCao_DoAn2_M19.docx");
  fs.writeFileSync(out, buf); console.log("wrote", out);
});
