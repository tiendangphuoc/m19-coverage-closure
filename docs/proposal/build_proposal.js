// Sinh đề cương Luận văn (.docx), cùng định dạng báo cáo Đồ án 2. Chạy: node docs/proposal/build_proposal.js <out.docx>
const L = require("./lib.js"); const { D, fs, path, mm, P, C, H1, H2, H3, B, N, EQ, state, figure, table, vn, fmtP, FONT, LINE } = L;
const { Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, NumberFormat, TableOfContents, StyleLevel, LineRuleType, LevelFormat, SectionType } = D;
const S = JSON.parse(fs.readFileSync(path.join(__dirname, "../../results/hybrid/stats.json")));
const G = { ...require("./text.js"), bugs: JSON.parse(fs.readFileSync(path.join(__dirname, "../../results/hybrid/bugs_summary.json"))) };
const IPS = ["fifo", "cache", "uart", "uart_oss", "axi_cdma"], UP = (x) => x.toUpperCase();
const NM = { "CRT-RandKnob": "CRT knob ngẫu nhiên", "Uniform-v3": "Uniform v3 (Đồ án 2)", Proposed: "Đề xuất (Đồ án 2)", HyCov: "**HyCov**", "HyCov-v3": "HyCov, nền là bộ sinh Đồ án 2", "HyCov-TS": "HyCov-TS (lịch học được)", "HyCov-RandState": "Bỏ đồ thị (trạng thái bất kỳ)", "HyCov-Reset": "Bỏ gieo (từ reset)" };
const row = (ip, m) => S.rows[ip][m], k = (ip, x) => (x > S.budget[ip] ? "không đạt" : `${vn((x / 1000).toFixed(0))}k`);
const cell = (ip, m) => `${row(ip, m).n100}/30 · ${k(ip, row(ip, m).med)}`;
const T = (f, ip, b) => S.tests.find((t) => t.family === f && t.ip === ip && (!b || t.b === b)); const tt = (t) => `${fmtP(t.p_holm)} · ${vn(t.a12.toFixed(2))}`;
const sp = (ip, m) => vn((Math.min(row(ip, m).med, S.budget[ip]) / row(ip, "HyCov").med).toFixed(1)), ge = (ip, m) => (row(ip, m).med > S.budget[ip] ? "hơn " : "") + sp(ip, m);
const s2 = (x) => vn(x.toFixed(2)); const body = []; const add = (...xs) => xs.forEach((x) => (x && x.nodes ? body.push(...x.nodes) : Array.isArray(x) ? body.push(...x) : body.push(x)));

// ================================================================= 1
state.chapter = 1;
add(H1("1. Đặt vấn đề"));
add(H2("1.1 Từ Đồ án 2 tới luận văn"));
add(P("Trong kiểm chứng thiết kế số, coverage plan là danh sách các tình huống (gọi là bin) mà bộ test phải tạo ra được ít nhất một lần. Sinh test ngẫu nhiên phủ rất nhanh phần lớn bin, nhưng vài bin cuối cùng tốn phần lớn thời gian. Đồ án 2 [11] (đề tài M19 [12]) đã dựng một khung kiểm chứng mở và so sánh công bằng nhiều cách sinh test trên sáu IP điều khiển để rút ngắn phần đuôi này."));
add(P("Kết luận quan trọng nhất của Đồ án 2 là một kết quả âm: việc chọn bin mục tiêu theo độ khó và đồ thị phụ thuộc không làm coverage đóng nhanh hơn. Báo cáo Đồ án 2 cũng chỉ ra nguyên nhân: thuật toán học ràng buộc từ các lần đã chạm bin, nên với bin chưa chạm lần nào thì không có gì để học, và biết tên mục tiêu cũng không giúp sinh được test. Luận văn bắt đầu từ đúng nguyên nhân này."));
add(H2("1.2 Hạn chế của Đồ án 2 và cách luận văn xử lý"));
add(table("Hạn chế của Đồ án 2 và hướng xử lý", ["Hạn chế", "Bằng chứng trong Đồ án 2", "Luận văn làm gì", "Hiện trạng"], [
  ["Biết bin nào còn thiếu nhưng không biết cách tạo ra nó", "Thí nghiệm cơ chế (Mục 5.10): chọn mục tiêu không có tác dụng", "Dùng bộ giải SAT tính ra chuỗi input dẫn tới bin", "Đã chạy thử trên 5 IP"],
  ["Chỉ hơn CRT knob ngẫu nhiên trên hai IP tự viết", "Kiểm định 50 seed: ngang hoặc kém trên các IP còn lại", "So lại với đúng baseline mạnh nhất đó", "Đã chạy thử, có số đo"],
  ["IP nhỏ", "Tối đa 1.861 dòng, chưa có IP bus AXI có địa chỉ", "Thêm AXI DMA, sau đó icache và lõi RISC-V nhỏ", "AXI DMA đã chạy phần coverage"],
  ["Chỉ có lỗi cấy", "36 lỗi do người làm tự cấy", "Dùng lỗi thật trong lịch sử sửa lỗi của IP mã nguồn mở", "Kế hoạch"],
  ["Chỉ chạy bằng mô phỏng", "Chưa có phần cứng", "Đưa bộ sinh test, IP và khối đo coverage lên FPGA DE10-Standard", "Đã mô phỏng và ước lượng tài nguyên, chưa chạy board"]],
  [33, 40, 42, 30], { size: 20, alignLeft: [0, 1, 2, 3] }));
