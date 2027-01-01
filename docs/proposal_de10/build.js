// Sinh đề cương luận văn hướng B (.docx), theo quy định trình bày luận văn thạc sĩ của trường. Chạy: node docs/proposal_de10/build.js <out.docx>
process.env.LV_FORMAT = "1"; process.env.FIG_DIR = require("path").join(__dirname, "fig");
const L = require("../proposal/lib.js"); const { D, fs, path, mm, P, C, H1, H2, H3, B, N, state, figure, table, vn, FONT, LINE } = L;
const { Document, Packer, Paragraph, TextRun, AlignmentType, Header, PageNumber, NumberFormat, TableOfContents, LineRuleType, LevelFormat, SectionType } = D;
const S = JSON.parse(fs.readFileSync(path.join(__dirname, "../../results/accel/summary.json"))); const T = require("./text.js")(S, vn);
const body = []; const add = (...xs) => xs.forEach((x) => (x && x.nodes ? body.push(...x.nodes) : Array.isArray(x) ? body.push(...x) : body.push(x))); const f1 = (x) => vn(x.toFixed(1));
const hy = (m, v) => S.hyb.filter((r) => r.mode === m && r.var === v);

state.chapter = 1; add(H1("1. Đặt vấn đề"));
add(H2("1.1 Bài toán"));
add(P("Khi kiểm chứng một thiết kế số, kỹ sư viết ra danh sách các tình huống mà bộ test phải tạo được, gọi là coverage plan. Mỗi tình huống là một bin. Test ngẫu nhiên phủ nhanh phần lớn bin, rồi dừng lại ở một số ít bin khó. Phần đuôi này thường tốn nhiều công nhất, vì phải viết test bằng tay cho từng bin."));
add(P("Có hai cách tăng tốc quen thuộc, và mỗi cách hụt một phần. **FPGA** chạy thiết kế ở tốc độ mạch thật, nhưng vẫn là thử ngẫu nhiên: một bin cần hai toán hạng 32 bit nhận đúng một cặp giá trị thì chạy nhanh hơn cũng không tới. **Bộ giải SAT** tính thẳng ra được cặp giá trị đó, nhưng quá tải khi phải nhìn xa hàng trăm chu kỳ trên cả một vi xử lý."));
add(P("Luận văn ghép hai bên theo đúng thế mạnh: FPGA tìm đường đi về mặt điều khiển, bộ giải chỉ điền phần dữ liệu còn thiếu, rồi FPGA xác nhận lại. Phần cứng là board DE10-Standard."));
add(H2("1.2 Từ Đồ án 2 tới luận văn"));
add(P("Đồ án 2 [1] thuộc đề tài M19 [2] và kết luận rằng chỉ chọn đúng bin mục tiêu thì coverage không đóng nhanh hơn: thuật toán biết bin nào còn thiếu nhưng không biết cách tạo ra nó. Bước thử tiếp theo ghép mô phỏng với bộ giải (gọi là HyCov) và giảm số chu kỳ trên cả 5 IP, ví dụ từ hơn 600 nghìn xuống 92 nghìn chu kỳ trên một bộ AXI DMA. Nhưng với IP nhỏ, mô phỏng đã rất nhanh nên về thời gian thật HyCov chưa chắc thắng."));
add(table("Hạn chế còn lại và cách luận văn xử lý", ["Hạn chế", "Luận văn làm gì", "Hiện trạng"], [
  ["Chỉ chạy bằng mô phỏng", "Đưa lõi xử lý, bộ sinh test và khối đo coverage lên DE10-Standard", "Thiết kế xong, đúng trong mô phỏng, chưa nạp board"],
  ["IP nhỏ, chạy ngẫu nhiên là gần đủ", "Dùng lõi RISC-V PicoRV32, khoảng 3.000 dòng Verilog, có nhân, chia và ngắt", "Đã chạy"],
  ["Bộ giải quá tải khi thiết kế lớn", "Giữ nguyên phần điều khiển mà FPGA đã tìm được, chỉ giải phần dữ liệu", "Đã chạy, có số đo"],
  ["Mới đo coverage, chưa chứng minh bắt lỗi trên thiết kế lớn", "So từng lệnh với một mô hình tham chiếu, dùng lỗi thật", "Kế hoạch"]], [48, 67, 40], { size: 21, alignLeft: [0, 1, 2], keep: true }));
