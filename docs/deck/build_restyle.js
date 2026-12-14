const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/18601906-a03b-4afe-8788-a4a8425f1dde_5a3faacd-ca7b-4221-84ce-573f3891a240/pptx/scripts/apply_theme.js");
const fs = require("fs");
// PNG width/height from the IHDR header, so the script needs no size cache
const SZ = new Proxy({}, { get: (_, rel) => { const b = fs.readFileSync(R + rel); return [b.readUInt32BE(16), b.readUInt32BE(20)]; } });
const R = "/home/user/network-science/";

const THEME = {
  name: "Gradient Network",
  headFontFace: "Malgun Gothic",
  bodyFontFace: "Malgun Gothic",
  colors: {
    dk1: "1A1F2B", lt1: "FFFFFF", dk2: "16324F", lt2: "EEF2F5",
    accent1: "0E7C86", accent2: "E39B2D", accent3: "8C96A3", accent4: "C2533F",
    accent5: "4C8C5A", accent6: "6B5B95", hlink: "0E7C86", folHlink: "6B5B95",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "그래디언트 공동변동 네트워크로 학습률 공유 단위를 정할 수 있는가";
pres.author = "전수아";
const C = pres.SchemeColor;
const W = 13.333, H = 7.5;
const FOOT = "그래디언트 네트워크 학습률 연구 · 전수아";

pres.defineSlideMaster({
  title: "TITLE", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.8, fontSize: 38, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.2, w: 11.7, h: 1.6, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 40, bold: true, color: C.background1, align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 1.2, fontSize: 18, color: C.background2 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.background2 },
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 12.3, h: 0.85, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left" }, text: "" } },
    { text: { text: FOOT, options: { x: 0.5, y: 7.05, w: 8, h: 0.3, fontSize: 10, color: C.accent3 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.6, h: 0.3, fontSize: 10, color: C.accent3 },
});

let section = "";
function sec(title) { section = title; pres.addSection({ title }); }
function content(title, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function img(s, rel, x, y, w, h, name) {
  const [pw, ph] = SZ[rel]; const r = pw / ph;
  let iw = w, ih = w / r; if (ih > h) { ih = h; iw = h * r; }
  s.addImage({ path: R + rel, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, altText: name, objectName: name });
}
function txt(s, text, o) { s.addText(text, Object.assign({ isTextBox: true, fontSize: 14, color: C.text1, valign: "top", margin: 0.05 }, o)); }
function bullets(s, items, o) {
  txt(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6 } })), o);
}
function card(s, x, y, w, h, head, body, fill, headColor, name, bodyColor, bodySize) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || C.background2 }, line: { type: "none" }, rectRadius: 0.08, objectName: name });
  txt(s, head, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.45, fontSize: 15, bold: true, color: headColor || C.text2 });
  txt(s, body, { x: x + 0.15, y: y + 0.55, w: w - 0.3, h: h - 0.65, fontSize: bodySize || 13.5, color: bodyColor || headColor || C.text1 });
}
function stat(s, x, y, w, big, label, color, size) {
  txt(s, big, { x, y, w, h: 0.9, fontSize: size || 40, bold: true, color: color || C.accent1 });
  txt(s, label, { x, y: y + 0.9, w, h: 0.6, fontSize: 12, color: C.accent3 });
}
function takeaway(s, text, y) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: y || 6.15, w: 12.3, h: 0.75, fill: { color: C.text2 }, line: { type: "none" }, rectRadius: 0.08, objectName: "takeaway" });
  txt(s, text, { x: 0.7, y: (y || 6.15) + 0.08, w: 11.9, h: 0.6, fontSize: 15, color: C.background1, bold: true, valign: "middle" });
}
function chip(s, x, y, label, color) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 0.75, h: 0.38, fill: { color }, line: { type: "none" }, rectRadius: 0.19 });
  txt(s, label, { x, y, w: 0.75, h: 0.38, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
}

// ---------------- 1. Title ----------------
sec("도입");

// ---------- new helpers for the final deck ----------
function term(s, text) { // small term note bottom-right (user guideline, slide 7 note)
  txt(s, text, { x: 6.2, y: 6.5, w: 6.6, h: 0.5, fontSize: 10, italic: true, color: C.accent3, align: "right", valign: "bottom" });
}
function rqTag(s, label) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.9, y: 0.42, w: 1.9, h: 0.42, fill: { color: C.accent2 }, line: { type: "none" }, rectRadius: 0.21, objectName: "rqtag" });
  txt(s, label, { x: 10.9, y: 0.42, w: 1.9, h: 0.42, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
}
function cap(s, text, x, y, w, h) { txt(s, text, { x, y, w, h: h || 0.5, fontSize: 10.5, color: "5A6270", italic: false }); }
const LBL = ["왜", "무엇을", "결과", "의의"];
const LBLC = [C.accent3, C.accent1, C.text2, C.accent2];
function steps4(s, items, x, y, w, rowH, fs) { // vertical rows with label chips
  items.forEach((t, i) => {
    const yy = y + i * rowH;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: yy + 0.05, w: 0.95, h: 0.36, fill: { color: LBLC[i] }, line: { type: "none" }, rectRadius: 0.18 });
    txt(s, LBL[i], { x, y: yy + 0.05, w: 0.95, h: 0.36, fontSize: 12, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
    txt(s, t, { x: x + 1.05, y: yy, w: w - 1.05, h: rowH - 0.05, fontSize: fs || 13, color: C.text1 });
  });
}
function strip4(s, items, y, h) { // horizontal 4 cards for wide-figure slides
  const w = 2.95;
  items.forEach((t, i) => {
    const x = 0.5 + i * (w + 0.167);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.06 });
    txt(s, LBL[i], { x: x + 0.12, y: y + 0.05, w: w - 0.24, h: 0.3, fontSize: 12, bold: true, color: LBLC[i] });
    txt(s, t, { x: x + 0.12, y: y + 0.33, w: w - 0.24, h: h - 0.38, fontSize: 11.5, color: C.text1 });
  });
}
function sideSlide(title, rq, rows, fig, caption, take, termText, notes) {
  const s = content(title, notes); if (rq) rqTag(s, rq);
  steps4(s, rows, 0.5, 1.35, 5.0, 1.08);
  img(s, fig, 5.8, 1.3, 7.0, 3.95, title);
  cap(s, caption, 5.8, 5.28, 7.0, 0.55);
  if (take) takeaway(s, take, 5.88);
  if (termText) term(s, termText);
  return s;
}
function wideSlide(title, rq, rows, fig, caption, take, termText, notes, figH) {
  const s = content(title, notes); if (rq) rqTag(s, rq);
  const fh = figH || 2.95;
  img(s, fig, 0.5, 1.25, 12.3, fh, title);
  cap(s, caption, 0.5, 1.25 + fh + 0.03, 12.3, 0.5);
  strip4(s, rows, 1.25 + fh + 0.55, 5.82 - (1.25 + fh + 0.55));
  if (take) takeaway(s, take, 5.9);
  if (termText) term(s, termText);
  return s;
}
const userSlide = (title, notes) => content(title, notes); // filled later by copy_user_slides.py