add(H2("1.3 Mục tiêu và câu hỏi nghiên cứu"));
add(P("**Mục tiêu:** xây dựng và đánh giá một phương pháp đóng functional coverage kết hợp mô phỏng ngẫu nhiên với kiểm tra mô hình có giới hạn (bounded model checking, BMC), trong đó việc chọn trạng thái xuất phát và chia công sức giữa hai bên được tự động hóa, toàn bộ bằng công cụ mã nguồn mở. Phương pháp được gọi tạm là **HyCov** (hybrid coverage)."));
add(B("**Câu hỏi 1.** Giao các bin còn thiếu cho BMC, xuất phát từ trạng thái mô phỏng đã đạt tới, có đóng coverage với ít chu kỳ mô phỏng hơn phương pháp của Đồ án 2 và CRT knob ngẫu nhiên không? Chương 4 đã có trả lời sơ bộ."));
add(B("**Câu hỏi 2.** Phần lợi đến từ đâu: từ bộ giải, từ việc gieo trạng thái, hay từ đồ thị phụ thuộc giữa các bin? Chương 4 đã có trả lời sơ bộ."));
add(B("**Câu hỏi 3.** Một bộ điều phối học được có chia công sức giữa mô phỏng và bộ giải tốt hơn một lịch cố định không? Mới có thử nghiệm nhỏ."));
add(B("**Câu hỏi 4.** Khi tính cả thời gian giải, phương pháp có lợi ở điều kiện nào, và FPGA thay đổi cán cân đó ra sao? Mới có phép tính và bản mô phỏng khung FPGA."));
add(B("**Câu hỏi 5.** Bộ test thu được có bắt lỗi tốt không, đặc biệt với lỗi thật? Mới có số đo trên lỗi cấy."));
add(H2("1.4 Phạm vi"));
add(P("Luận văn làm trên các IP điều khiển và một IP giao tiếp bus, với functional coverage do người dùng định nghĩa. Luận văn không nhằm thay thế công cụ thương mại, không chứng minh thiết kế đúng hoàn toàn, và không nhắm tới SoC hay vi xử lý cỡ lớn."));

// ================================================================= 2
state.chapter = 2;
add(H1("2. Công trình liên quan và điểm mới"));
add(H2("2.1 Những gì đã có"));
add(P("Phối hợp mô phỏng với formal **không phải ý tưởng mới**, và đề cương nói rõ điều này ngay từ đầu. Ho và cộng sự [1] đã kết hợp hai bên từ năm 2000: mô phỏng đưa thiết kế tới trạng thái sâu, các bộ máy hình thức tìm tiếp từ đó. HyPFuzz [2] dùng công cụ formal đưa bộ fuzzing vi xử lý vượt qua các điểm khó và có cơ chế lập lịch giữa hai bên. SymbFuzz [3] gọi bộ giải khi coverage của môi trường UVM ngừng tăng. Các phương pháp concolic [4], [5] giải ràng buộc dọc theo đường mô phỏng."));
add(P("Trong tháng 10 và tháng 12 năm 2026 có hai bài rất gần. Liu và cộng sự [6] dùng formal để loại bin không thể đạt rồi tối ưu Bayes tham số testbench. Gradus [7] nhắm đúng functional coverage: mô hình ngôn ngữ lớn đề xuất các điểm trung gian, mô phỏng đi các đoạn dễ, BMC cục bộ đi các đoạn khó. Hai bài này cho thấy hướng nghiên cứu đang được quan tâm, đồng thời buộc luận văn phải xác định thật hẹp phần đóng góp của mình."));
add(table("So sánh với các công trình gần nhất", ["Công trình", "Loại coverage", "Vai trò của formal", "Cách điều phối", "Công cụ"], [
  ["Ho và cộng sự 2000 [1]", "trạng thái, tín hiệu điều khiển", "tìm tiếp từ trạng thái mô phỏng", "luật cố định", "nội bộ"],
  ["HyPFuzz 2023 [2]", "coverage cấu trúc của vi xử lý", "sinh test tới điểm khó cho fuzzer", "so tốc độ tăng coverage của hai bên", "công cụ formal thương mại"],
  ["SymbFuzz 2025 [3]", "thanh ghi điều khiển", "giải ràng buộc khi coverage dừng", "ngưỡng dừng", "UVM và bộ giải SMT"],
  ["Liu 2026 [6]", "functional coverage của UVM", "loại bin không thể đạt", "tối ưu Bayes theo nhóm", "formal và UVM"],
  ["Gradus 2026 [7]", "functional coverage", "BMC cục bộ giữa các điểm trung gian", "mô hình ngôn ngữ lớn", "BMC thương mại và LLM"],
  ["Đồ án 2", "functional coverage", "chỉ chứng minh bin không thể đạt", "bandit trên ràng buộc", "mã nguồn mở"],
  ["**Luận văn**", "functional coverage", "sinh test tới bin còn thiếu, từ trạng thái mô phỏng", "đồ thị phụ thuộc và bandit, có tính chi phí giải", "mã nguồn mở"]],
  [28, 28, 34, 32, 23], { size: 19, alignLeft: [0, 1, 2, 3, 4] }));
add(H2("2.2 Phần luận văn đóng góp"));
add(P("Vì vậy luận văn không nhận \"kết hợp mô phỏng và BMC\" là của mình. Trong phạm vi các bài đã đọc, chưa thấy công trình nào làm đủ bốn điểm sau, và đây là phần đóng góp dự kiến:"));
add(B("**Dùng đồ thị phụ thuộc giữa các functional bin để chọn trạng thái gieo.** Đồ thị này có sẵn từ Đồ án 2, nơi nó không có tác dụng khi dùng để chọn mục tiêu. Luận văn dùng nó vào việc khác, và Chương 4 đo riêng tác dụng của nó."));
add(B("**Bộ điều phối học được có tính chi phí bộ giải:** chọn trạng thái xuất phát, độ lùi, độ sâu và thời điểm gọi bộ giải, tất cả quy về cùng một ngân sách thời gian."));
add(B("**Đánh giá có kiểm soát:** so với baseline ngẫu nhiên mạnh, phép so sánh chốt trước khi chạy, nhiều seed, có hiệu chỉnh thống kê, tách riêng tác dụng từng thành phần, và báo cáo cả trường hợp không cải thiện."));
add(B("**Một khối đo coverage dùng chung cho cả BMC và FPGA,** đã đối chiếu với hàm coverage phần mềm, trong một khung mở mà người khác chạy lại được."));
add(P("Khảo sát hiện tại chưa phải khảo sát hệ thống. Việc đầu tiên trong kế hoạch là khảo sát đầy đủ và theo dõi bài mới, vì các bài gần nhất vừa xuất hiện trong quý cuối năm 2026."));