add(H2("1.3 Mục tiêu và câu hỏi nghiên cứu"));
add(P("**Mục tiêu:** xây dựng và đánh giá trên board DE10-Standard một phương pháp đóng functional coverage trong đó FPGA và bộ giải SAT chia việc cho nhau qua các *điểm gần trúng*."));
add(B("**Câu hỏi 1.** Với cùng thời gian, phối hợp FPGA và bộ giải phủ được thêm bao nhiêu bin so với FPGA chạy ngẫu nhiên, và so với FPGA được lái về đúng loại lệnh nhưng không có bộ giải?"));
add(B("**Câu hỏi 2.** Chỉ giải phần dữ liệu thì bài toán nhỏ đi bao nhiêu, và khi nào cách này thất bại?"));
add(B("**Câu hỏi 3.** Khi nào thật sự cần bộ giải, khi nào chỉ cần chỉnh bộ sinh ngẫu nhiên là đủ?"));
add(B("**Câu hỏi 4.** Điểm gần trúng có rút tự động từ coverage plan được không, thay vì người viết tay?"));
add(B("**Câu hỏi 5.** Các test tìm được có giúp phát hiện lỗi thật của lõi xử lý không?"));
add(P("Chương 4 trả lời sơ bộ ba câu đầu; hai câu sau là việc của luận văn."));
add(H2("1.4 Phạm vi"));
add(P("Luận văn làm trên lõi RISC-V nhỏ và ít nhất một IP giao tiếp bus, với coverage plan do người dùng viết. Luận văn không chứng minh thiết kế đúng hoàn toàn và không nhắm tới vi xử lý cỡ lớn."));

state.chapter = 2; add(H1("2. Công trình liên quan và điểm mới"));
add(H2("2.1 Những gì đã có"));
add(P("**Kiểm chứng trên FPGA.** RFUZZ [3] đưa fuzzing có phản hồi coverage lên FPGA từ năm 2018. TurboFuzz [4] và Lyra [5] gần đây đưa cả vòng sinh test, chạy và so kết quả lên FPGA cho lõi RISC-V Rocket, tăng tốc hàng chục tới hàng nghìn lần so với phần mềm. Cả ba đều sinh test bằng ngẫu nhiên, đột biến hoặc mô hình sinh, không dùng bộ giải, và đo coverage cấu trúc chứ không phải coverage plan của người dùng."));
add(P("**Kết hợp mô phỏng và formal.** Ý tưởng có từ năm 2000 [6]. HyPFuzz [7] và BMCFuzz [8] kết hợp fuzzing với formal cho vi xử lý; một đơn sáng chế của cùng viện nghiên cứu với BMCFuzz [9] mô tả việc lưu trạng thái vi xử lý rồi xuất phát từ đó. Gradus [10] dùng các điểm trung gian để tới functional bin khó. Các công trình này chạy thiết kế bằng mô phỏng phần mềm."));
add(P("**Đưa trạng thái từ FPGA ra ngoài.** DESSERT [11] chụp trạng thái trên FPGA bằng chuỗi quét rồi phát lại trong mô phỏng để gỡ lỗi, không dùng bộ giải."));
add(table("So sánh với các công trình gần nhất", ["Công trình", "Chạy thiết kế bằng", "Bộ giải", "Coverage"], [
  ["RFUZZ 2018 [3]", "FPGA", "không", "cấu trúc (mux)"], ["TurboFuzz 2025 [4], Lyra 2025 [5]", "FPGA", "không", "cấu trúc (thanh ghi điều khiển)"],
  ["HyPFuzz 2023 [7]", "mô phỏng", "có, công cụ thương mại", "cấu trúc"], ["BMCFuzz 2025 [8]", "mô phỏng", "có, BMC", "cấu trúc"], ["Gradus 2026 [10]", "mô phỏng", "có, BMC cục bộ và LLM", "functional"],
  ["DESSERT 2018 [11]", "FPGA, chụp trạng thái", "không", "không nhắm coverage"], ["**Luận văn**", "**FPGA cỡ sinh viên**", "**có, chỉ giải phần dữ liệu**", "**functional**"]], [48, 35, 42, 30], { size: 21, alignLeft: [0, 1, 2, 3], keep: true }));
