// Sinh báo cáo đồ án (.docx) theo mẫu thuyết minh Khoa Điện - Điện tử, ĐH Bách khoa TP.HCM.
const fs = require("fs");
const path = require("path");
const D = require("docx");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  HeadingLevel, PageBreak, Footer, PageNumber, NumberFormat, TableOfContents, StyleLevel, BorderStyle,
  ShadingType, LevelFormat, SectionType, VerticalAlign, LineRuleType,
} = D;

const HERE = __dirname;
const FONT = "Times New Roman";
const mm = (x) => Math.round((x * 1440) / 25.4);
const LV = !!process.env.LV_FORMAT;            // định dạng luận văn thạc sĩ của trường: lề trái 35, phải 20, trên/dưới 30 mm, giãn dòng 1,5
const LINE = LV ? 360 : 312; // 1.5 hoặc 1.3 dòng
const TEXT_W = mm(210 - (LV ? 55 : 65));
const FIG = process.env.FIG_DIR || path.join(__dirname, "fig");

// ---------------------------------------------------------------- helpers
function runs(text, base = {}) {
  // hỗ trợ **đậm** và *nghiêng* đơn giản
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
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
  const buf = fs.readFileSync(path.join(FIG, file));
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
const SUP = { "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" };
const vn = (x) => String(x).replace(".", ",");
const fmtP = (p) => { if (p >= 1e-3) return vn(p.toFixed(3)); const [m, e] = p.toExponential(1).split("e-"); return `${vn(m)}·10⁻${e.split("").map((c) => SUP[c]).join("")}`; };
module.exports = { D, fs, path, HERE, FONT, mm, LINE, P, C, H1, H2, H3, B, N, EQ, CODE, state, figure, table, vn, fmtP };