// ================================================================= 3
state.chapter = 3;
add(H1("3. Phương pháp HyCov"));
add(H2("3.1 Ý tưởng"));
add(P("Mô phỏng ngẫu nhiên rẻ và đi sâu được, nhưng khó tạo đúng một tổ hợp hiếm. BMC tìm được đúng tổ hợp hiếm bằng cách giải ràng buộc, nhưng số bước nó nhìn xa được bị giới hạn. HyCov để mỗi bên làm phần mình giỏi: mô phỏng đưa IP tới một trạng thái sâu, gần bin cần tìm, rồi BMC giải nốt vài chục đến vài trăm chu kỳ cuối."));
add(figure("hycov.png", "Vòng lặp HyCov (cam: phần thêm mới so với Đồ án 2)", 145));
add(H2("3.2 Các bước"));
["Chạy bộ sinh ngẫu nhiên. Khi 10.000 chu kỳ liên tiếp không có bin mới, chuyển sang bộ giải.",
 "Với tối đa 8 bin còn thiếu, tìm trên đồ thị phụ thuộc tổ tiên gần nhất đã phủ. Ví dụ, bin \"cờ almost-full bật lên ở ngưỡng 23\" có tổ tiên là \"ngưỡng almost-full bằng 23\".",
 "Lấy một test đã chạm tổ tiên đó, cắt tại chu kỳ chạm rồi lùi δ chu kỳ, chạy lại phần đầu và đọc giá trị toàn bộ thanh ghi, bộ nhớ của RTL.",
 "Trải mạch logic ra K bước từ trạng thái cụ thể đó và hỏi bộ giải SAT: có chuỗi input nào làm bin bật lên không? Vì trạng thái đầu là hằng số, phần lớn mạch được rút gọn trước khi giải.",
 "Nếu có, ghép phần đầu với chuỗi input vừa tìm được thành một test mới và **mô phỏng lại trên RTL gốc**. Bin chỉ được tính khi hàm coverage của Đồ án 2 xác nhận.",
 "Nếu không, tăng K (32, 128, 256, 1024), tăng δ (0, 4, 16, 64) và cho bin đó tạm nghỉ trước khi thử lại."].forEach((x) => add(N(x, "nv")));
add(P("Mọi chu kỳ mô phỏng, kể cả chu kỳ chạy lại để đọc trạng thái, đều tính vào ngân sách, để phép so sánh với Đồ án 2 công bằng. Mạch được đổi sang dạng cổng AND và đảo bằng Yosys, giải bằng CaDiCaL, mô phỏng bằng Verilator [14]. Bin đã được Đồ án 2 chứng minh là không thể đạt thì không đưa cho bộ giải."));
add(H2("3.3 Kiểm tra tính đúng của công cụ"));
add(P("Bộ giải chỉ có ích khi nó hiểu bin giống hệt hàm coverage phần mềm. Vì vậy mỗi coverage plan được viết lại thành một khối Verilog, mỗi bin một dây tín hiệu, rồi đối chiếu bằng test ngẫu nhiên. Với FIFO, CACHE, UART (300 test mỗi IP) và AXI_CDMA (150 test), hai bên trùng hoàn toàn. Với UART_OSS có 1 trong 300 test lệch ở một bin, do cách tính mẫu cuối cùng của test. Lệch kiểu này không làm sai kết quả, vì mọi test đều được chấm lại bằng hàm coverage phần mềm."));