add(H2("2.2 Phần luận văn đóng góp"));
add(P("Từng mảnh riêng lẻ đều đã có người làm, và đề cương nói rõ điều đó. Trong các bài đã đọc, chưa thấy bài nào ghép FPGA với bộ giải cho functional coverage theo cách dưới đây. Đây là đóng góp dự kiến:"));
add(B("**Chia việc theo điều khiển và dữ liệu, qua điểm gần trúng.** Mỗi bin khó có thêm một điều kiện nới lỏng: đúng lệnh, đúng thứ tự, toán hạng vừa được nạp tự do, nhưng chưa cần đúng giá trị. FPGA tìm điều kiện nới lỏng này rất nhanh. Bộ giải giữ nguyên toàn bộ phần điều khiển và chỉ tìm giá trị ở vài chu kỳ có cấp dữ liệu."));
add(B("**Không cần quét trạng thái ra khỏi FPGA.** Test chạy thành từng phiên ngắn, mỗi phiên sinh hoàn toàn từ số phiên. Máy tính chỉ cần số phiên và số chu kỳ là dựng lại đúng trạng thái."));
add(B("**Một mạch ràng buộc dùng chung** cho FPGA, mô phỏng và bộ giải, nên bộ giải không thể đưa ra test sai giao thức."));
add(B("**Đánh giá có đối chứng mạnh,** gồm cả bộ sinh ngẫu nhiên được chỉnh tay và bộ sinh được lái, kèm những trường hợp bộ giải không có lợi."));
add(P("Khảo sát này chưa phải khảo sát hệ thống. Việc đầu tiên trong kế hoạch là khảo sát đầy đủ, đặc biệt các công cụ thương mại nhận trạng thái đầu từ mô phỏng hoặc từ máy giả lập phần cứng."));

state.chapter = 3; add(H1("3. Phương pháp"));
add(H2("3.1 Vòng lặp"));
add(figure("loop.png", "Chia việc giữa FPGA và máy tính (cam: phần có bộ giải tham gia)", 145));
add(P("Lấy một ví dụ. Bin *divovf_div, rồi mulh_min_min* đòi hai lệnh liền nhau: lệnh chia −2³¹ cho −1, rồi lệnh nhân cao −2³¹ với −2³¹. Bốn toán hạng 32 bit phải đúng cùng lúc. Với dữ liệu ngẫu nhiên đều, xác suất là một phần 2¹²⁸, nên tốc độ nào cũng vô ích."));
["FPGA chạy ngẫu nhiên và ghi lại số phiên, chu kỳ của mỗi bin mới. Phần lớn bin dễ được phủ ở bước này.",
 "Với bin còn thiếu, máy tính nạp xuống FPGA một bảng trọng số lệnh: một nửa là lệnh nạp bộ nhớ, còn lại là DIV và MULH. FPGA chạy tới khi gặp điểm gần trúng, tức là DIV rồi MULH liền nhau, với bốn toán hạng đều vừa được nạp từ bộ nhớ.",
 "Máy tính dựng lại đúng phiên đó, lấy trạng thái, và lần ngược xem bốn toán hạng được đọc vào ở chu kỳ nào.",
 "Bộ giải nhận toàn bộ phiên với mọi thứ giữ nguyên, trừ dữ liệu ở các chu kỳ đó, và tìm giá trị làm bin bật lên.",
 "Chuỗi tìm được nạp vào RAM trên FPGA và phát lại. Bin chỉ được tính khi khối đo coverage trên mạch thấy nó. Sau đó FPGA chạy ngẫu nhiên tiếp từ trạng thái mới này."].forEach((x) => add(N(x, "nv")));