// ======================================================================
// Restyle of slides 16–26 after the author's own edits to slides 8–15
// (author's pattern: gray pills 의도/결과/의의, plain 13pt black text with bold key phrases,
//  dash lists, large figure + small gray caption, bridge question in bold navy instead of dark bars)
// Output holds only these 11 slides; merge_restyle.py puts them into the author's deck.
// ======================================================================
const NAVY = "002060";
function rich(lines, base) { // "**bold**" markup, "- " = dash list item
  const runs = [];
  lines.forEach((line, li) => {
    const dash = line.startsWith("- ");
    const body = dash ? "- " + line.slice(2) : line; // literal dash: pptxgenjs splits a bulleted paragraph at every run
    const parts = body.split("**");
    parts.forEach((p, pi) => {
      if (!p && pi !== parts.length - 1) return;
      const o = Object.assign({ bold: pi % 2 === 1 }, base || {});
      if (pi === parts.length - 1 && li < lines.length - 1) o.breakLine = true;
      runs.push({ text: p, options: o });
    });
  });
  return runs;
}
function pill(s, x, y, label) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 0.95, h: 0.36, fill: { color: C.accent3 }, line: { type: "none" }, rectRadius: 0.18 });
  txt(s, label, { x, y, w: 0.95, h: 0.36, fontSize: 12, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
}
function rows(s, items, x, y, w, hs, fs) { // items: [label, [lines]]; hs: row heights
  let yy = y;
  items.forEach(([lab, lines], i) => {
    pill(s, x, yy, lab);
    txt(s, rich(lines), { x: x + 1.1, y: yy - 0.02, w: w - 1.1, h: hs[i], fontSize: fs || 13, color: C.text1, paraSpaceAfter: 2 });
    yy += hs[i];
  });
}
function bridge(s, lines, y) { // author's slide-15 style: centered bold navy question
  txt(s, lines.join("\n"), { x: 0.5, y, w: 12.3, h: 0.7, fontSize: 15, bold: true, color: NAVY, align: "center", valign: "middle" });
}
// wide figure on top, caption, rows below
function topFig(title, rq, fig, caption, items, hs, termText, notes, figH) {
  const s = content(title, notes); if (rq) rqTag(s, rq);
  const fh = figH || 2.7;
  img(s, fig, 0.5, 1.2, 12.3, fh, title);
  cap(s, caption, 0.9, 1.2 + fh + 0.02, 11.5, 0.5);
  rows(s, items, 0.6, 1.2 + fh + 0.68, 12.1, hs);
  if (termText) term(s, termText);
  return s;
}

sec("b. 효용 검증 (v2)");
// 16. design
s = content("b. 학습률 결정 실험",
  "(8:00) step 1000에서 저장된 상태로 분기해 2,000 step 더 학습하는 시뮬레이션입니다. 비교 대상 여섯 개는 사용자가 정했습니다. 핵심은 같은 크기의 무작위 분할에도 똑같은 규칙을 적용하는 것입니다. 학습률 배정은 네트워크 동역학 지표만 쓰기로 사용자가 결정했습니다.");
rqTag(s, "RQ2 효용");
s.addShape(pres.shapes.LINE, { x: 0.7, y: 2.2, w: 3.2, h: 0, line: { color: C.text2, width: 3 } });
txt(s, "관측 step 1–1000\n(네트워크·core)", { x: 0.6, y: 1.35, w: 3.3, h: 0.75, fontSize: 13, color: C.text2, bold: true });
txt(s, "분기 1001", { x: 3.3, y: 2.3, w: 1.4, h: 0.35, fontSize: 12, color: C.accent2, bold: true });
const arms = ["① Adam 0.001", "② Adam-HD (전역 하이퍼그래디언트)", "③ core 분할 + R2", "④ 직전 스냅샷 분할 + R2", "⑤ 다른 seed 4개의 ③④", "⑥ 무작위 분할 20개 + R2"];
arms.forEach((a, i) => {
  const y = 1.3 + i * 0.5;
  s.addShape(pres.shapes.LINE, { x: 3.9, y: 2.2, w: 1.0, h: y + 0.18 - 2.2, line: { color: C.accent3, width: 1 } });
  txt(s, a, { x: 5.0, y, w: 3.6, h: 0.38, fontSize: 13, color: i === 5 ? C.accent2 : C.text1, bold: i === 5 || i === 2, valign: "middle" });
});
rows(s, [
  ["의도", ["**커뮤니티마다 학습률을 다르게 주면 학습이 나아지는가?**", "핵심 대조군은 **같은 크기의 무작위 분할**에 같은 규칙을 적용한 것."]],
  ["배정", ["**R2**: 커뮤니티 평균 q̄의 z점수 → 학습률 × 2^clip(z, −1, 1)", "학습률 배정은 **네트워크 동역학 지표만** 사용 (사용자 결정)."]],
  ["평가", ["평가 세트 **손실 곡선 면적 ÷ Adam** (손실면적비), batch 순서 3개."]],
], 8.75, 1.35, 4.1, [1.45, 1.45, 1.0], 12.5);
rows(s, [
  ["강건성", ["- **다른 seed**(0–3)와 **다른 배치**(probe 2–5)로 16회 반복", "- 관측 길이를 **1000 → 500 → 200 → 100** 으로 좁혀 반복 (처음 L step만 관측)"]],
  ["데이터", ["결정 probe 1–50 / 평가 probe 51–100 + 시험 세트. 총 선정 36건, 실패 0."]],
], 0.6, 4.6, 12.1, [0.95, 0.6]);
term(s, "손실면적비: 1보다 작으면 좋음(ROC-AUC 아님) · 무작위 대비 백분위: 0.5 = 우연");

// 17. b result
topFig("b 결과. seed 42의 '95%'는 재현되지 않았다", "RQ2 효용",
  "docs/figures/R2_v2_comparison_core_vs_random.png",
  "그림. (a) x: seed, y: Adam 대비 손실면적비. 파란 점 = core + R2, 회색 막대 = 무작위 20개 범위, 보라 = Adam-HD. (b) x: 무작위 대비 백분위, y: 선정 건수(36). 비교: seed 42만 좋고 전체는 우연 분포.",
  [["의도", ["seed 42에서 core가 무작위 20개 중 **95%보다 좋았음. 우연인가?** (사용자: '간극이 너무 크지 않아?')  같은 로직으로 **다른 seed 4개, 다른 배치 16회, 관측 길이 절제**까지 시험."]],
   ["결과", ["무작위 대비 백분위 **평균 0.50(우연)**. seed 5개 0.48, 16회 0.55. 모든 조건이 Adam 대비 **±1–2%** 안."]],
   ["의의", ["**무작위 대조군이 거짓 양성을 걸러냈다.** seed 42 결과는 약 23% 확률로 나올 수 있는 우연."]]],
  [0.75, 0.55, 0.55], "무작위 대비 백분위 0.5 = 우연 수준",
  "(8:40) seed 42에서는 좋아 보였지만, 사용자가 의심해서 확인한 결과 다른 seed와 batch에서는 재현되지 않았습니다. 백분위가 0과 1 사이에 고르게 퍼졌습니다.", 2.75);

// 18. cause
s = content("b-1·2. 원인: '패턴'으로 나뉘고 '수준'으로 배정",
  "(9:10) 원인을 찾았습니다. R2가 쓴 q̄는 모든 커뮤니티에서 0.993–0.998로 거의 같았고, 사용자가 제안한 추세·진동·최적점 거리 같은 다른 특징도 커뮤니티마다 다르지 않았습니다. 수렴속도로 지표를 바꿔도 우연 수준이었습니다.");
rqTag(s, "RQ2 효용");
img(s, "docs/figures/R3_community_feature_reliability.png", 0.5, 1.2, 6.0, 2.85, "R3");
img(s, "docs/figures/R4_convergence_speed.png", 6.8, 1.2, 6.0, 2.85, "R4");
cap(s, "왼쪽. x: seed, y: 후보 특징(q̄, 추세, 진동, 변동성, log(1−q), 최적점 거리), 값 = 커뮤니티 vs 무작위 순열 p(초록 = 차이 있음). 비교: 대부분 차이 없음.", 0.5, 4.07, 6.0, 0.6);
cap(s, "오른쪽. x: 관측 길이 L, y: core가 무작위보다 목표 정확도(0.85/0.88/0.90)에 빨리 도달한 비율, 점선 0.5 = 우연. 비교: 0.24–0.64.", 6.8, 4.07, 6.0, 0.6);
rows(s, [
  ["의도", ["**R2로 나눈 학습률은 왜 효과가 없었나?**  커뮤니티가 R2가 쓰는 q̄와 다른 후보 특징에서 무작위 그룹과 다른지, 지표를 **수렴속도**로 바꾸면 달라지는지 시험."]],
  ["결과", ["q̄는 모든 커뮤니티에서 **0.993–0.998로 거의 같음**. 다른 특징도 대부분 차이 없음. 수렴속도도 **0.24–0.64(우연)**."]],
  ["의의", ["R2는 **그래프가 구별하지 않는 성질로 학습률을 정한 셈.** → 규칙 대신 **튜닝**, Adam 대신 **SGD**도 비교 (사용자 제안)."]],
], 0.6, 4.78, 12.1, [0.75, 0.55, 0.55]);
term(s, "q̄: 커뮤니티 평균 방향 유지도 · 수렴속도: 목표 정확도 첫 도달 step");

sec("c–e. 강건성과 재검증 (v3)");
// 19. c
topFig("c. 30장 probe 하나의 그래디언트는 잡음 지배", "RQ3 강건성",
  "docs/figures/R5_batch_dependence_v3_agreement.png",
  "그림. (a) x: step 구간, y: batch 간 그래디언트 코사인. (b) x: step 창, y: 같은 창 분할 ARI, 파랑 = 평균 750장(A vs B), 회색 = 단일 batch. (c) x: v2 단일 기준 / v3 평균 기준, y: 고른 기준 분할 간 ARI. 비교: 평균하면 같은 창 일치도 2–3배, 한 장 선정은 여전히 불안정.",
  [["의도", ["**batch 1에서 고른 네트워크를 다른 probe에 그대로 써도 되나?** (사용자)  같은 step·뉴런에서 **batch끼리 그래디언트 코사인**, batch별 기준 분할 ARI, **여러 batch 평균 네트워크**의 묶음 간 일치도를 시험."]],
   ["결과", ["단일 batch 코사인 **0.28 → 0.05** (step 200 이후). 평균 750장 네트워크는 같은 창 ARI **0.04–0.24 → 0.17–0.45**."]],
   ["의의", ["측정 잡음 문제와 해법(**평균 + 이른 구간**)을 찾았다 → v3 (사용자 결정)."]]],
  [0.75, 0.55, 0.55], "묶음 A/B: probe 1–25 / 26–50 그래디언트 평균 · L: 관측 마지막 step = 분기 시점",
  "(9:40) 사용자의 질문으로 측정 자체를 점검했습니다. 30장 하나의 그래디언트는 학습 중반 이후 batch마다 방향이 거의 무관했습니다. 여러 batch를 평균하자 네트워크가 2–3배 안정됐습니다.", 2.6);

// 20. d avg network
s = content("d. 평균 네트워크: 안정, 그러나 다른 '한 장'",
  "(10:05) 같은 모델에서 두 묶음이 고른 기준 네트워크입니다. 둘 다 구조는 뚜렷하지만 시점, 분할, core가 다릅니다. 사용자는 이것을 네트워크 고르는 규칙도 찾을 수 없다는 뜻으로 보고, 두 묶음을 따로 써서 각각 잘 되는지로 강건성을 보기로 했습니다.");
rqTag(s, "RQ3 강건성");
img(s, "docs/figures/N2_v3_setA_steps0171-0175_fa2.png", 6.0, 1.15, 3.4, 3.85, "v3 A");
img(s, "docs/figures/N3_v3_setB_steps0056-0060_fa2.png", 9.45, 1.15, 3.4, 3.85, "v3 B");
cap(s, "그림. seed 42, L = 200. 왼쪽 묶음 A(step 171–175, core {n4,n16}, Q 0.475), 오른쪽 묶음 B(step 56–60, core {n17,n29}, Q 0.468). ForceAtlas2, 표기는 a-1과 같음. 비교: 구조는 둘 다 뚜렷, 고른 시점·core는 다름.", 6.0, 5.05, 6.85, 0.75);
rows(s, [
  ["의도", ["**여러 batch를 평균하면 기준 네트워크 한 장도 같아지는가?**", "- 묶음 A(probe 1–25)와 B(probe 26–50)를 **따로** 평균해 비교"]],
  ["결과", ["- 같은 창 A–B 분할 ARI **0.17–0.45** (단일 batch의 2–3배)", "- 기준 한 장은 대부분 ARI **−0.02–0.25** (두 묶음이 **다른 시점**을 고름)"]],
  ["결정", ["**두 묶음을 따로 튜닝**한다 (사용자 결정).", "고르는 규칙은 없어도, 각 묶음에서 각각 잘 되면 강건하다."]],
], 0.5, 1.35, 5.3, [1.25, 1.25, 1.25]);
bridge(s, ["구조는 안정해졌다. 그러면 이 네트워크로 학습률을 튜닝하면 나아질까?"], 6.0);

// 21. d tuning
topFig("d. 튜닝해도 network ≈ random, 층만 유효", "RQ2 재검증",
  "docs/figures/R6_v3_tuning.png",
  "그림. (a) x: network의 무작위 10개 대비 백분위, y: 조합 수, 색 = Adam·SGD. (b) x: 옵티마이저 × 그룹, y: 단일 lr 튜닝 대비 손실면적비. (c) x: 조건, y: Adam 0.001 대비 손실면적비. 비교: network = random, SGD layer만 좋음.",
  [["의도", ["**규칙 대신 튜닝으로 학습률을 찾으면 네트워크가 쓸모 있는가?** Adam은 적응형이라 **SGD**와도 비교 (사용자 제안).  그룹 배수 ×¼–×4 좌표 탐색 2회, network / layer / single / random×10, 60조합 810회."]],
   ["결과", ["network 백분위 **Adam 0.56 · SGD 0.48(우연)**. 단일 lr보다 낫지 않음(과적합). **층 3그룹만 SGD 0.985.**"]],
   ["의의", ["같은 틀이 층 효과는 잡았다 → **음성 결과는 검정력 부족이 아니다.**"]]],
  [0.75, 0.55, 0.55], "튜닝 Adam(0.004)이 튜닝 SGD보다 약 9% 좋음 → 'Adam 0.001이 최적이 아니었다'일 뿐",
  "(10:35) 튜닝해도 네트워크 분할은 무작위와 같았습니다. 효과가 있었던 건 층별 그룹뿐입니다. 튜닝 SGD가 Adam 기본값보다 낮은 건 성과가 아니라, 0.001이 최적이 아니었다는 뜻입니다.", 2.6);

// 22. e
topFig("e. 층 안을 네트워크로 나눠도 무작위와 같다", "RQ2 재검증",
  "docs/figures/R8_layer_network_subdivision.png",
  "그림. (a) x: 층×네트워크의 층×무작위 대비 백분위, y: 조합 수, 주황 = 평균 0.51. (b) x: 조건, y: 단일 lr 대비 손실면적비, 회색 선 = 같은 조합. 비교: 세 조건이 구별되지 않음.",
  [["의도", ["효과가 확인된 유일한 구조는 층. **네트워크가 층 위에 정보를 더하는가?**  층 × 커뮤니티 세분 vs **층 안에서 라벨만 섞은 무작위 세분 10개**(그룹 수·크기 동일), SGD 30조합 330회."]],
   ["결과", ["백분위 **0.51(우연)**. 손실면적비 층 0.985 · 층×네트워크 0.986 · 층×무작위 0.983."]],
   ["의의", ["학습률에 쓸모 있는 구조는 **층(크기 수준)뿐**이다. 질문이 깔끔하게 닫혔다."]]],
  [0.75, 0.55, 0.55], "층 3그룹: 은닉1·은닉2·출력층마다 학습률 하나",
  "(11:00) 사용자가 고른 마지막 실험입니다. 층 안을 커뮤니티로 나눠도, 무작위로 나눈 것과 같았습니다.", 2.6);

// 23. comparison table
s = content("비교 실험 간 비교: 무엇을 바꿔도 판정은 같았다",
  "(11:20) 측정, 관측 시점, 배정 방식을 차례로 바꿨지만 판정은 모두 우연 수준이었고, 같은 틀에서 층 효과만 잡혔습니다.");
const trows = [["실험", "네트워크", "학습률 방식", "대조군", "핵심 수치", "판정"],
  ["v2 비교 (b)", "단일 probe, 1–1000", "R2 규칙", "무작위 20", "백분위 0.48–0.55", "우연"],
  ["수렴속도 (b-2)", "〃", "〃", "〃", "빠른 비율 0.24–0.64", "우연"],
  ["v3 튜닝 Adam (d)", "750장 평균, ≤ 200", "그룹 튜닝", "무작위 10", "백분위 0.56", "우연"],
  ["v3 튜닝 SGD (d)", "〃", "〃", "〃", "백분위 0.48", "우연"],
  ["층 3그룹 (d)", "사용 안 함", "그룹 튜닝", "단일 lr", "SGD 0.985", "SGD 유효"],
  ["층×네트워크 (e)", "750장 평균", "그룹 튜닝", "층 안 무작위 10", "백분위 0.51", "추가 정보 없음"]];
s.addTable(trows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 5, color: i === 0 ? HEX.lt1 : HEX.dk1, fill: { color: i === 0 ? HEX.dk2 : (i % 2 ? HEX.lt1 : HEX.lt2) }, fontSize: 13 } }))),
  { x: 0.5, y: 1.35, w: 12.3, colW: [2.3, 2.3, 1.7, 2.0, 2.4, 1.6], rowH: 0.5, border: { type: "solid", pt: 0.5, color: "CFD6DE" }, valign: "middle" });