// ================================================================= 4
function ch4() {
state.chapter = 4;
add(H1("4. Kết quả thử nghiệm sơ bộ"));
add(H2("4.1 Thiết lập"));
add(P("Năm IP được dùng: FIFO, CACHE, UART tự viết ở Đồ án 2; UART_OSS mã nguồn mở của Đồ án 2; và AXI_CDMA là IP mới, một bộ AXI DMA mã nguồn mở 798 dòng [8]. Hai IP mã nguồn mở còn lại của Đồ án 2 chưa dùng: FIFO_OSS quá dễ (mọi phương pháp đóng ở khoảng 10 nghìn chu kỳ), CACHE_OSS cần thêm bước chuyển mã SystemVerilog."));
add(P("Cách đo giữ như Đồ án 2: 30 seed cho mỗi cặp phương pháp và IP, ngân sách 600.000 chu kỳ (UART_OSS 3.000.000), kiểm định Mann–Whitney hai phía, hiệu chỉnh Holm, và A12 [13] là xác suất HyCov nhanh hơn. Tham số được chỉnh trên seed 100 đến 107. Mã nguồn, danh sách phép so sánh chính và dự đoán được commit trước khi chạy seed đánh giá 7000 đến 7029."));
add(H2("4.2 Số chu kỳ để đóng coverage"));
add(table("Số seed đạt 100% bin (trên 30) và trung vị số chu kỳ tới 100%", ["Phương pháp"].concat(IPS.map(UP)), ["CRT-RandKnob", "Uniform-v3", "Proposed", "HyCov", "HyCov-v3"].map((m) => [NM[m], ...IPS.map((ip) => cell(ip, m))]), [35, 22, 22, 22, 22, 22], { size: 19, alignLeft: [0], keep: true }));
add(figure("closure.png", "Tỉ lệ seed đã đóng coverage theo số chu kỳ mô phỏng (30 seed)", 145));
add(table("So sánh chính: p hiệu chỉnh Holm (10 phép) và A12 của HyCov", ["HyCov so với"].concat(IPS.map(UP)), [["CRT knob ngẫu nhiên", ...IPS.map((ip) => tt(T("primary", ip, "CRT-RandKnob")))], ["Đề xuất (Đồ án 2)", ...IPS.map((ip) => tt(T("primary", ip, "Proposed")))]], [35, 22, 22, 22, 22, 22], { size: 19, alignLeft: [0], keep: true }));
add(P("Trong Bảng 4-1, \"không đạt\" nghĩa là quá nửa số seed chưa đóng coverage khi hết ngân sách.")); G.primary.forEach((x) => add(P(x)));
add(P("**Ví dụ cụ thể.** Bin *both_end4k* của AXI_CDMA cần một lệnh copy mà cả vùng nguồn và vùng đích cùng kết thúc đúng biên 4 KB. CRT knob ngẫu nhiên không chạm được bin này ở 17 trong 30 seed. HyCov đóng được ở cả 30 seed, trong đó 29 seed là nhờ bộ giải. Ở seed 7000, bộ giải bắt đầu từ trạng thái tại chu kỳ 4.717 của một test cũ và tìm ra chuỗi input tới bin trong 0,026 giây."));
add(H2("4.3 Phần lợi đến từ đâu"));
add(table("Bỏ từng thành phần: số seed đạt 100% (trên 30) · trung vị chu kỳ", ["Phiên bản"].concat(IPS.map(UP)), ["HyCov", "HyCov-RandState", "HyCov-Reset"].map((m) => [NM[m], ...IPS.map((ip) => cell(ip, m))]).concat([["p Holm · A12, so với bỏ đồ thị", ...IPS.map((ip) => tt(T("ablation", ip, "HyCov-RandState")))], ["p Holm · A12, so với bỏ gieo", ...IPS.map((ip) => tt(T("ablation", ip, "HyCov-Reset")))]]), [35, 22, 22, 22, 22, 22], { size: 19, alignLeft: [0], keep: true }));
G.ablation.forEach((x) => add(P(x)));
add(table("Lịch học được (HyCov-TS) so với lịch cố định (HyCov)", ["Đại lượng"].concat(IPS.map(UP)), [
  ["Chu kỳ, lịch cố định", ...IPS.map((ip) => k(ip, row(ip, "HyCov").med))], ["Chu kỳ, lịch học được", ...IPS.map((ip) => k(ip, row(ip, "HyCov-TS").med))], ["p Holm · A12 (chu kỳ)", ...IPS.map((ip) => tt(T("ts_cycles", ip)))],
  ["Giây giải, lịch cố định", ...IPS.map((ip) => s2(row(ip, "HyCov").tf))], ["Giây giải, lịch học được", ...IPS.map((ip) => s2(row(ip, "HyCov-TS").tf))], ["p Holm · A12 (giây giải)", ...IPS.map((ip) => tt(T("ts_formal", ip)))]], [35, 22, 22, 22, 22, 22], { size: 19, alignLeft: [0], keep: true }));
G.ts.forEach((x) => add(P(x)));
add(H2("4.4 Thời gian thật"));
add(P("Ít chu kỳ hơn chưa chắc nhanh hơn, vì bộ giải cũng tốn thời gian. Các IP ở đây mô phỏng rất nhanh trên Verilator, là điều kiện bất lợi nhất cho HyCov."));
const kk = (x) => (x >= 1e6 ? `${vn((x / 1e6).toFixed(1))} triệu` : x >= 1e3 ? `${Math.round(x / 1e3)} nghìn` : "không có");
add(table("Thời gian thật tới 100% (trung vị, giây) và tốc độ hòa vốn", ["Đại lượng"].concat(IPS.map(UP)), [
  ["CRT knob ngẫu nhiên", ...IPS.map((ip) => s2(row(ip, "CRT-RandKnob").w))], ["Đề xuất (Đồ án 2)", ...IPS.map((ip) => s2(row(ip, "Proposed").w))], ["HyCov, gồm thời gian giải", ...IPS.map((ip) => s2(row(ip, "HyCov").w))],
  ["Tốc độ hòa vốn so với CRT knob ngẫu nhiên (chu kỳ/giây)", ...IPS.map((ip) => kk(S.even[ip]["CRT-RandKnob"]))]], [35, 22, 22, 22, 22, 22], { size: 19, alignLeft: [0], keep: true }));
G.wall.forEach((x) => add(P(x)));
add(figure("breakeven.png", "Thời gian tới 100% theo tốc độ simulator, tính từ số chu kỳ và thời gian giải đã đo", 140));
add(H2("4.5 Khả năng bắt lỗi"));
add(table("Số lỗi cấy bắt được khi dừng ở lúc đóng coverage (trung bình trên 12 lỗi, 20 seed 7000–7019)", ["Phương pháp", "FIFO", "CACHE", "UART", "UART_OSS"], ["CRT-RandKnob", "Proposed", "HyCov"].map((m) => [NM[m], ...IPS.slice(0, 4).map((ip) => s2(G.bugs[ip][m]))]), [45, 25, 25, 25, 25], { size: 21, alignLeft: [0], keep: true }));
const X = (ip) => { const d = JSON.parse(fs.readFileSync(path.join(__dirname, `../../results/hybrid/bugs_extra_${ip}_tail512.json`))), f = (c) => d.runs.reduce((n, r) => n + Object.values(r.bugs).filter((v) => v !== null && (!c || v <= r.closed)).length, 0) / d.runs.length; return [f(true), f(false)]; }, B4 = IPS.slice(0, 4);
add(P(G.bugText[0]), P(G.bugText[1]));
add(table("Phép thử thăm dò: số lỗi cấy bắt được (trung bình trên 12 lỗi, 20 seed)", ["Cách chạy", "FIFO", "CACHE", "UART", "UART_OSS"], [["Đề xuất (Đồ án 2), dừng lúc đóng", ...B4.map((ip) => s2(G.bugs[ip].Proposed))], ["HyCov đuôi 512, dừng lúc đóng", ...B4.map((ip) => s2(X(ip)[0]))], ["HyCov đuôi 512, chạy tiếp cho bằng số chu kỳ trung vị của Đồ án 2", ...B4.map((ip) => s2(X(ip)[1]))]], [53, 22, 22, 22, 26], { size: 21, alignLeft: [0], keep: true }));
add(P(G.bugText[2]));
add(H2("4.6 Giới hạn của thử nghiệm sơ bộ"));
["Coverage plan của AXI_CDMA do người làm đề cương viết và IP này chưa có scoreboard.", "HyCov sinh test theo lô 5, các phương pháp của Đồ án 2 giữ lô 20 như cũ. Coverage được ghi sau từng test nên điều này không ảnh hưởng CRT knob ngẫu nhiên, nhưng phương pháp của Đồ án 2 cập nhật thống kê thưa hơn.", "Thời gian thật đo khi chạy ba tiến trình song song trên một máy ảo đám mây, chỉ nên đọc như độ lớn.", "Đường ở Hình 4-2 là phép tính từ số đo, chưa phải phép đo trên một simulator chậm.", "Mọi IP đều nhỏ; chưa có bằng chứng cho IP cỡ công nghiệp."].forEach((x) => add(B(x)));
}