add(P("Nếu bộ giải báo không có lời giải hoặc công thức quá lớn, vòng lặp bỏ qua và xin FPGA một điểm gần trúng khác. Xin lại rất rẻ, nên không cần cố giải một trường hợp khó."));
add(H2("3.2 Thiết kế trên FPGA"));
add(P("Một làn tăng tốc gồm bộ sinh ngẫu nhiên, mạch ràng buộc, lõi PicoRV32 [12], khối đo coverage, RAM phát lại và bảng nhật ký. Mỗi phiên bắt đầu bằng reset và dài tối đa 1.024 chu kỳ; phiên dừng sớm khi lõi rơi vào trạng thái trap. Máy tính điều khiển qua chính cáp USB nạp chip, bằng khối In-System Sources and Probes của Quartus, nên lần chạy đầu không cần Linux trên phần ARM của board."));
add(P("Hai chi tiết cần cho tính tất định. Thứ nhất, các thanh ghi của lõi đọc ra 0 sau reset nhờ bit hợp lệ. Thứ hai, mọi đầu vào được giữ bằng 0 trong lúc reset. Khi kiểm khung này, 2 trong 360 phiên đầu bị lệch so với mô hình của bộ giải; nguyên nhân là PicoRV32 vẫn chốt tín hiệu ngắt trong lúc reset. Sau khi sửa khung, 600 trên 600 phiên trùng từng chu kỳ."));
add(H2("3.3 Coverage plan"));
add(P("Kế hoạch có hai phần. **Phần gốc, 173 bin**, được viết và chốt trước khi đo: từng lệnh RV32IM và lệnh ngắt của PicoRV32, các giá trị biên của nhân, chia, cộng, trừ, so sánh, dịch, từng vị trí byte khi đọc ghi bộ nhớ, phụ thuộc giữa các lệnh liền nhau, ngắt từ sáu nguồn và ngắt tới khi lõi đang bận."));
add(P("**Phần chéo, 256 bin**, được thêm sau khi thấy bộ sinh ngẫu nhiên chỉnh tay phủ gần hết phần gốc chỉ trong khoảng một trăm triệu chu kỳ, tức vài giây trên FPGA. Phần này lấy 16 sự kiện biên số học và đòi mọi cặp có thứ tự xảy ra ở hai lệnh liền nhau. Đây là cách viết cross coverage thông thường, nhưng vì nó ra đời sau khi đã thấy một phần số liệu, đề cương báo cáo riêng hai phần."));