txt(s, rich(["바꾼 것: **측정**(단일 → 평균) · **시점**(1000 → ≤ 200) · **배정**(규칙 → 튜닝 → 층 안 세분)."]), { x: 0.6, y: 5.05, w: 12.1, h: 0.4, fontSize: 13 });
bridge(s, ["무엇을 바꿔도 네트워크 분할은 무작위와 같았다.", "같은 틀이 층 효과는 잡았으므로, 이것은 신뢰할 수 있는 음성 결과다."], 5.6);
term(s, "백분위 0.5 = 우연 · 손실면적비 < 1 = 좋음");

sec("결론");
// 24. conclusion
s = content("결론: 구조는 뚜렷하다. 그러나 학습률로 바꾸는 방법은 아직 없다",
  "(11:40) 결론입니다. 네트워크 구조는 분명히 있습니다. 하지만 학습률 배정 방식도, 학습률 분리에 쓸 수 있는 네트워크 구조도 정하지 못했습니다. 그래도 근거 있는 성과 다섯 가지가 남았습니다.");
const sig = [["구조 입증", "**66/66** 재배선 null보다 높은 모듈러리티"], ["지속성 지표", "N₃ **228쌍** vs 우연 39 (returns는 우연)"], ["예측력", "다음 창 공동 움직임 **0.218** vs 0.10"],
  ["측정 해법", "평균 그래디언트로 일치도 **2–3배**"], ["검증된 음성 결과", "무작위와 구별 불가, 같은 틀이 **층 효과는 포착**"]];