// ================================================================= 5
function ch5() {
state.chapter = 5;
add(H1("5. Phần đề xuất mới cho luận văn"));
add(P("Chương 4 cho thấy hướng này làm được. Chương này nêu phần việc còn lại, mỗi phần gồm điều đã có, việc sẽ làm và tiêu chí để biết là đạt."));
add(H2("5.1 Bộ điều phối học được"));
add(P(`**Đã có.** HyCov hiện dùng một bảng cố định cho độ sâu K và độ lùi δ. Bản HyCov-TS thay bảng này bằng Thompson sampling trên 12 tổ hợp (K, δ), thưởng khi bộ giải tìm được bin và phạt theo thời gian đã tốn. Kết quả ở Bảng 4-4 là lẫn lộn${G.tsText}, nên hiện chưa thể nói bản học được tốt hơn.`));
add(P("**Sẽ làm.** Mở rộng quyết định từ (K, δ) sang bốn việc: chọn bin, chọn trạng thái gieo, chọn K và δ, và chọn lúc nào quay lại mô phỏng. Phần thưởng là số bin mới trên mỗi giây, tính chung cho hai bên. Thông tin đầu vào gồm khoảng cách trên đồ thị phụ thuộc, kích thước mạch sau rút gọn và lịch sử thời gian giải. Bandit được chọn trước học tăng cường sâu vì mỗi lần chạy chỉ có vài chục lần gọi bộ giải, quá ít dữ liệu cho mạng nơ-ron."));
add(P("**Tiêu chí đạt.** Tổng thời gian (mô phỏng cộng giải) thấp hơn lịch cố định trên đa số IP, p hiệu chỉnh Holm dưới 0,05. Nếu không đạt, luận văn báo cáo kết quả âm và giữ lịch cố định; các đóng góp khác không phụ thuộc vào phần này."));
add(H2("5.2 Mục tiêu trung gian cho chuỗi dài"));
add(P("**Vấn đề.** Trên UART tự viết, HyCov chỉ giảm chu kỳ khoảng 1,4 đến 1,5 lần và bộ giải tìm được lời giải ở 40 trong 295 lần gọi. Một khung truyền UART kéo dài rất nhiều chu kỳ, trong khi bin lại cần đổi cấu hình rồi mới truyền, nên chuỗi cần tìm dài hơn tầm nhìn của bộ giải."));
add(P("**Sẽ làm.** Chia đường đi thành các chặng: tự tìm các trạng thái trung gian từ vết mô phỏng và từ máy trạng thái của RTL, rồi giải từng chặng ngắn. Ý tưởng chia chặng đã có ở Gradus [7], nơi mô hình ngôn ngữ lớn đề xuất chặng. Luận văn thử cách suy ra chặng từ đồ thị phụ thuộc và vết mô phỏng, không cần mô hình ngôn ngữ, và so với chính HyCov không chia chặng."));
add(P("**Tiêu chí đạt.** Giảm có ý nghĩa số chu kỳ hoặc tổng thời gian trên UART và instruction cache của Ibex."));
add(H2("5.3 IP lớn hơn và lỗi thật"));
add(P("**Đã có.** AXI DMA mã nguồn mở của Alex Forencich [8] (798 dòng) đã chạy đủ vòng HyCov với 71 bin: các cách căn lề địa chỉ, độ dài burst, vượt biên 4 KB, nghẽn trên từng kênh AXI, và các mã lỗi trả về. IP này chưa có scoreboard nên hiện mới đo coverage, chưa đo bắt lỗi."));
add(P("**Sẽ làm.** (1) Viết scoreboard cho AXI DMA. (2) Đưa icache của Ibex vào luồng BMC qua sv2v. (3) Lõi RISC-V nhỏ như PicoRV32 hoặc Ibex là phần mở rộng, chỉ làm khi hai phần trên xong đúng hạn. (4) Tìm lỗi thật trong lịch sử commit của các IP: lấy bản trước khi sửa, chạy bộ test đã sinh và xem có phát hiện được không."));
add(P("**Tiêu chí đạt.** Ít nhất hai IP trên 700 dòng do người khác viết có đủ coverage và scoreboard, và ít nhất năm lỗi thật tái hiện được. Nếu lịch sử không đủ lỗi tái hiện được, bổ sung bằng lỗi cấy do công cụ tạo tự động và nói rõ."));
add(H2("5.4 Đưa lên FPGA DE10-Standard"));
add(P("**Vì sao cần.** Trên FPGA, IP nhỏ chạy vài chục triệu chu kỳ mỗi giây, còn môi trường UVM của Đồ án 2 chậm hơn luồng Verilator trực tiếp 15 đến 70 lần. Khi phần ngẫu nhiên gần như miễn phí, phần còn lại đáng để ý chính là các bin mà chạy ngẫu nhiên bao lâu cũng khó gặp, đúng chỗ của BMC."));
add(figure("fpga.png", "Khung FPGA: chạy ngẫu nhiên trên board, giải các bin còn thiếu bằng phần mềm", 145));
add(P("Điểm khó thường gặp là đọc trạng thái bên trong FPGA. Khung này tránh được: bộ sinh trên board là tất định theo seed, nên phần mềm chỉ cần seed và số chu kỳ, chạy lại đúng đoạn đó trong mô phỏng là có trạng thái để đưa cho bộ giải."));
add(P("**Đã có.** Khung RTL hoàn chỉnh cho AXI DMA đã chạy trong mô phỏng Verilator: 200 test với 562.500 chu kỳ cho bản đồ bin trùng với phần mềm ở cả 200 test; phát lại từ bộ nhớ đúng 50/50 test; bộ sinh trên chip phủ được 71/71 bin. Tài nguyên được ước lượng bằng Yosys cho họ Cyclone V như Bảng 5-1."));
add(table("Ước lượng tài nguyên Cyclone V bằng Yosys (chưa qua Quartus, chưa có tần số)", ["Khối", "ALUT", "Flip-flop", "Khối nhớ"], [
  ["FIFO", "60", "19", "8 MLAB"], ["CACHE", "332", "111", "16 MLAB"], ["UART", "166", "87", "16 MLAB"], ["UART_OSS", "199", "79", "0"], ["AXI_CDMA", "494", "251", "8 MLAB"],
  ["AXI_CDMA và khối đo coverage", "697", "226", "8 MLAB"], ["**Toàn khung FPGA với AXI_CDMA**", "**1.224**", "**622**", "**8 MLAB, 7 M10K**"], ["Chip 5CSXFC6D6 (DE10-Standard)", "41.910 ALM", "166.036", "5.570 Kb M10K"]],
  [62, 28, 25, 30], { size: 21, alignLeft: [0], keep: true }));
add(P("Mỗi ALM chứa được ít nhất một ALUT, nên toàn khung chiếm dưới 3% số ALM của chip trên DE10-Standard [9]. Luận văn dùng chính board này: bộ sinh ngẫu nhiên và IP chạy trên phần FPGA, còn phần chọn seed và đọc kết quả chạy trên lõi ARM có sẵn trong chip. **Chưa có gì được chạy trên board thật**, và con số sau Quartus có thể khác."));
add(P("**Tiêu chí đạt.** Khung chạy trên board DE10-Standard ở 50 MHz trở lên, bản đồ bin trùng với mô phỏng trên cùng seed, và có số đo tổng thời gian đóng coverage so với chạy hoàn toàn bằng mô phỏng."));
add(H2("5.5 Nhánh tùy chọn: mô hình ngôn ngữ lớn"));
add(P("Mô hình ngôn ngữ lớn có thể gợi ý coverage plan hoặc chặng trung gian. Đây là phần mở rộng, chưa có thử nghiệm và không nằm trong cam kết."));

// ================================================================= 6
state.chapter = 6;
add(H1("6. Kế hoạch thực hiện"));
add(H2("6.1 Đã chứng minh và chưa chứng minh"));
add(table("Hiện trạng từng phần", ["Nội dung", "Hiện trạng", "Bằng chứng"], [
  ["HyCov giảm chu kỳ đóng coverage trên 5 IP", "Đã đo", "Bảng 4-1, 4-2; seed chốt trước"],
  ["Gieo trạng thái và đồ thị phụ thuộc có ích", "Đã đo, tùy IP", "Bảng 4-3"],
  ["Lợi về thời gian thật", "Tính từ số đo, tùy tốc độ simulator", "Bảng 4-5, Hình 4-2"],
  ["Bộ điều phối học được tốt hơn lịch cố định", "Chưa", "Thử nghiệm nhỏ, kết quả lẫn lộn"],
  ["Chia chặng cho chuỗi dài", "Chưa làm", "Kế hoạch"], ["Bắt lỗi thật", "Chưa làm", "Mới có lỗi cấy (Bảng 4-6)"],
  ["Khung FPGA đúng chức năng", "Đúng trong mô phỏng", "200/200 test trùng"], ["Chạy trên board DE10-Standard", "Chưa làm", "Kế hoạch"]], [62, 40, 43], { size: 21, alignLeft: [0, 1, 2] }));
add(H2("6.2 Tiến độ"));
add(P("Tiến độ dưới đây giả định một học kỳ 20 tuần dành trọn cho luận văn. Số tuần sẽ chỉnh theo lịch của Khoa. Danh mục đề tài gốc dự trù 18 tháng cho M19; luận văn rút ngắn được vì khung kiểm chứng, baseline, công cụ thống kê và lõi HyCov đã có."));
add(figure("gantt.png", "Tiến độ dự kiến và các mốc M1 đến M5", 145));
add(table("Các mốc kiểm tra", ["Mốc", "Tuần", "Sản phẩm phải có", "Nếu không đạt"], [
  ["M1", "5", "Khảo sát đầy đủ; HyCov chạy được trên icache Ibex", "Bỏ icache, giữ AXI DMA là IP lớn chính"],
  ["M2", "10", "Bộ điều phối học được có số đo trên seed thử; scoreboard AXI DMA; bộ lỗi thật", "Giữ lịch cố định, báo cáo kết quả âm; bổ sung lỗi cấy tự động"],
  ["M3", "14", "Khung FPGA chạy trên board; chia chặng có số đo", "Báo cáo FPGA ở mức mô phỏng và kết quả Quartus"],
  ["M4", "16", "Đánh giá xác nhận trên seed mới, phép so sánh chốt trước", "Giảm số IP, không giảm số seed"],
  ["M5", "20", "Luận văn, mã nguồn, bản thảo bài báo", "Bài báo nộp sau bảo vệ"]], [13, 13, 64, 55], { size: 21, alignLeft: [2, 3] }));
add(H2("6.3 Rủi ro"));
add(table("Rủi ro chính và cách xử lý", ["Rủi ro", "Dấu hiệu", "Cách xử lý"], [
  ["Bộ giải quá chậm trên IP lớn", "Đa số lần gọi hết giới hạn", "Cắt mạch theo vùng ảnh hưởng của bin, chia chặng, giảm K"],
  ["Có bài báo mới trùng ý", "Khảo sát định kỳ hằng tháng", "Nhấn vào đánh giá có kiểm soát, tính chi phí và phần FPGA; so sánh trực tiếp nếu có mã nguồn"],
  ["Coverage đóng nhanh nhưng bắt lỗi kém", "Đã thấy ở Bảng 4-6", "Dùng phần ngân sách tiết kiệm được để chạy ngẫu nhiên tiếp sau khi đóng coverage"],
  ["Quartus không đạt tần số hoặc trục trặc board", "Sau tuần 10", "Giảm tần số; phần FPGA không chặn các phần khác"]], [42, 40, 63], { size: 21, alignLeft: [0, 1, 2] }));
add(H2("6.4 Sản phẩm bàn giao"));
["Luận văn và bản thảo một bài báo.", "Mã nguồn mở HyCov, khối đo coverage của các IP, script chạy lại toàn bộ thí nghiệm theo seed.", "Dữ liệu thô, bộ test đã sinh ở dạng file dùng được trong môi trường UVM của Đồ án 2.", "Project FPGA cho DE10-Standard kèm số đo trên board."].forEach((x) => add(B(x)));
}
function ch7() {
state.chapter = 7;
add(H1("7. Câu hỏi phản biện dự kiến"));
const q = (a, ...b) => { add(new Paragraph({ children: [new TextRun({ text: a, bold: true })], keepNext: true, spacing: { before: 200, after: 60 } })); b.forEach((x) => add(P(x))); };
q("1. Kết hợp mô phỏng với BMC đã có từ năm 2000, vậy cái gì là mới?", "Bản thân việc kết hợp không mới. Phần mới dự kiến là dùng đồ thị phụ thuộc giữa các functional bin để chọn trạng thái gieo, bộ điều phối học được có tính chi phí bộ giải, và một đánh giá có kiểm soát tách riêng tác dụng từng phần (Mục 2.2). Phần này đúng trong phạm vi các bài đã đọc và sẽ được kiểm lại bằng khảo sát hệ thống.");
q("2. Có cải thiện gì so với Đồ án 2 không?", `Có. Trên cùng ngân sách và cùng cách đo, số chu kỳ trung vị để đóng coverage giảm ${ge("fifo", "Proposed")} lần trên FIFO, ${ge("cache", "Proposed")} lần trên CACHE, ${ge("uart_oss", "Proposed")} lần trên UART_OSS và ${ge("axi_cdma", "Proposed")} lần trên AXI_CDMA. ${G.uartQA}`);
q("3. Sao không dùng BMC từ đầu cho mọi bin?", G.resetQA);
q("4. Bộ giải tốn thời gian, vậy có thật sự nhanh hơn không?", "Tùy tốc độ simulator. IP trong đề cương mô phỏng bằng Verilator rất nhanh nên về thời gian thật HyCov không phải lúc nào cũng thắng. Điểm hòa vốn được tính ở Bảng 4-5: simulator càng chậm, tức thiết kế càng lớn hoặc môi trường UVM càng nặng, HyCov càng lợi.");
q("5. IP công nghiệp lớn thì bộ giải có chịu nổi không?", "Chưa biết, và đây là rủi ro lớn nhất. AXI DMA có mạch lớn hơn bốn IP kia trong thử nghiệm và vẫn giải được, nhưng 798 dòng chưa phải cỡ công nghiệp. Vì vậy kế hoạch tăng kích thước theo bậc, có tiêu chí và phương án lùi ở từng mốc.");
q("6. Coverage đủ 100% có nghĩa là hết lỗi không?", `Không. ${G.bugQA}`);
q("7. Vì sao tin được chuỗi input do bộ giải sinh ra?", "Mọi chuỗi đều được mô phỏng lại trên RTL gốc, và bin chỉ được tính khi hàm coverage phần mềm xác nhận. Nếu bộ giải hoặc khối đo có lỗi, hậu quả là tốn thêm thời gian chứ không phải số liệu sai.");
q("8. Sao không dùng công cụ thương mại như JasperGold?", "Nếu trường có bản quyền thì nên so sánh thêm. Công cụ mở giúp người khác chạy lại được và cho phép đọc, ghi trạng thái RTL ở từng bước, là chỗ phương pháp cần can thiệp.");
q("9. Có đưa lên FPGA DE10 được không?", "Khung đã chạy đúng trong mô phỏng và ước lượng chiếm dưới 3% chip của DE10-Standard. Chưa chạy trên board, nên phần này nằm trong kế hoạch với tiêu chí ở Mục 5.4.");
q("10. Số liệu có bị chọn lọc không?", "Seed tinh chỉnh (100 đến 107) tách khỏi seed đánh giá (7000 đến 7029). Phương pháp, tham số và phép so sánh chính được commit trước khi chạy. Các trường hợp không cải thiện đều có trong Chương 4.");

add(H1("8. Tài liệu tham khảo"));
const refs = [
 "P.-H. Ho, T. Shiple, K. Harer, J. Kukula, R. Damiano, V. Bertacco, J. Taylor, J. Long, \"Smart simulation using collaborative formal and simulation engines,\" in Proc. IEEE/ACM Int. Conf. Computer-Aided Design (ICCAD), 2000, pp. 120–126.",
 "C. Chen, R. Kande, N. Nguyen, F. Andersen, A. Tyagi, A.-R. Sadeghi, J. Rajendran, \"HyPFuzz: Formal-assisted processor fuzzing,\" in Proc. 32nd USENIX Security Symp., 2023. arXiv:2304.02485.",
 "S. S. Miftah, A. Srivastava, H. Kim, S. Wei, K. Basu, \"SymbFuzz: Symbolic execution guided hardware fuzzing,\" in Proc. 58th IEEE/ACM Int. Symp. Microarchitecture (MICRO), 2025, pp. 1477–1490. doi:10.1145/3725843.3756131.",
 "Y. Lyu, P. Mishra, \"Scalable concolic testing of RTL models,\" IEEE Trans. Computers, vol. 70, no. 7, pp. 979–991, 2021.",
 "H. Witharana, A. Jayasena, P. Mishra, \"Incremental concolic testing of register-transfer level designs,\" ACM Trans. Design Automation of Electronic Systems, 2024.",
 "C. Liu, P. Mishra, D. K. Houngninou, M. Quinn, A. Tyagi, J. Hu, \"Formal-verification-guided Bayesian optimization for non-intrusive last-mile coverage closure,\" arXiv:2610.17449, 2026.",
 "N. Li, Y. Xu, Y. Liang, \"Gradus: Reaching hard-to-hit functional coverage targets via contract-guided waypoints,\" arXiv:2612.03410, 2026.",
 "A. Forencich, \"verilog-axi,\" commit 516bd5d, giấy phép MIT, https://github.com/alexforencich/verilog-axi.",
 "Terasic, \"DE10-Standard User Manual\"; Intel, \"Cyclone V Device Overview\".",
 "V. Mohan, \"What does 100% functional coverage guarantee? Measuring and achieving closure soundness in RTL verification,\" arXiv:2612.14358, 2026.",
 "Đặng Phước Tiến, \"Sinh stimulus hướng mục tiêu để đóng functional coverage cho các IP điều khiển,\" báo cáo Đồ án 2, Trường ĐH Bách khoa, ĐHQG TP.HCM, 12/2026.",
 "ICSLab, Trường ĐH Bách khoa, ĐHQG TP.HCM, \"Danh mục đề tài luận văn thạc sĩ 2026,\" đề tài M19.",
 "A. Vargha, H. D. Delaney, \"A critique and improvement of the CL common language effect size statistics of McGraw and Wong,\" J. Educational and Behavioral Statistics, vol. 25, no. 2, pp. 101–132, 2000.",
 "C. Wolf, \"Yosys Open SYnthesis Suite\"; A. Biere và cộng sự, \"CaDiCaL SAT Solver\"; W. Snyder, \"Verilator\"."];
refs.forEach((r, i) => add(new Paragraph({ children: [new TextRun(`[${i + 1}] ${r}`)], indent: { left: mm(10), hanging: mm(10) } })));
}