state.chapter = 4; add(H1("4. Kết quả thử nghiệm sơ bộ"));
add(H2("4.1 Cách đo"));
add(P("**Chưa có số nào trong chương này đo trên board.** Thiết kế dành cho FPGA được mô phỏng bằng Verilator [13], đúng tệp RTL sẽ nạp. Số chu kỳ là số đếm thật của thiết kế. Thời gian FPGA là số chu kỳ chia cho 50 MHz, tức là giá trị suy ra với giả định Quartus đạt tần số đó. Thời gian bộ giải CaDiCaL [14] đo thật trên một luồng của máy chủ. Thời gian truyền dữ liệu qua cáp chưa được tính."));
add(P("Có hai bộ sinh ngẫu nhiên. **Bộ sinh chỉnh tay** có sẵn danh sách giá trị biên (0, −1, −2³¹, 2³¹−1, số nhỏ), tập trung theo nhóm lệnh và dùng ít thanh ghi để dễ tạo phụ thuộc. **Bộ sinh đều** không có những hiểu biết đó. Ba cách chạy được so sánh: chỉ ngẫu nhiên; lái bộ sinh về đúng loại lệnh của bin còn thiếu nhưng không có bộ giải; và phương pháp đầy đủ."));
add(H2("4.2 Kiểm tra tính đúng"));
add(B("Khối đo coverage trên RTL của làn và trên mô hình của bộ giải trùng nhau ở từng chu kỳ trong 600 trên 600 phiên."));
add(B(T.confirm)); add(B("Script điều khiển board được chạy với toàn bộ thiết kế mức đỉnh, thay khối giao tiếp USB bằng bản giả. Kết quả 2.000 phiên trùng với mô phỏng, và 24 trên 24 chuỗi của bộ giải chạm đúng bin."));
add(H2("4.3 Số bin phủ được"));
add(table("Số bin phủ được theo cách chạy", ["Bộ sinh", "Cách chạy", "Số lần chạy", "Bin phủ (trên 429)", "Phần gốc (trên 173)", "Giây FPGA suy ra", "Giây giải"], T.main, [23, 42, 16, 22, 22, 17, 13], { size: 20, alignLeft: [0, 1], keep: true }));
add(figure("curve.png", "Số bin đã phủ theo thời gian; mỗi đường là một lần chạy", 150)); T.mainText.forEach((x) => add(P(x)));
add(H2("4.4 Từng phần của phương pháp đóng góp gì"));
add(table("Bỏ từng phần của phương pháp, bộ sinh chỉnh tay, cùng thời gian chạy", ["Cách chạy", "Bin phủ (trên 429)", "Lần gọi bộ giải", "Tìm được lời giải", "Trung vị giây mỗi lần gọi"], T.abl, [67, 24, 22, 22, 20], { size: 21, alignLeft: [0], keep: true })); T.ablText.forEach((x) => add(P(x)));
add(H2("4.5 Tài nguyên trên DE10-Standard"));
add(table("Ước lượng tài nguyên bằng Yosys (chưa qua Quartus, chưa biết tần số)", ["Khối", "ALUT", "Flip-flop", "M10K"], [["Lõi PicoRV32 (RV32IM, ngắt)", "2.810", "1.708", "2"], ["Lõi, mạch ràng buộc và khối đo", "3.787", "1.599", "2"], ["**Toàn bộ một làn tăng tốc**", "**6.617**", "**3.207**", "**84**"], ["Chip trên DE10-Standard", "41.910 ALM", "166.036", "557"]], [71, 28, 28, 28], { size: 22, alignLeft: [0], keep: true }));
add(P("Mỗi ALM chứa ít nhất một ALUT, nên một làn chiếm nhiều nhất khoảng 16% số ALM và 15% số khối M10K của chip [15]. Về tài nguyên có thể đặt vài làn song song. Con số chính thức phải lấy từ Quartus."));
add(H2("4.6 Giới hạn")); T.limits.forEach((x) => add(B(x)));

state.chapter = 5; add(H1("5. Nội dung thực hiện trong luận văn"));
const part = (h, a, b, c) => { add(H2(h)); add(P(`**Đã có.** ${a}`)); add(P(`**Sẽ làm.** ${b}`)); add(P(`**Tiêu chí đạt.** ${c}`)); };
part("5.1 Chạy trên board thật", "Project Quartus với chân và ràng buộc thời gian cho DE10-Standard, script điều khiển, tệp kết quả mong đợi để đối chiếu.", "Biên dịch, nạp, đối chiếu, đo Fmax, tài nguyên và tốc độ thật, kể cả thời gian nạp chuỗi qua cáp. Nếu cáp USB là chỗ nghẽn, chuyển sang phần ARM của board qua cầu HPS–FPGA.", "Kết quả 2.000 phiên trên board trùng với mô phỏng; chạy ở 50 MHz; có bảng thời gian đo thật thay cho cột suy ra ở Chương 4.");
part("5.2 Tự rút điểm gần trúng", "Điểm gần trúng của 429 bin được sinh bằng script, nhưng quy tắc bỏ điều kiện nào do người viết.", "Phân tích biểu thức của bin để tự tách điều kiện điều khiển và điều kiện dữ liệu, dựa trên việc tín hiệu phụ thuộc vào đường dữ liệu hay không. So bản tự động với bản viết tay.", "Bản tự động đạt ít nhất 90% số bin mà bản viết tay đạt, trên hai thiết kế.");
part("5.3 Chuỗi dài và lệnh rẽ nhánh", T.branch, "Chia chuỗi dài thành nhiều chặng, mỗi chặng có điểm gần trúng riêng; lọc trước các điểm gần trúng mà lệnh rẽ nhánh ở giữa phụ thuộc vào dữ liệu đang tìm.", "Đóng đủ 429 bin ở mọi seed đánh giá, hoặc chứng minh bin nào không thể đạt.");
part("5.4 Bắt lỗi", "PicoRV32 có sẵn giao diện RVFI, đưa ra kết quả từng lệnh.", "Thêm một mô hình tham chiếu để so từng lệnh, trên FPGA hoặc khi phát lại. Đánh giá trên lỗi cấy và lỗi thật lấy từ lịch sử sửa lỗi của các lõi mã nguồn mở.", "Ít nhất năm lỗi thật tái hiện được, có so sánh số lỗi bắt được giữa ba cách chạy ở Chương 4.");
part("5.5 Thiết kế thứ hai", "AXI DMA mã nguồn mở đã có coverage plan 71 bin và khung FPGA riêng, chạy đúng trong mô phỏng ở giai đoạn trước.", "Chuyển sang khung mới để kiểm tra phương pháp không chỉ hợp với vi xử lý.", "Có đủ ba cách so sánh trên thiết kế thứ hai, kể cả khi kết quả không có lợi.");