sig.forEach(([h, b], i) => {
  const x = 0.5 + i * 2.48;
  s.addShape(pres.shapes.OVAL, { x: x + 0.85, y: 1.3, w: 0.55, h: 0.55, fill: { color: C.accent1 }, line: { type: "none" } });
  txt(s, String(i + 1), { x: x + 0.85, y: 1.3, w: 0.55, h: 0.55, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  txt(s, h, { x, y: 1.95, w: 2.3, h: 0.4, fontSize: 14, bold: true, color: C.text2, align: "center" });
  txt(s, rich([b]), { x, y: 2.35, w: 2.3, h: 1.0, fontSize: 12.5, color: C.text1, align: "center" });
});
rows(s, [
  ["못한 것", ["**학습률 배정 방식**(규칙·튜닝 모두 개선 없음)과 **학습률 분리에 쓸 네트워크 구조**는 정하지 못했다."]],
  ["RQ 답", ["RQ1 구조: **예** · RQ2 효용: **아니오** · RQ3 강건성: 단일 batch **아니오**, 평균하면 **부분적으로 예**"]],
], 0.6, 3.75, 12.1, [0.65, 0.65]);
bridge(s, ["그래디언트 네트워크의 구조를 무작위 모델로 검증하는 틀과,", "신뢰할 수 있는 음성 결과를 남겼다."], 5.35);

// 25. limits
s = content("한계와 후속 제안",
  "(12:10) 한계는 과제와 모델이 작고, 긍정 결과 일부가 단일 seed·probe라는 점입니다. 다음 단계로는 엣지에 그래디언트 크기 수준을 넣어 층 효과를 그래프 안으로 가져오는 것을 가장 먼저 제안합니다.");
pill(s, 0.6, 1.4, "한계");
txt(s, rich(["- **MNIST · 뉴런 40개 MLP 하나**, 분기 시점 정확도 0.89 (천장 효과)", "- 예측력·N₃ 결과는 **seed 42, probe 1**에서 얻음", "- 기준 네트워크는 **사후 선정된 한 장**", "- 입력 가중치 행 그래디언트만 관측", "- v3 측정 묶음 2개, L = 50 제외", "- 체계적 문헌 조사 없음"]),
  { x: 0.6, y: 1.9, w: 5.9, h: 3.8, fontSize: 16, paraSpaceAfter: 10 });
pill(s, 6.9, 1.4, "후속");
txt(s, rich(["- **P2** 엣지 점수에 그래디언트 **크기 수준** 포함 (층 효과를 그래프로)", "- **P3** 기준 '한 장' 선정 없이 여러 스냅샷 결과 집계", "- **P4** 커뮤니티별 온라인 학습률 적응 (예측력 직접 활용)", "- **P5** 평균 묶음 확대, 모든 묶음에서 무작위보다 나은지", "- **P6** 더 어려운 과제·큰 모델·학습 초기 평가", "- **P7** 시간 네트워크 확장: 커뮤니티 수명, 중심성 변화"]),
  { x: 6.9, y: 1.9, w: 5.9, h: 3.8, fontSize: 16, paraSpaceAfter: 10 });
bridge(s, ["가장 먼저: 엣지에 그래디언트 크기 수준을 넣어, 층 효과를 그래프 안으로 가져온다."], 5.85);

// 26. AI role
s = content("AI의 역할과 감사의 말",
  "(12:30) AI는 도구로만 썼습니다. 결정은 모두 제가 내렸고, 그 기록을 제출물에 넣었습니다.");
pill(s, 0.6, 1.4, "연구자");
txt(s, rich(["- **연구 질문**, 노드·엣지·core·기준 네트워크 **정의**(v1)", "- 비교 대상, 평가 지표, 관측 길이 절제 **설계**", "- 로직 변경 **결정**: seed 고정, N₃, 네트워크 지표만, 튜닝 전환, batch 평균·이른 구간, 두 묶음 분리, 층×네트워크", "- 결과 **검증**: seed 42 우연성, 엣지 정의 불변, batch 강건성, Q 출처"]),
  { x: 0.6, y: 1.9, w: 5.9, h: 3.6, fontSize: 15.5, paraSpaceAfter: 10 });
pill(s, 6.9, 1.4, "AI");
txt(s, rich(["- 정해진 규칙(**쟁점 제기 → 제안 → 연구자 결정 → 실행**) 아래 코드 작성·실행", "- 통계 집계, 무작위 모델 계산, 그림·문서 초안", "- 후보안 제시 (**채택 여부는 연구자 결정**)", "- 모든 질문·검증·결정 기록: user_interaction_log.md"]),
  { x: 6.9, y: 1.9, w: 5.9, h: 3.6, fontSize: 15.5, paraSpaceAfter: 10 });
bridge(s, ["감사의 말: [지도교수·조교·팀원 등 기입]"], 5.75);

(async () => {
  const out = process.argv[2] || "/tmp/rev/restyle_raw.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