ch4(); ch5(); ch7();
const blank = (n) => Array(n).fill(0).map(() => new Paragraph({ children: [] })), who = (t) => new Paragraph({ children: [new TextRun(t)], indent: { left: mm(55) } });
const cover = [C("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", { run: { bold: true } }), C("TRƯỜNG ĐẠI HỌC BÁCH KHOA", { run: { bold: true } }), C("KHOA ĐIỆN – ĐIỆN TỬ", { run: { bold: true } }), C("---------------o0o---------------"), ...blank(3),
  C("ĐỀ CƯƠNG LUẬN VĂN THẠC SĨ", { run: { bold: true, size: 32 } }), ...blank(1),
  C("KẾT HỢP MÔ PHỎNG NGẪU NHIÊN VÀ KIỂM TRA MÔ HÌNH CÓ GIỚI HẠN ĐỂ ĐÓNG FUNCTIONAL COVERAGE CHO CÁC IP ĐIỀU KHIỂN", { run: { bold: true, size: 30 } }),
  C("(Hybrid random simulation and bounded model checking for functional coverage closure of control IPs)", { run: { italics: true } }), C("Phát triển từ Đồ án 2, đề tài M19"), ...blank(3),
  who("Học viên: Đặng Phước Tiến"), who("MSSV: 2470455"), who("GVHD: PGS. TS. Trần Hoàng Linh"), ...blank(3), C("TP. HỒ CHÍ MINH, THÁNG 12 NĂM 2026", { run: { bold: true } })];