state.chapter = 6; add(H1("6. Kế hoạch thực hiện"));
add(H2("6.1 Đã chứng minh và chưa chứng minh"));
add(table("Hiện trạng từng phần", ["Nội dung", "Hiện trạng", "Bằng chứng"], [["Khung FPGA đúng chức năng", "Đúng trong mô phỏng", "600/600 phiên, 2.000 phiên qua script board"], ["Bộ giải tìm được bin mà ngẫu nhiên không tới", "Đã đo trong mô phỏng", "Bảng 4-1"], ["Lợi về thời gian thật", "Mới suy ra từ 50 MHz", "Chờ board"],
  ["Chạy trên DE10-Standard", "Chưa", "Mốc M1"], ["Tự rút điểm gần trúng", "Chưa", "Mốc M3"], ["Bắt lỗi thật", "Chưa", "Mốc M2, M4"]], [65, 42, 48], { size: 22, alignLeft: [0, 1, 2], keep: true }));
add(H2("6.2 Tiến độ")); add(P("Tiến độ giả định một học kỳ 20 tuần dành trọn cho luận văn, và sẽ chỉnh theo lịch của Khoa.")); add(figure("gantt.png", "Tiến độ dự kiến và các mốc", 145));
add(table("Các mốc kiểm tra", ["Mốc", "Tuần", "Sản phẩm phải có", "Nếu không đạt"], [["M1", "4", "Board chạy đúng, có Fmax và tốc độ thật", "Giảm tần số; bớt bin trong khối đo"], ["M2", "7", "So từng lệnh với mô hình tham chiếu, bộ lỗi thật", "Dùng thêm lỗi cấy tự động"], ["M3", "11", "Bản tự rút điểm gần trúng; AXI DMA trên khung mới", "Giữ quy tắc viết tay, báo cáo đúng như vậy"], ["M4", "16", "Đánh giá trên seed mới, phép so sánh chốt trước", "Giảm số thiết kế, không giảm số seed"], ["M5", "20", "Luận văn, mã nguồn, bản thảo bài báo", "Bài báo nộp sau bảo vệ"]], [14, 14, 70, 57], { size: 21, alignLeft: [2, 3], keep: true }));
add(H2("6.3 Rủi ro"));
add(table("Rủi ro chính và cách xử lý", ["Rủi ro", "Cách xử lý"], [["Quartus không đạt 50 MHz", "Khối đo coverage đã có một tầng thanh ghi; thêm tầng nữa, hoặc dùng PLL hạ tần số"], ["Bộ sinh được lái và chỉnh tay đã đủ tốt, bộ giải không còn lợi về thời gian", "Câu hỏi 3 đặt ra đúng chỗ này. Luận văn báo cáo ranh giới: bin nào cần bộ giải, bin nào không"], ["Có bài báo mới trùng ý", "Khảo sát mỗi tháng; nhấn vào functional coverage, board nhỏ và đánh giá có đối chứng"], ["Phương pháp chỉ hợp với vi xử lý", "Thử sớm trên AXI DMA ở tuần 7 đến 11"], ["Cả hướng FPGA gặp trục trặc", "Quay về đề cương HyCov đã có số đo trên 5 IP, dùng chung bộ giải và coverage"]], [60, 95], { size: 21, alignLeft: [0, 1], keep: true }));
add(H2("6.4 Sản phẩm bàn giao")); ["Luận văn và bản thảo một bài báo.", "Thiết kế chạy trên DE10-Standard, kèm số đo và video trình diễn.", "Mã nguồn mở của khung, coverage plan, dữ liệu thô và script chạy lại mọi thí nghiệm.", "Bộ test dạng lệnh RISC-V cho các bin khó, dùng được trong môi trường khác."].forEach((x) => add(B(x)));

state.chapter = 7; add(H1("7. Câu hỏi phản biện dự kiến"));
const q = (a, b) => { add(new Paragraph({ children: [new TextRun({ text: a, bold: true })], keepNext: true, spacing: { before: 200, after: 60 } })); add(P(b)); }; T.qa.forEach(([a, b]) => q(a, b));

add(H1("Tài liệu tham khảo"));
["Đặng Phước Tiến, \"Sinh stimulus hướng mục tiêu để đóng functional coverage cho các IP điều khiển,\" báo cáo Đồ án 2, Trường ĐH Bách khoa, ĐHQG TP.HCM, 12/2026.",
 "ICSLab, Trường ĐH Bách khoa, ĐHQG TP.HCM, \"Danh mục đề tài luận văn thạc sĩ 2026,\" đề tài M19.",
 "K. Laeufer, J. Koenig, D. Kim, J. Bachrach, K. Sen, \"RFUZZ: Coverage-directed fuzz testing of RTL on FPGAs,\" in Proc. IEEE/ACM Int. Conf. Computer-Aided Design (ICCAD), 2018. doi:10.1145/3240765.3240842.",
 "Y. Zhong, H. Wu, X. Li, S. Wang, D. Boland, Y. Bao, K. Shi, \"TurboFuzz: FPGA accelerated hardware fuzzing for processor agile verification,\" arXiv:2509.10400, 2025.",
 "J. Huo, Y. Gao, X. Liu, S. Wang, Y. Bao, X. Gao, K. Shi, \"Lyra: A hardware-accelerated RISC-V verification framework with generative model-based processor fuzzing,\" arXiv:2512.13686, 2025.",
 "P.-H. Ho, T. Shiple, K. Harer, J. Kukula, R. Damiano, V. Bertacco, J. Taylor, J. Long, \"Smart simulation using collaborative formal and simulation engines,\" in Proc. ICCAD, 2000, pp. 120–126.",
 "C. Chen, R. Kande, N. Nguyen, F. Andersen, A. Tyagi, A.-R. Sadeghi, J. Rajendran, \"HyPFuzz: Formal-assisted processor fuzzing,\" in Proc. 32nd USENIX Security Symp., 2023.",
 "Shen, Liu, Feng, Song, Wu, \"BMCFuzz: Hybrid verification of processors by synergistic integration of bound model checking and fuzzing,\" in Proc. ICCAD, 2025. doi:10.1109/ICCAD66269.2025.11240887.",
 "Institute of Software, Chinese Academy of Sciences, \"Fuzzy test and model detection combined hardware verification method and system,\" đơn sáng chế CN121301101A, công bố 01/2026.",
 "N. Li, Y. Xu, Y. Liang, \"Gradus: Reaching hard-to-hit functional coverage targets via contract-guided waypoints,\" arXiv:2612.03410, 2026.",
 "D. Kim, C. Celio, S. Karandikar, D. Biancolin, J. Bachrach, K. Asanović, \"DESSERT: Debugging RTL effectively with state snapshotting for error replays across trillions of cycles,\" in Proc. Int. Conf. Field Programmable Logic and Applications (FPL), 2018.",
 "YosysHQ, \"PicoRV32: A size-optimized RISC-V CPU,\" commit ef203c2, giấy phép ISC, https://github.com/YosysHQ/picorv32.", "W. Snyder, \"Verilator\"; C. Wolf, \"Yosys Open SYnthesis Suite\".", "A. Biere và cộng sự, \"CaDiCaL SAT Solver\".", "Terasic, \"DE10-Standard User Manual\"; Intel, \"Cyclone V Device Overview\"."].forEach((r, i) => add(new Paragraph({ children: [new TextRun(`[${i + 1}] ${r}`)], indent: { left: mm(10), hanging: mm(10) } })));