const pre = [new Paragraph({ style: "PreTitle", children: [new TextRun("TÓM TẮT")] }), ...G.summary({ ge, row, S }).map((x) => P(x)),
  new Paragraph({ style: "PreTitle", children: [new TextRun("MỤC LỤC")], pageBreakBefore: true }), new TableOfContents("MỤC LỤC", { hyperlink: true, headingStyleRange: "1-2" })];
const page = { size: { width: mm(210), height: mm(297) }, margin: { left: mm(40), right: mm(25), top: mm(40), bottom: mm(25), footer: mm(12) } };
const footer = { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT] })] })] }) };
const hd = (id, name, run, paragraph) => ({ id, name, basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, ...run }, paragraph });
const doc = new Document({ creator: "Đặng Phước Tiến", title: "Đề cương luận văn: HyCov", features: { updateFields: true },
  styles: { default: { document: { run: { font: FONT, size: 26 }, paragraph: { spacing: { before: 120, after: 120, line: LINE, lineRule: LineRuleType.AUTO } } } }, paragraphStyles: [
    hd("Heading1", "Heading 1", { size: 28, bold: true, allCaps: true }, { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360 }, keepNext: true, outlineLevel: 0 }),
    hd("Heading2", "Heading 2", { size: 26, bold: true }, { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 }),
    hd("FigCaption", "FigCaption", { size: 24, italics: true }, { alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 } }),
    hd("TabCaption", "TabCaption", { size: 24, italics: true }, { alignment: AlignmentType.CENTER, spacing: { before: 200, after: 60 }, keepNext: true }),
    hd("PreTitle", "Prelim Title", { size: 28, bold: true }, { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360 } })] },
  numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(5) } } } }] },
    { reference: "nv", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(6) } } } }] }] },
  sections: [{ properties: { page }, children: cover },
    { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } }, footers: footer, children: pre },
    { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } }, footers: footer, children: body }] });
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(process.argv[2], b); console.log("wrote", process.argv[2]); });