const blank = (n) => Array(n).fill(0).map(() => new Paragraph({ children: [] })), who = (t) => new Paragraph({ children: [new TextRun(t)], indent: { left: mm(55) } });
const cover = [C("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", { run: { bold: true } }), C("TRƯỜNG ĐẠI HỌC BÁCH KHOA", { run: { bold: true } }), C("KHOA ĐIỆN – ĐIỆN TỬ", { run: { bold: true } }), ...blank(3), C("ĐỀ CƯƠNG LUẬN VĂN THẠC SĨ", { run: { bold: true, size: 32 } }), ...blank(1),
  C("KẾT HỢP FPGA VÀ BỘ GIẢI SAT ĐỂ ĐÓNG FUNCTIONAL COVERAGE CHO THIẾT KẾ SỐ, THỰC HIỆN TRÊN BOARD DE10-STANDARD", { run: { bold: true, size: 30 } }), C("(Functional coverage closure by combining FPGA acceleration and SAT solving, implemented on a DE10-Standard board)", { run: { italics: true } }), C("Phát triển từ Đồ án 2, đề tài M19"), ...blank(2),
  who("Học viên: Đặng Phước Tiến"), who("MSSV: 2470455"), who("GVHD: PGS. TS. Trần Hoàng Linh"), ...blank(2), C("TP. HỒ CHÍ MINH, THÁNG 01 NĂM 2027", { run: { bold: true } })];
const pre = [new Paragraph({ style: "PreTitle", children: [new TextRun("TÓM TẮT")] }), ...T.summary.map((x) => P(x)), new Paragraph({ style: "PreTitle", children: [new TextRun("MỤC LỤC")], pageBreakBefore: true }), new TableOfContents("MỤC LỤC", { hyperlink: true, headingStyleRange: "1-2" })];
const page = { size: { width: mm(210), height: mm(297) }, margin: { left: mm(35), right: mm(20), top: mm(30), bottom: mm(30), header: mm(15) } };
const headers = { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT] })] })] }) };
const hd = (id, name, run, paragraph) => ({ id, name, basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, ...run }, paragraph });
const doc = new Document({ creator: "Đặng Phước Tiến", title: "Đề cương luận văn: FPGA và bộ giải SAT", features: { updateFields: true },
  styles: { default: { document: { run: { font: FONT, size: 26 }, paragraph: { spacing: { before: 60, after: 60, line: LINE, lineRule: LineRuleType.AUTO } } } }, paragraphStyles: [
    hd("Heading1", "Heading 1", { size: 28, bold: true, allCaps: true }, { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 300 }, keepNext: true, outlineLevel: 0 }), hd("Heading2", "Heading 2", { size: 26, bold: true }, { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 }),
    hd("FigCaption", "FigCaption", { size: 24, italics: true }, { alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 } }), hd("TabCaption", "TabCaption", { size: 24, italics: true }, { alignment: AlignmentType.CENTER, spacing: { before: 200, after: 60 }, keepNext: true }), hd("PreTitle", "Prelim Title", { size: 28, bold: true }, { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 300 } })] },
  numbering: { config: [{ reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(5) } } } }] }, { reference: "nv", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: mm(10), hanging: mm(6) } } } }] }] },
  sections: [{ properties: { page }, children: cover }, { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } }, headers, children: pre }, { properties: { type: SectionType.NEXT_PAGE, page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } }, headers, children: body }] });
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(process.argv[2], b); console.log("wrote", process.argv[2]); });
