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


// ======================================================================
// c, d, e rebuilt in the author's a/b style (2026-12-13):
// gray pills 의도 / 방법 / 방법의 이유 / 결론, plain text with bold key phrases,
// large figures with small gray captions. Notes hold detailed figure descriptions.
// Output = 5 slides that merge_cde.py puts in place of the author's slides 20–24.
// ======================================================================
const LAB = ["의도", "방법", "방법의 이유", "결론"];
function pill2(s, x, y, label) {
  const w = label.length > 3 ? 1.3 : 0.95;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.34, fill: { color: C.accent3 }, line: { type: "none" }, rectRadius: 0.17 });
  txt(s, label, { x, y, w, h: 0.34, fontSize: 11.5, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
}
function four(s, items, x, y, w, hs, fs) {
  let yy = y;
  items.forEach((lines, i) => {
    pill2(s, x, yy + 0.02, LAB[i]);
    txt(s, rich(lines), { x: x + 1.45, y: yy - 0.02, w: w - 1.45, h: hs[i], fontSize: fs || 12.5, color: C.text1, paraSpaceAfter: 2 });
    yy += hs[i];
  });
}
function slide(title, rq, notes) { const s = content(title, notes); if (rq) rqTag(s, rq); return s; }

sec("c–e. 원인 진단과 재검증");
// ---------- c-1 ----------
let s1 = slide("c-1. 커뮤니티끼리 학습률 관련 성질이 다르지 않다", "RQ2 효용",
`[발표] (9:10) b에서 학습률을 커뮤니티별로 나눠도 효과가 없었습니다. 왜 그런지 먼저 봤습니다. 커뮤니티마다 다른 학습률을 주려면, 학습률을 정할 근거가 커뮤니티마다 달라야 합니다. 그런데 후보 특징 여섯 개 모두 커뮤니티끼리 무작위 그룹 이상으로 다르지 않았고, 지표를 수렴속도로 바꿔도 우연 수준이었습니다. 원인은 두 가지 중 하나입니다. 규칙이 틀렸거나, 커뮤니티 자체가 측정할 때마다 흔들리거나. 규칙을 고치기 전에 커뮤니티가 믿을 만한지부터 확인했습니다.

[왼쪽 그림 R3 상세]
- 무엇: 커뮤니티 간 차이가 무작위 그룹보다 큰지 본 순열검정 p값 히트맵.
- x축: seed 42, 0, 1, 2, 3 (각 seed의 v2 모델과 기준 분할, 커뮤니티 2–3개).
- y축: 학습률 후보 특징 6개. q-bar = 커뮤니티 평균 방향 유지도(R2가 실제로 쓴 값), trend = 그래디언트 크기 s의 기울기, osc = Δs의 lag-1 자기상관(진동), vol = std(Δs)/평균 s(변동성), turn = log(1−q)(방향 변화율), bb curvature = 곡률 추정 λ = Σu·Δg / Σ‖u‖²(최적 학습률은 1/λ에 비례).
- 관측: step 976–1000(K = 25), probe 1–50.
- 칸 값: 커뮤니티 평균들의 분산을, 같은 크기 무작위 그룹 1,000번의 분산과 비교한 p. 작을수록(초록) 커뮤니티끼리 진짜로 다름. 굵은 글씨 = p < 0.05.
- 결과: 30칸 중 p < 0.05는 3칸(seed 3 q̄ 0.01, seed 3 vol 0.02, seed 0 bb 0.05). 30번 시험하면 우연히 약 1.5개는 나오는 수준. 여러 seed에서 일관되게 초록인 행 없음. q̄는 seed 0–2에서 0.86–0.94. seed 42의 q̄ 칸은 해당 분석에서 시험하지 않음(n/a).

[오른쪽 그림 R4 상세]
- 무엇: 새 학습 없이 b 실험(R2 규칙)의 평가 정확도 곡선을 다시 읽어, 목표 정확도에 처음 도달한 step을 비교.
- x축: 관측 길이 L = 100, 200, 500, 1000 (L+1 step부터 분기).
- y축: core 분할이 무작위 분할 20개보다 먼저 도달한 비율. 0.5 = 우연(점선).
- 선: 목표 정확도 0.85(파랑), 0.88(주황), 0.90(초록). 결과 보기 전에 고정. 분기 시점에 이미 넘은 목표는 제외해서 일부 점이 없음.
- 평가 세트: probe 51–100 + 시험 세트(2,500장), 20 step 간격, batch 순서 3개 평균, seed 5개 평균.
- 결과: 0.24–0.64로 0.5 근처에서 오르내림. 더 빨리 수렴하지도 않음.`);
img(s1, "docs/figures/R3_community_feature_reliability.png", 0.5, 1.15, 5.9, 2.55, "R3");
img(s1, "docs/figures/R4_convergence_speed.png", 6.75, 1.15, 6.1, 2.55, "R4");
cap(s1, "왼쪽. x: seed, y: 후보 특징 6개, 칸 = 커뮤니티 vs 무작위 그룹 순열 p (초록 = 차이 있음). 비교: 대부분 차이 없음.", 0.5, 3.72, 5.9, 0.45);
cap(s1, "오른쪽. x: 관측 길이 L, y: core가 무작위보다 목표 정확도에 먼저 도달한 비율, 점선 0.5 = 우연. 비교: 0.24–0.64.", 6.75, 3.72, 6.1, 0.45);
four(s1, [
  ["**b에서 학습률 효과가 없었던 이유는?** 커뮤니티가 학습률을 다르게 줄 만큼 서로 다른가?"],
  ["커뮤니티별 학습률 후보 특징 6개를 **같은 크기 무작위 그룹과 비교**(순열 1,000회). 평가 지표를 **수렴속도**로 바꿔 재분석."],
  ["학습률을 나누려면 그 근거가 **커뮤니티마다 달라야** 한다. 끝 손실이 같아도 **더 빨리** 도달할 수는 있다(사용자 제안)."],
  ["30칸 중 유의 3칸, 일관된 특징 없음. 수렴속도도 **우연**. → 원인은 **규칙**이거나 **커뮤니티 자체의 흔들림**. 커뮤니티부터 점검."],
], 0.6, 4.25, 12.2, [0.6, 0.6, 0.6, 0.75]);
term(s1, "q̄: 커뮤니티 평균 방향 유지도 · 순열 p: 무작위 그룹이 실제만큼 다를 확률");

// ---------- c-2 ----------
let s2 = slide("c-2. 30장 probe 하나의 그래디언트는 잡음이 지배한다", "RQ3 강건성",
`[발표] (9:40) 커뮤니티 자체가 믿을 만한지 봤습니다. 사용자 질문은 "batch 1에서 고른 네트워크를 다른 probe에 그대로 써도 되나?"였습니다. 같은 step, 같은 뉴런인데도 30장 batch가 바뀌면 그래디언트 방향이 거의 무관했습니다. 그래서 여러 batch를 평균한 그래디언트로 네트워크를 다시 만들었고, 같은 창의 분할 일치도가 2–3배 올랐습니다. 이것이 v3입니다.

[그림 R5 상세, 세 패널]
(a) 무엇: 서로 다른 30장 probe에서 잰 그래디언트가 얼마나 같은 방향인지.
- x축: step 구간(1–20, 21–100, 101–200, 201–400, 401–600, 601–800, 801–1000).
- y축: batch 간 그래디언트 코사인 평균(seed 0, 같은 뉴런·같은 step).
- 결과: 0.28(step 1–100) → 0.05(step 200 이후). 학습이 진행될수록 batch마다 방향이 거의 무관해짐.
(b) 무엇: 같은 5-step 창에서 두 네트워크가 같은 커뮤니티 분할을 내는지.
- x축: step 창(1–50, 51–100, 101–150, 151–200), y축: 같은 창 분할 ARI(1 = 동일, 0 = 우연).
- 파랑 = 여러 batch 평균 네트워크(묶음 A: probe 1–25, 750장 vs 묶음 B: probe 26–50), 회색 점선 = 단일 batch(batch 1 vs 2). seed 5개 각각 선 하나.
- 결과: 단일 batch 0.04–0.24 → 평균 0.17–0.45로 2–3배.
(c) 무엇: 기준 네트워크 '한 장'을 고른 결과가 측정마다 같은지.
- x축: v2 단일 batch 기준(L = 1000, batch 1–5 쌍) / v3 평균 기준(묶음 A vs B), y축: 고른 기준 분할끼리의 ARI.
- 결과: 둘 다 대부분 0.25 이하. 평균해도 '한 장 고르기'는 여전히 불안정 → d-1에서 다룸.`);
img(s2, "docs/figures/R5_batch_dependence_v3_agreement.png", 0.5, 1.12, 12.3, 2.55, "R5");
cap(s2, "그림. (a) x: step 구간, y: batch 간 그래디언트 코사인. (b) x: step 창, y: 같은 창 분할 ARI, 파랑 = 평균 750장(A vs B), 회색 = 단일 batch. (c) x: v2 단일 / v3 평균 기준, y: 고른 기준 분할 간 ARI. 비교: 평균하면 같은 창 일치도 2–3배, 한 장 선정은 여전히 불안정.", 0.9, 3.7, 11.5, 0.45);
four(s2, [
  ["**커뮤니티 자체가 믿을 만한가?** (사용자: batch 1에서 고른 네트워크를 다른 probe에 그대로 써도 되나?)"],
  ["같은 step·뉴런에서 **batch끼리 그래디언트 코사인**. 여러 batch를 **평균한 네트워크** 두 묶음(A: probe 1–25, B: 26–50)의 같은 창 분할 일치도(ARI)."],
  ["batch가 바뀌어도 방향이 같아야 그 위의 엣지·커뮤니티가 **모델의 성질**이다. 다르면 **batch 잡음**을 잰 것."],
  ["단일 batch 코사인 **0.28 → 0.05**. 평균하면 같은 창 ARI **0.04–0.24 → 0.17–0.45**. → **여러 batch 평균 + 이른 구간(≤ 200 step)**으로 네트워크 재구성(v3, 사용자 결정)."],
], 0.6, 4.25, 12.2, [0.6, 0.75, 0.6, 0.75]);
term(s2, "묶음 A/B: probe 1–25 / 26–50 그래디언트 평균 · ARI: 두 분할의 일치도");

// ---------- c 정리: a와 모순인가 ----------
let s2b = slide("c 정리. 구조는 있다. 그런데 왜 학습률로 쓸 수 없나", "RQ1 ↔ RQ2",
`[발표] (10:00) 여기서 한 번 정리하겠습니다. c의 결과가 a에서 말한 "구조가 있다"를 뒤집는 것은 아닙니다. 세 결과는 서로 다른 것을 봤습니다.
a는 그래프 한 장 안에서, 함께 움직이는 패턴으로 묶인 구조가 무작위보다 뚜렷한지 봤습니다. 기준 분할 66개가 모두 통과했고, 여기엔 다른 probe로 만든 그래프와 평균 그래프도 들어 있습니다. 그래서 어떤 batch로 재도 구조는 있습니다.
c-1은 그렇게 묶인 그룹끼리, 학습률을 정할 수준이 다른지 봤습니다. 다르지 않았습니다. 함께 움직인다고 해서 필요한 학습률이 다른 것은 아닙니다.
c-2는 batch가 바뀌면 같은 구조가 나오는지 봤습니다. 다른 구조가 나왔습니다. 구조가 없는 것이 아니라, 어떤 구조인지가 측정에 따라 달라집니다.
한 가지 주의할 점이 있습니다. a의 N₃ 결과와 다음 창 예측력은 seed 42, probe 1 하나에서 얻었기 때문에, 그 batch에 특화된 구조를 잰 것일 수 있습니다.

[슬라이드 구성] 그림 없음. 세 칸은 각 실험이 무엇을 봤고 무엇을 알았는지, 아래 남색 문장은 세 결과를 합친 결론, 맨 아래 회색 줄은 a 결과의 한계.`);
const cols3 = [
  ["a가 본 것", "그래프 한 장 안의 구조", ["뉴런들이 **함께 움직이는 패턴**(상관)으로 묶인 구조가 무작위보다 뚜렷한가?", "→ **예.** 기준 분할 66개 모두 재배선 그래프보다 모듈러리티가 높음. probe 2–5, v3 평균 그래프 포함.", "**어떤 batch로 재도 구조는 있다.**"]],
  ["c-1이 본 것", "그룹끼리의 수준 차이", ["묶인 그룹끼리 학습률을 정할 **수준**(크기·곡률·방향 유지도)이 다른가?", "→ **아니오.** 30칸 중 유의 3칸, 일관된 특징 없음.", "**함께 움직인다 ≠ 필요한 학습률이 다르다.**"]],
  ["c-2가 본 것", "측정 batch 사이의 일치", ["batch가 바뀌어도 **같은 구조**가 나오는가?", "→ **아니오.** 단일 batch끼리 같은 창 ARI 0.04–0.24. 평균하면 0.17–0.45.", "**구조가 없는 게 아니라, 어떤 구조인지가 batch마다 달라진다.**"]],
];
cols3.forEach(([h, sub, lines], i) => {
  const x = 0.5 + i * 4.15, w = 3.95;
  s2b.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.3, w, h: 2.85, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.08 });
  txt(s2b, h, { x: x + 0.2, y: 1.42, w: w - 0.4, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
  txt(s2b, sub, { x: x + 0.2, y: 1.82, w: w - 0.4, h: 0.3, fontSize: 11, color: C.accent3 });
  txt(s2b, rich(lines), { x: x + 0.2, y: 2.2, w: w - 0.4, h: 2.55, fontSize: 13, color: C.text1, paraSpaceAfter: 8 });
});
bridge(s2b, ["구조는 매번 뚜렷하다. 그러나 ① 학습률을 가를 수준 차이가 없고, ② 어떤 구조인지가 측정 batch마다 달라진다.", "→ 측정부터 안정시키자: 여러 batch 평균 + 이른 구간 (v3)"], 4.45);
txt(s2b, rich(["**주의**: a의 N₃(228 vs 39)와 다음 창 예측력(0.218 vs 0.10)은 seed 42, **probe 1 하나**의 결과라 그 batch에 특화된 구조일 수 있다."]), { x: 0.6, y: 5.55, w: 12.1, h: 0.4, fontSize: 12, color: "5A6270" });

// ---------- d-1 ----------
let s3 = slide("d-1. 평균하면 구조는 안정, 기준 한 장은 묶음마다 다름", "RQ3 강건성",
`[발표] (10:05) c-2에서 30장 한 묶음으로 잰 구조는 batch마다 달랐습니다. 그래서 v3에서는 probe 25개(750장)의 그래디언트를 평균해 네트워크를 만들었고, 서로 겹치지 않는 두 묶음 A(probe 1–25)와 B(probe 26–50)로 따로 만들어 비교했습니다.
확인할 것은 두 단계입니다. 첫째, 같은 5-step 창에서 A와 B의 커뮤니티 분할이 같아지는가. 둘째, 학습률에 실제로 쓰는 '기준 네트워크 한 장'도 같아지는가. 학습률 그룹은 이 한 장의 커뮤니티로 나누기 때문에, 창별 구조가 비슷해도 고르는 한 장이 다르면 학습률 배정은 달라집니다. 그래서 두 단계를 따로 봤습니다.
기준 한 장은 기존 절차 그대로 골랐습니다. core 점수 1위 그룹을 정하고, 그 core가 한 커뮤니티에 함께 있는 창들 중에서 다른 모든 창과의 평균 ARI가 가장 높은, 즉 가장 대표적인 창을 고릅니다.
결과: 첫째 단계는 개선됐습니다. 같은 창 A–B 분할 ARI가 0.17–0.45로, 단일 batch의 0.04–0.24보다 2–3배 높습니다. 둘째 단계는 아닙니다. A와 B가 고른 기준 분할끼리 ARI는 대부분 −0.02–0.25였습니다. 오른쪽 그림처럼 seed 42, L = 200에서 A는 step 171–175, B는 step 56–60을 골랐고 core도 달랐습니다. 그래서 어느 한 장을 정답으로 정할 수 없었고, 두 묶음을 각각 튜닝해 둘 다에서 잘 되면 강건하다고 보기로 했습니다(사용자 결정).

[그림 상세: 묶음 A와 B가 고른 기준 네트워크]
- 무엇: 같은 모델(seed 42), 같은 관측 길이(L = 200, step 1–200 관측)에서 묶음 A(probe 1–25 평균)와 묶음 B(probe 26–50 평균)가 각각 고른 기준 네트워크.
- 왼쪽 A: step 171–175, core {n4, n16}, 모듈러리티 Q 0.475. 오른쪽 B: step 56–60, core {n17, n29}, Q 0.468.
- 배치: ForceAtlas2(엣지 점수를 가중치로, 강하게 이어진 뉴런끼리 가까이). 색 = 커뮤니티, 모양 = 층(원 = 은닉1 n1–10, 네모 = 은닉2 n11–30, 세모 = 출력 n31–40), 굵은 테두리 = core, 선 굵기 = 엣지 점수(0.5 초과만 연결).
- 비교: 둘 다 Q가 0.47 수준으로 구조는 뚜렷. 그러나 고른 시점(171 vs 56 step), 분할, core가 모두 다름.
- 숫자 근거: 같은 창 A–B 분할 ARI 0.17–0.45(단일 batch 0.04–0.24). 고른 기준 분할끼리 ARI는 대부분 −0.02–0.25. L = 100, 150, 200 × seed 0–3, 42 기준.`);
img(s3, "docs/figures/N2_v3_setA_steps0171-0175_fa2.png", 6.75, 1.1, 3.0, 3.2, "v3 A");
img(s3, "docs/figures/N3_v3_setB_steps0056-0060_fa2.png", 9.85, 1.1, 3.0, 3.2, "v3 B");
cap(s3, "그림. seed 42, L = 200. 왼쪽 묶음 A가 고른 기준 한 장(step 171–175, core {n4,n16}, Q 0.475), 오른쪽 묶음 B가 고른 한 장(step 56–60, core {n17,n29}, Q 0.468). 색 = 커뮤니티, 모양 = 층. 비교: 구조는 둘 다 뚜렷하지만 고른 시점·core가 다르다.", 6.75, 4.35, 6.1, 0.75);
four(s3, [
  ["batch를 평균하면 ① **창마다 생기는 구조**가 batch와 무관해지는가? ② 학습률에 쓰는 **기준 한 장**도 같아지는가?"],
  ["probe 1–25(750장) 평균 = **묶음 A**, 26–50 평균 = **묶음 B**로 5 step마다 네트워크 생성.",
   "① 같은 창의 A·B 분할 ARI 비교.",
   "② 각 묶음에 **기존 절차**(core 점수 1위 → core가 함께 있는 창 중 다른 창들과 평균 ARI가 가장 높은 한 장)를 적용해, 고른 분할끼리 ARI 비교.",
   "L = 100/150/200 × seed 5개."],
  ["학습률 그룹은 **기준 한 장의 커뮤니티**로 나눈다. 창별 구조가 같아도 **고르는 한 장이 다르면 학습률 배정이 달라지므로** ①과 ②를 따로 본다."],
  ["① ARI **0.17–0.45**(단일 batch 0.04–0.24) → **평균하면 구조는 안정**.",
   "② 대부분 **−0.02–0.25**. 예) seed 42, L = 200: A는 step 171–175, B는 56–60을 고름 → **기준 한 장을 하나로 정할 수 없다**.",
   "→ 두 묶음을 **각각 튜닝**하고, 둘 다 잘 되면 강건하다고 본다(사용자 결정)."],
], 0.5, 1.2, 6.05, [0.75, 1.75, 0.95, 1.55], 12);
bridge(s3, ["어떤 분할이든, 학습률을 규칙 대신 직접 찾으면 네트워크가 쓸모 있을까?"], 6.2);

// ---------- d-2 ----------
let s4 = slide("d-2. 튜닝해도 network ≈ random, 층만 유효", "RQ2 재검증",
`[발표] (10:35) 이번엔 규칙 대신 학습률을 직접 찾았습니다. 그룹마다 학습률 배수를 검증 세트로 채점하며 고치는 튜닝입니다. 튜닝은 어떤 규칙이 고를 수 있는 값보다 넓게 찾기 때문에 상한선 역할을 합니다. 그래도 네트워크 분할은 무작위 분할과 같았고, 효과가 있었던 건 층별 그룹뿐이었습니다. 같은 틀이 층 효과는 잡았으니, 이 음성 결과는 검정력 부족 때문이 아닙니다.

[그림 R6 상세, 세 패널]
- 공통 설정: v3 평균 네트워크(묶음 A, B), 분기 step L = 100/150/200, seed 5개. 그룹별 학습률 배수 ×¼, ×½, ×2, ×4 좌표 탐색 2회(검증 = probe 26–50), 최종 평가 = probe 51–100 + 시험 세트. 비교 그룹: network(기준 분할), layer(층 3그룹), single(단일 lr), random(같은 크기 무작위 분할 10개). Adam과 SGD. 총 60조합 810회.
(a) 무엇: network 분할이 무작위 분할 10개 중 몇 등인지.
- x축: network의 무작위 10개 대비 백분위(0.5 = 우연), y축: 조합 수. 보라 = Adam(평균 0.56), 파랑 = SGD(평균 0.48).
- 결과: 0–1에 고르게 퍼짐. 무작위와 구별 안 됨.
(b) 무엇: 그룹 튜닝이 단일 lr 튜닝보다 나은지.
- x축: 옵티마이저 × 그룹(adam/sgd × network, layer, random), y축: 단일 lr 튜닝 대비 손실면적비(1보다 작으면 좋음).
- 결과: SGD layer만 약 1.5% 좋음(0.985). network·random은 1 근처(검증 세트 과적합).
(c) 무엇: 튜닝 전체를 튜닝 안 한 Adam 0.001과 비교.
- x축: 조건, y축: Adam 0.001 대비 손실면적비.
- 결과: 튜닝 Adam(최적 lr 약 0.004)이 가장 좋음. 튜닝 SGD보다 약 9% 좋음. 'Adam 0.001이 최적이 아니었다'는 뜻일 뿐, 네트워크나 SGD의 이득이 아님.`);
img(s4, "docs/figures/R6_v3_tuning.png", 0.5, 1.12, 12.3, 2.55, "R6");
cap(s4, "그림. (a) x: network의 무작위 10개 대비 백분위, y: 조합 수, 색 = Adam·SGD. (b) x: 옵티마이저 × 그룹, y: 단일 lr 튜닝 대비 손실면적비. (c) x: 조건, y: Adam 0.001 대비 손실면적비. 비교: network = random, SGD layer만 좋음.", 0.9, 3.7, 11.5, 0.45);
four(s4, [
  ["**규칙 대신 학습률을 직접 찾으면** 네트워크 분할이 무작위보다 나은가?"],
  ["그룹별 학습률 배수(×¼–×4)를 **검증 세트로 채점 → 수정 → 재채점**(좌표 탐색 2회). network / 층 3그룹 / 단일 lr / 무작위 10개, **Adam과 SGD**, 60조합 810회."],
  ["튜닝은 어떤 규칙이 고를 값보다 넓게 찾는 **상한선**. Adam은 이미 파라미터별로 적응해 그룹 차이를 덮을 수 있어 **SGD**도 본다(사용자 제안)."],
  ["network 백분위 **Adam 0.56 · SGD 0.48(우연)**. 효과는 **층 3그룹(SGD 0.985)**뿐. 같은 틀이 층 효과는 잡으므로 **검정력 부족이 아니다**."],
], 0.6, 4.2, 12.2, [0.55, 0.7, 0.7, 0.7]);
term(s4, "손실면적비: 1보다 작으면 좋음 · 튜닝 Adam(0.004)이 튜닝 SGD보다 약 9% 좋음");

// ---------- e ----------
let s5 = slide("e. 층 안을 커뮤니티로 나눠도 무작위와 같다", "RQ2 재검증",
`[발표] (11:00) d-2에서 효과가 확인된 구조는 층뿐이었습니다. 그래서 마지막으로, 네트워크가 층 위에 정보를 더하는지 봤습니다.
'층 × 커뮤니티 세분'은 기준 분할의 커뮤니티를 층 경계에서 한 번 더 자른 것입니다. 같은 층이면서 같은 커뮤니티에 속한 뉴런만 한 그룹이 되고, 그룹마다 학습률 배수를 하나씩 둡니다. 예를 들어 seed 42, 묶음 A, L = 200의 기준 분할은 커뮤니티가 6개인데, 그중 한 커뮤니티 {n2, n5, n9, n10, n11, n13, n19, n23, n31, n37, n40}은 세 층에 걸쳐 있으므로 은닉1 {n2, n5, n9, n10}, 은닉2 {n11, n13, n19, n23}, 출력 {n31, n37, n40}의 세 그룹으로 갈라집니다. 이렇게 하면 이 경우 12그룹이 되고, 30조합 전체로는 9–21그룹(중앙값 14)입니다.
대조군은 각 층 안에서 커뮤니티 라벨만 무작위로 섞은 세분 10개입니다. 층별 그룹 수와 크기가 똑같으므로, 차이가 나면 그것은 '어떤 뉴런끼리 묶었는가', 즉 네트워크 덕분입니다.
결과는 백분위 0.51로 우연 수준이었고, 손실면적비도 층 3그룹 0.985, 층×커뮤니티 0.986, 층×무작위 0.983으로 구별되지 않았습니다. 이 설정에서 학습률에 쓸모 있었던 구조는 층, 즉 그래디언트 크기 수준뿐이었습니다. 다만 이것은 '학습률을 정할 네트워크 구조를 찾지 못했다'는 뜻이지, 네트워크로는 원리적으로 불가능하다는 뜻은 아닙니다. 시험한 범위는 MNIST 작은 MLP, SGD 튜닝, 현재 엣지 정의와 기준 한 장 선정 방식입니다.

[그림 R8 상세, 두 패널]
- 공통 설정: SGD, 묶음 A/B × L = 100/150/200 × seed 5개 = 30조합, 330회. 그룹 = 층 × 커뮤니티(같은 층·같은 커뮤니티 뉴런이 한 그룹). 대조군 = 각 층 안에서 커뮤니티 라벨만 섞은 무작위 세분 10개(층별 그룹 수·크기 동일). 학습률은 d-2와 같은 튜닝(전역 lr 격자 → 그룹 배수 ×¼–×4 좌표 탐색 2회, 검증 probe 1–25, 평가 probe 51–100 + 시험 세트).
(a) 무엇: 층×커뮤니티가 층×무작위 10개 중 몇 등인지.
- x축: 층×무작위 대비 백분위(0.5 = 우연), y축: 조합 수. 주황 점선 = 평균 0.51.
- 결과: 0–1에 퍼짐. 무작위와 구별 안 됨.
(b) 무엇: 세 조건의 실제 성능.
- x축: 층 3그룹 / 층×커뮤니티 / 층×무작위(10개 중앙값), y축: 단일 lr 튜닝 대비 손실면적비(1보다 작으면 좋음). 회색 선 = 같은 조합끼리 연결.
- 결과: 0.985 / 0.986 / 0.983. 세 조건이 구별되지 않음. 층만으로 얻는 이득에 네트워크가 더하는 것이 없음.`);
img(s5, "docs/figures/R8_layer_network_subdivision.png", 0.5, 1.1, 12.3, 2.3, "R8");
cap(s5, "그림. (a) x: 층×무작위 10개 대비 백분위, y: 조합 수, 주황 = 평균 0.51. (b) x: 조건, y: 단일 lr 대비 손실면적비, 회색 선 = 같은 조합.", 0.9, 3.38, 11.5, 0.32);
four(s5, [
  ["효과가 확인된 구조는 층뿐(d-2). **네트워크가 층 위에 추가 정보를 주는가?**"],
  ["**층 × 커뮤니티 세분**: 기준 분할의 커뮤니티를 **층 경계에서 한 번 더 자른다**. 같은 층·같은 커뮤니티 뉴런만 한 그룹, 그룹마다 학습률 배수 하나.",
   "예) seed 42·A·L=200: 세 층에 걸친 커뮤니티 {n2,n5,n9,n10,n11,n13,n19,n23,n31,n37,n40} → 은닉1 {n2,n5,n9,n10} · 은닉2 {n11,n13,n19,n23} · 출력 {n31,n37,n40}. 커뮤니티 6개 → **12그룹**(30조합 9–21, 중앙 14).",
   "대조: **각 층 안에서 커뮤니티 라벨만 섞은 무작위 세분 10개**. SGD 튜닝, 30조합 330회."],
  ["층 효과는 이미 가진 채, 무작위와 **층별 그룹 수·크기를 똑같이** 맞춰야 차이를 **'어떤 뉴런끼리 묶었는가'(네트워크) 덕**으로 볼 수 있다."],
  ["백분위 **0.51(우연)**. 손실면적비 층 3그룹 0.985 · 층×커뮤니티 0.986 · 층×무작위 0.983.",
   "→ **학습률을 정할 네트워크 구조는 찾지 못했다.** 쓸모 있던 구조는 층(크기 수준)뿐. 범위: MNIST MLP, SGD 튜닝, 현 엣지 정의·기준 한 장 선정."],
], 0.6, 3.82, 12.2, [0.42, 1.38, 0.5, 0.8], 12);

// ---------- d-2 v2 (2026-12-13 밤: 문장형 + 사용자 질문 2개 답) ----------
let s4b = slide("d-2. 튜닝해도 network ≈ random", "RQ2 재검증",
`[발표] 학습률 업데이트 규칙 대신 학습률을 직접 찾아봤습니다.
의도: 학습률을 정하는 규칙이 틀렸을 가능성을 배제하기 위해, 규칙 대신 각 그룹에 가장 잘 맞는 학습률을 직접 찾았을 때 네트워크 분할이 무작위 분할보다 나은지 확인합니다.
방법: ① 공통 학습률. Adam은 0.001×2⁻⁴부터 0.001×2³까지(0.0000625, 0.000125, 0.00025, 0.0005, 0.001, 0.002, 0.004, 0.008), SGD는 0.1×2⁻⁵부터 0.1×2²까지 후보 8개를 둡니다. 후보마다 step L의 모델에서 출발해 모든 뉴런에 같은 학습률로 1,000 step 학습하고, 매 step 검증 세트의 손실을 잰 뒤 그 평균을 점수로 합니다. 검증 세트는 네트워크 측정에 쓰지 않은 다른 묶음의 probe 25개(750장)입니다. 점수가 가장 낮은 후보를 고르고, 그 후보가 격자 끝이면 한 칸 더 넓혀 확인합니다. ② 그룹 배수. 모든 그룹의 배수를 1로 두고 시작해, 그룹 하나만 학습률을 ×¼, ×½, ×2, ×4로 바꾼 네 경우를 ①과 같은 방식으로 채점합니다. 넷 중 가장 좋은 점수가 현재 점수보다 낮을 때만 그 배수를 적용하고, 아니면 그대로 둡니다. 이것을 모든 그룹에 차례로 하고, 전체를 두 번 반복합니다. ③ 평가. 찾은 학습률과 배수로 2,000 step 학습해, 튜닝에 쓰지 않은 평가 세트(probe 51–100 + 시험 세트)에서 손실곡선 아래 넓이를 잽니다. 그룹은 네트워크 커뮤니티, 층 3개, 단일 학습률, 그룹 크기가 같은 무작위 분할 10개이고, Adam과 SGD 각각 seed 5개 × 관측 길이 3개 × 측정 묶음 2개 = 30조합, 총 810회입니다.
방법의 이유: 직접 튜닝은 어떤 규칙이 고를 수 있는 값보다 넓게 찾기 때문에 네트워크 분할로 얻을 수 있는 성능의 상한선 역할을 합니다. Adam은 이미 파라미터마다 학습률을 스스로 조정해 그룹 간 차이를 덮을 수 있으므로, 그런 조정이 없는 SGD에서도 확인했습니다.
결론: 네트워크 분할은 무작위 분할 10개 사이에서 평균 백분위 Adam 0.56, SGD 0.48로 우연 수준이었습니다. 단일 학습률보다 나아진 것은 SGD의 층 3그룹(손실면적 약 1.5% 감소)뿐입니다. 같은 실험 틀이 층 효과는 잡아냈으므로, 네트워크에서 효과가 보이지 않은 것은 검정력이 부족해서가 아닙니다.

[예상 질문 1] 학습률이 너무 커서 그런 것 아닌가?
Adam의 전체 학습률은 0.001을 가운데에 둔 격자(0.0000625–0.008, 2배 간격)에서 검증 손실이 가장 낮은 값으로 골랐고, 격자 끝이 최선이면 한 칸 더 넓혀 확인했습니다. 30개 조합 모두에서 0.001보다 큰 0.002–0.008(중앙값 0.004)이 선택되었으므로, 0.001은 이 구간에서 오히려 작은 값이었습니다. ×¼–×4는 0.001이 아니라 이렇게 찾은 학습률에 곱하는 배수이며, 검증 손실이 줄어들 때만 채택하고 발산하면 버리므로 지나치게 큰 학습률은 자동으로 걸러집니다. network와 무작위 분할은 같은 후보와 같은 규칙으로 탐색했으므로, 학습률 범위 때문에 network만 불리해질 수는 없습니다.

[예상 질문 2] 왜 평가 손실곡선 아래 넓이인가?
이 연구의 목표는 학습률 공유 단위로 학습을 더 빠르고 더 잘 되게 만드는 것이므로, 속도와 도달 수준을 함께 반영하는 지표가 필요했습니다. 손실곡선 아래 넓이는 손실이 빨리 떨어질수록, 낮은 값에 머물수록 작아지므로 두 가지를 하나의 숫자로 담습니다. 최종 정확도는 분기 시점에 이미 0.89 수준이라 차이가 거의 나지 않는 천장 효과가 있었습니다. 이 기준은 설계 개정 때 정한 것(손실곡선 면적·가속 비율)이고, 목표 정확도 도달 step으로 재분석한 결과(R4)도 같은 판정이었습니다.

[그림 R6 상세]
(a) 각 조합에서 네트워크 분할이 무작위 분할 10개 중 몇 번째인지를 백분위로 나타낸 분포입니다. x축은 백분위(0.5 = 우연), y축은 조합 수, 보라는 Adam(평균 0.56), 파랑은 SGD(평균 0.48)입니다. 네트워크가 더 좋다면 1 쪽에 몰려야 하지만 0에서 1까지 고르게 흩어져 있습니다.
(b) 단일 학습률 튜닝 대비 손실면적비입니다. x축은 옵티마이저 × 그룹, y축은 손실면적비(1보다 작으면 더 좋음)이며, SGD의 층 그룹만 1보다 작습니다(약 0.985).
(c) 튜닝하지 않은 Adam 0.001 대비 손실면적비입니다. 학습률만 튜닝한 Adam이 가장 좋습니다(약 0.87). 이는 0.001이 최적값이 아니었다는 뜻이지 네트워크나 SGD의 성과가 아닙니다.`);
img(s4b, "docs/figures/R6_v3_tuning.png", 0.5, 1.02, 12.3, 1.8, "R6");
cap(s4b, "그림. (a) network의 무작위 10개 대비 백분위(0.5 = 우연). (b) 단일 학습률 대비 손실면적비(< 1 좋음). (c) Adam 0.001 대비 손실면적비. 상세는 노트.", 0.9, 2.82, 11.5, 0.28);
four(s4b, [
  ["학습률을 정하는 **규칙이 틀렸을 가능성을 배제**하기 위해, 각 그룹에 가장 잘 맞는 학습률을 **직접 찾았을 때도** 네트워크 분할이 무작위보다 나은지 확인한다."],
  ["**① 공통 학습률:** 후보 8개(Adam 0.001×2⁻⁴ ~ 0.001×2³ = 0.0000625 ~ 0.008)마다 모든 뉴런에 같은 학습률로 1,000 step 학습하고, **네트워크 측정에 쓰지 않은 검증 세트**(다른 묶음 probe 25개, 750장)의 손실 평균이 **가장 낮은 후보를 고른다**. 끝 값이 최선이면 한 칸 더 넓혀 본다.",
   "**② 그룹 배수:** 고른 학습률에서 **그룹 하나만** ×¼, ×½, ×2, ×4로 바꿔 ①과 같이 채점하고, 넷 중 최선이 **현재보다 손실이 낮을 때만 그 배수를 적용**한다. 모든 그룹에 차례로 하고, 이 과정을 두 번 반복한다.",
   "**③ 평가:** 찾은 학습률로 2,000 step 학습해 **튜닝에 쓰지 않은 평가 세트**(probe 51–100 + 시험 세트)의 손실곡선 아래 넓이를 비교한다. 그룹은 네트워크 커뮤니티 · 층 3개 · 단일 · 크기가 같은 무작위 10개, Adam·SGD 각 30조합."],
  ["직접 튜닝은 어떤 규칙보다 넓게 찾으므로 네트워크 분할로 얻을 수 있는 **성능의 상한선**이다. Adam은 파라미터마다 학습률을 스스로 조정해 그룹 차이를 덮을 수 있어 **SGD에서도** 확인했다."],
  ["네트워크 분할의 백분위는 **Adam 0.56, SGD 0.48로 우연 수준**이었다. 나아진 것은 **SGD의 층 3그룹(약 1.5%)뿐**이며, 같은 틀이 층 효과는 잡았으므로 **검정력 부족이 아니다**."],
], 0.5, 3.18, 12.3, [0.45, 1.3, 0.5, 0.5], 10.5);
const QA = [
  ["Q. 학습률이 너무 커서 그런 것 아닌가?", "①에서 30조합이 각각 고른 값이 **0.002–0.008(중앙 0.004)**로, 모두 0.001보다 컸다. ×¼–×4는 이 값에 곱하는 배수이며 **손실이 줄 때만 채택**하므로 지나치게 큰 값은 걸러진다. network와 무작위는 **같은 후보·같은 규칙**으로 탐색했다."],
  ["Q. 왜 평가 손실곡선 아래 넓이인가?", "목표가 학습을 **더 빠르고 더 잘** 되게 하는 것이므로, 손실이 빨리 떨어지고 낮게 머물수록 작아지는 넓이로 **속도와 수준을 함께** 쟀다. 최종 정확도는 분기 시점에 이미 0.89라 **천장 효과**가 있다. 도달 step 재분석(R4)도 같은 판정."],
];
QA.forEach(([q, a], k) => {
  const x = 0.5 + k * 6.22;
  s4b.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 6.02, w: 6.08, h: 1.0, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.06 });
  txt(s4b, rich(["**" + q + "**", a]), { x: x + 0.1, y: 6.03, w: 5.9, h: 0.98, fontSize: 9.5, color: C.text1, valign: "middle", paraSpaceAfter: 1 });
});

// ---------- 결론 (2026-12-13 재작성: 이 한 장만 봐도 a→e 흐름이 보이도록) ----------
sec("결론");
let s6 = slide("결론: 구조는 있지만, 학습률을 나눌 구조는 찾지 못했다", null,
`[발표] (11:40) 지금까지의 흐름을 한 장으로 정리하겠습니다.
a. 먼저 그래디언트 공동변동 네트워크에 구조가 있는지 봤습니다. 있습니다. 기준 분할 66개 모두 차수를 유지한 무작위 재배선보다 모듈러리티가 높았고, 엣지 그룹은 '자주'가 아니라 '길게' 함께 움직였으며(N₃ 228쌍 vs 우연 39), 다음 구간에도 함께 움직였습니다(0.218 vs 0.10).
b. 그래서 그 커뮤니티로 학습률을 나눠 봤습니다. 무작위로 나눈 것과 구별되지 않았고, seed 42에서 보였던 95%는 다른 seed에서 재현되지 않았습니다.
c. 왜 안 되는지 두 가지를 확인했습니다. 커뮤니티끼리 학습률과 관련된 성질이 다르지 않았고, 30장 probe 하나로 잰 구조는 측정 batch마다 달랐습니다.
d. 그래서 750장을 평균해 측정을 안정시키고, 규칙 대신 학습률을 직접 튜닝했습니다. 구조 일치도는 2–3배 좋아졌지만 학습률에 쓸 기준 한 장은 묶음마다 달랐고, 튜닝해도 네트워크 분할은 무작위와 같았습니다. 효과가 있었던 건 층 3그룹뿐이었습니다.
e. 마지막으로 층 안을 커뮤니티로 더 나눠 봤지만 층 안 무작위 세분과 같았습니다.
정리하면, 구조는 있다(RQ1 예). 그러나 이 설정에서 학습률을 나눌 네트워크 구조와 배정 방식은 찾지 못했다(RQ2 아니오). 측정은 평균하면 부분적으로 안정된다(RQ3). 남긴 것은 그래디언트 네트워크를 무작위 모델로 검증하는 틀과, 신뢰할 수 있는 음성 결과입니다.`);
const FLOW = [
  ["a", "구조가 있나?", "**있다.** 기준 분할 66/66이 무작위 재배선보다 모듈러리티 높음. 엣지 그룹은 '길게' 함께(N₃ 228 vs 우연 39), 다음 구간에도 함께 움직임(0.218 vs 0.10).", "RQ1 예"],
  ["b", "그 커뮤니티로 학습률을 나누면?", "**무작위 분할과 같다.** 백분위 0.48–0.55. seed 42의 '95%'는 재현 안 됨.", "RQ2 아니오"],
  ["c", "왜 안 되나?", "① 커뮤니티끼리 학습률 관련 성질 **차이 없음**(30칸 중 3칸). ② 30장 probe로 잰 구조는 **batch마다 다름**(ARI 0.03–0.19).", "RQ3 아니오"],
  ["d", "측정을 평균하고(750장) 학습률을 직접 튜닝하면?", "구조 일치도는 2–3배(ARI 0.17–0.45)지만 **기준 한 장은 묶음마다 다름**. 튜닝해도 **network ≈ random**(Adam 0.56 · SGD 0.48). **층 3그룹만** SGD 1.5% 개선.", "RQ3 부분적"],
  ["e", "층 위에 네트워크가 정보를 더하나?", "**아니다.** 층×커뮤니티 = 층×무작위(백분위 0.51).", "RQ2 아니오"],
];
const RH = 0.86; let yy = 1.2;
FLOW.forEach(([k, q, a, rq]) => {
  s6.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: yy, w: 12.33, h: RH - 0.1, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.08 });
  s6.addShape(pres.shapes.OVAL, { x: 0.65, y: yy + (RH - 0.1 - 0.46) / 2, w: 0.46, h: 0.46, fill: { color: NAVY }, line: { type: "none" } });
  txt(s6, k, { x: 0.65, y: yy + (RH - 0.1 - 0.46) / 2, w: 0.46, h: 0.46, fontSize: 15, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  txt(s6, q, { x: 1.3, y: yy, w: 3.2, h: RH - 0.1, fontSize: 13, bold: true, color: NAVY, valign: "middle" });
  txt(s6, rich([a]), { x: 4.6, y: yy, w: 6.75, h: RH - 0.1, fontSize: 12, color: C.text1, valign: "middle" });
  s6.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 11.5, y: yy + (RH - 0.1 - 0.34) / 2, w: 1.2, h: 0.34, fill: { color: C.accent3 }, line: { type: "none" }, rectRadius: 0.17 });
  txt(s6, rq, { x: 11.5, y: yy + (RH - 0.1 - 0.34) / 2, w: 1.2, h: 0.34, fontSize: 11, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  yy += RH;
});
s6.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: yy + 0.08, w: 12.33, h: 0.92, fill: { color: NAVY }, line: { type: "none" }, rectRadius: 0.08 });
txt(s6, rich(["**답**: 그래디언트 공동변동 네트워크에 **구조는 있다**. 그러나 이 설정(MNIST MLP)에서 **학습률을 나눌 네트워크 구조와 배정 방식은 찾지 못했다**. 쓸모 있던 구조는 층(그래디언트 크기 수준)뿐.",
                 "남긴 것: 그래디언트 네트워크를 무작위 모델로 검증하는 틀, 신뢰할 수 있는 음성 결과."]),
  { x: 0.75, y: yy + 0.08, w: 11.9, h: 0.92, fontSize: 12.5, color: "FFFFFF", valign: "middle" });

// ====================== 2026-12-13 밤: 사용자 슬라이드 본문 지침 반영 ======================
// 공통: 문장형, 굵게 = 핵심, 1. 2. 3. 순서, 본문 10.5–12pt, 처음 듣는 청중 기준 용어 정의
function nums(lines) { return lines; }
// ---------- b. 학습률 결정 실험 (용어 정의 + 선정 이유) ----------
let sb = slide("b. 학습률 결정 실험", "RQ2 효용",
`[발표] 이제 a에서 찾은 커뮤니티로 학습률을 나누면 학습이 실제로 나아지는지 확인합니다.
실험 흐름은 세 단계입니다. 먼저 모델을 step 1부터 1000까지 학습하면서 네트워크를 만들고 core와 기준 네트워크를 고릅니다. 다음으로 step 1000의 가중치와 Adam 상태를 저장해 두고, 모든 비교 대상이 이 같은 지점에서 출발해 2,000 step을 더 학습합니다. 이것을 분기라고 부릅니다. 마지막으로 학습에도, 학습률 결정에도 쓰지 않은 평가 세트에서 손실을 비교합니다.
비교 대상은 여섯 가지이고, 각각 넣은 이유가 있습니다. Adam 0.001은 아무것도 바꾸지 않은 기준선입니다. Adam-HD는 이미 알려진 학습률 자동 조정법으로, 우리 방법이 기존 방법보다 나은지 보기 위해 넣었습니다. core 분할은 연구 가설 자체입니다. 직전 스냅샷 분할은 core로 대표 한 장을 고르는 과정이 꼭 필요한지 보기 위해 넣었습니다. 다른 seed 4개는 seed 42의 결과가 우연이 아닌지 보기 위해 넣었습니다. 무작위 분할 20개는 커뮤니티와 크기만 같고 뉴런을 무작위로 묶은 것으로, 효과가 '누구를 묶었는가'에서 오는지 가리는 가장 중요한 대조군입니다.
학습률은 R2라는 규칙으로 정합니다. 커뮤니티마다 그래디언트 방향을 얼마나 꾸준히 유지하는지(q̄)를 재고, 꾸준한 커뮤니티는 학습률을 최대 2배로 키우고 자주 꺾이는 커뮤니티는 최소 절반으로 줄입니다. 학습률 배정은 네트워크에서 잰 값만 쓰기로 했습니다(사용자 결정).`);
txt(sb, rich(["**실험 흐름:** 1. step 1–1000 동안 학습하며 네트워크를 만들고 core와 기준 네트워크를 고른다. 2. step 1000의 가중치와 Adam 상태에서 모든 비교 대상이 똑같이 출발해 2,000 step을 더 학습한다(**분기**). 3. 학습과 학습률 결정에 쓰지 않은 **평가 세트**에서 손실을 비교한다."]),
  { x: 0.5, y: 1.08, w: 12.3, h: 0.62, fontSize: 11.5, color: C.text1 });
const HB = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11 } });
const Rr = (a, b, c) => [{ text: a, options: { bold: true, color: NAVY } }, b, c];
sb.addTable([
  [HB("비교 대상"), HB("무엇인가"), HB("왜 넣었나")],
  Rr("① Adam 0.001", "모든 파라미터에 기본 학습률 0.001을 그대로 쓴다.", "아무것도 바꾸지 않은 기준선이다."),
  Rr("② Adam-HD", "하이퍼그래디언트로 전체 학습률을 매 step 조금씩 고치는 기존 방법이다.", "이미 알려진 학습률 자동 조정법보다 나은지 본다."),
  Rr("③ core 분할 + R2", "기준 네트워크(step 721–725)의 커뮤니티마다 R2로 학습률을 준다.", "연구 가설 자체다."),
  Rr("④ 직전 스냅샷 분할 + R2", "분기 직전 step 996–1000 네트워크의 커뮤니티를 쓴다.", "core로 '대표 한 장'을 고르는 과정이 필요한지 본다."),
  Rr("⑤ 다른 seed 4개", "seed 0–3으로 같은 과정을 반복해 각자 모델에 적용한다.", "seed 42 결과가 우연이 아닌지 본다."),
  Rr("⑥ 무작위 분할 20개 + R2", "③과 커뮤니티 크기는 같고 뉴런만 무작위로 묶는다.", "효과가 '누구를 묶었나'에서 오는지 가리는 핵심 대조군이다."),
], { x: 0.5, y: 1.75, w: 12.3, colW: [2.4, 5.3, 4.6], fontSize: 10.5, color: C.text1, border: { type: "solid", pt: 0.5, color: "C9CED6" }, rowH: 0.36, valign: "middle", margin: 0.05 });
const cardB = (x, w, title, lines) => {
  sb.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.42, w, h: 2.0, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.06 });
  txt(sb, title, { x: x + 0.15, y: 4.47, w: w - 0.3, h: 0.32, fontSize: 12.5, bold: true, color: NAVY });
  txt(sb, rich(lines), { x: x + 0.15, y: 4.8, w: w - 0.3, h: 1.6, fontSize: 10.5, color: C.text1, paraSpaceAfter: 2 });
};
cardB(0.5, 6.05, "학습률 배정 규칙 R2", [
  "커뮤니티마다 **방향 유지도 q̄**를 잰다. q는 연속한 두 step 그래디언트 방향의 코사인으로, 1에 가까울수록 같은 방향으로 꾸준히 내려가고 있다는 뜻이다.",
  "커뮤니티 간 **z점수**(평균과의 차이 ÷ 표준편차)를 −1~1로 잘라 학습률 = 0.001 × 2^z로 정한다. 꾸준한 커뮤니티는 최대 2배, 자주 꺾이는 커뮤니티는 최소 절반이 된다.",
  "네트워크에서 잰 값만 쓰기로 했다(사용자 결정). 하이퍼그래디언트는 ②로만 비교했다."]);
cardB(6.75, 6.05, "평가 방법", [
  "**평가 세트**: 학습과 학습률 결정에 쓰지 않은 probe 51–100과 시험 이미지 1,000장, 모두 2,500장이다.",
  "**손실면적비**: 분기 후 20 step마다 잰 평가 손실 곡선 아래 넓이를 Adam의 넓이로 나눈 값이다. 1보다 작으면 Adam보다 빠르고 낮게 학습했다는 뜻이다.",
  "최종 정확도는 분기 시점에 이미 0.89라 차이가 잘 드러나지 않아 넓이를 썼다. batch 순서를 3가지로 바꿔 반복해 순서 운을 줄였다."]);

// ---------- b 결과 ----------
let sb2 = slide("b 결과. seed 42의 '95%'는 재현되지 않았다", "RQ2 효용",
`[발표] seed 42에서는 core 분할이 무작위 분할 20개 중 95%보다 좋았습니다. 이것이 우연인지 확인하려고 같은 실험을 세 방향으로 반복했습니다. 첫째, seed 0, 1, 2, 3, 42 다섯 개 모델을 각각 처음부터 학습해 자기 네트워크를 자기 모델에 적용했습니다. 둘째, seed 0–3에서 네트워크를 probe 1 대신 probe 2, 3, 4, 5로 만들어 16번 반복했습니다. 셋째, step 1000 대신 처음 500, 200, 100 step만 보고 core를 고른 뒤 그다음 step에서 분기했습니다. 모두 36건이고, 건마다 core 분할이 무작위 분할 20개 중 몇 번째인지를 백분위로 쟀습니다.
결과는 백분위 평균 0.50으로 우연 수준이었습니다. seed 다섯 개 평균은 0.48, 측정 batch 16회 평균은 0.55였고, 모든 조건이 Adam과 1–2% 안에서만 달랐습니다. seed 42의 95%는 무작위 대조군이 없었다면 성과로 오해했을 결과였습니다.

[그림 상세]
(a) x축은 seed, y축은 Adam 대비 손실면적비입니다. 파란 점이 core 분할 + R2, 회색 막대가 무작위 분할 20개의 범위, 보라가 Adam-HD입니다. seed 42에서만 파란 점이 회색 막대 아래쪽에 있습니다.
(b) x축은 core 분할의 무작위 20개 대비 백분위, y축은 36건 중 해당 건수입니다. 효과가 있다면 1 쪽에 몰려야 하지만 0에서 1까지 고르게 퍼져 있습니다.`);
img(sb2, "docs/figures/R2_v2_comparison_core_vs_random.png", 0.5, 1.05, 12.3, 2.45, "R2");
cap(sb2, "그림. (a) seed별 Adam 대비 손실면적비, 파랑 = core 분할, 회색 = 무작위 20개 범위, 보라 = Adam-HD. (b) core 분할의 무작위 대비 백분위 분포, 36건.", 0.9, 3.5, 11.5, 0.3);
four(sb2, [
  ["seed 42에서 본 이득, 즉 core 분할이 **무작위 분할 20개 중 95%보다 좋았던 결과**가 다른 seed, 다른 측정 batch, 다른 관측 길이에서도 나오는지 확인한다."],
  ["같은 실험을 세 방향으로 반복했다. **1.** seed 0, 1, 2, 3, 42 다섯 모델을 각각 학습해 자기 네트워크를 자기 모델에 적용했다. **2.** seed 0–3에서 네트워크를 probe 2–5로 다시 만들어 **16회** 반복했다. **3.** 처음 500, 200, 100 step만 보고 core를 골라 그 직후 분기했다. 모두 36건이며, 건마다 core 분할이 무작위 20개 중 몇 번째인지 백분위로 쟀다."],
  ["seed 하나, batch 하나의 결과는 우연일 수 있다. 무작위 분할도 같은 규칙을 받으므로, **백분위가 0.5 근처면 core로 묶은 효과가 없다**는 뜻이다."],
  ["백분위 평균은 **0.50으로 우연 수준**이었다. seed 다섯 개 평균 0.48, batch 16회 평균 0.55였고, 모든 조건이 **Adam과 1–2% 안**에서만 달랐다. 무작위 대조군이 seed 42의 **거짓 양성을 걸러냈다**."],
], 0.5, 3.9, 12.3, [0.5, 1.05, 0.5, 0.55], 11);
// ---------- c-1 (재작성) ----------
let sc1 = slide("c-1. 커뮤니티끼리 학습률 관련 성질이 다르지 않다", "RQ2 효용",
`[발표] b에서 커뮤니티별 학습률이 효과가 없었던 이유를 찾았습니다. 학습률을 정하는 기존 방법들은 그래디언트의 성질을 근거로 씁니다. 곡률이 크면 작은 학습률이 안전하고, 방향이 꾸준하면 학습률을 키우고 자주 꺾이면 줄입니다. 커뮤니티마다 학습률을 다르게 주려면 이런 근거 값이 커뮤니티마다 달라야 합니다. 그래서 학습률의 근거가 될 수 있는 특징 여섯 개가 커뮤니티끼리 실제로 다른지, seed마다 따로 확인했습니다. 결과는 30칸 중 3칸만 차이가 있었고, 수렴 속도로 바꿔 봐도 우연 수준이었습니다. 원인은 규칙이 틀렸거나 커뮤니티 자체가 측정마다 흔들리는 것 중 하나이므로, 커뮤니티가 믿을 만한지부터 확인했습니다.

[질문 "히트맵 설명좀"에 대한 답 (채팅 원문)]
` + `이 히트맵(R3)의 질문은 "커뮤니티들이 학습률을 다르게 줄 만큼 서로 다른 성질을 갖고 있나?"예요. 학습률을 커뮤니티별로 다르게 주려면 커뮤니티마다 뭔가 달라야 하는데, 그 "뭔가"의 후보 6개를 시험한 거예요.

축
- x축: seed 다섯 개. 각 seed의 v2 모델과 그 기준 분할(커뮤니티 2–3개)이에요.
- y축: 학습률을 정하는 데 쓸 수 있는 후보 특징 6개예요. 관측 구간은 step 976–1000(K = 25 step)이고 probe 1–50을 썼어요.
  - q̄ (R2 input): 커뮤니티 평균 방향 유지도. 실제 b 실험에서 R2 규칙이 쓴 값이에요.
  - trend s(t): 그래디언트 크기가 커지는 중인지 줄어드는 중인지(기울기)
  - osc: 크기 변화 Δs가 +, −로 진동하는지(lag-1 자기상관)
  - vol: 크기 변화가 얼마나 들쭉날쭉한지(std(Δs) / 평균 s)
  - turn log(1−q): 방향이 얼마나 꺾이는지
  - bb curvature: 곡률 추정(실제 이동량 u와 그래디언트 변화 Δg로 계산). 최적 학습률은 곡률에 반비례해요.

칸 안의 숫자 = 순열검정 p값
1. 특징 값을 뉴런마다 구해서 커뮤니티별로 평균을 내요.
2. 커뮤니티 평균들 사이의 분산(커뮤니티끼리 얼마나 다른지)을 계산해요.
3. 같은 크기의 무작위 그룹으로 1,000번 나눠서 같은 분산을 구해요.
4. p = 무작위 그룹이 실제 커뮤니티만큼 또는 더 많이 다른 비율이에요.

p가 작으면(초록) 실제 커뮤니티끼리 무작위보다 확실히 달라요. 크면(빨강) 무작위로 나눈 것과 다를 바 없어요. 굵은 글씨는 p < 0.05예요.

읽는 법과 결과
- 30칸 중 p < 0.05는 3칸뿐이에요(seed 3의 q̄ 0.01, seed 3의 vol 0.02, seed 0의 bb 0.05). 30번 시험하면 우연히 1.5개 정도는 나오는 수준이에요.
- 같은 특징이 여러 seed에서 일관되게 초록인 행이 하나도 없어요.
- R2가 실제로 쓴 q̄는 seed 0–2에서 0.86–0.94예요. 커뮤니티 간 차이가 무작위와 같았다는 뜻이에요. seed 42 칸이 비어 있는 건 이 행을 만든 분석(q_reliability)에서 seed 42를 시험하지 않았기 때문이에요(n/a).
- 코드에서는 probe 반분(1–25 vs 26–50)과 시간 반분의 일치까지 요구했는데, 그 기준을 통과한 건 5개 특징 × 5 seed 중 bb의 seed 0 하나뿐이었어요.

의미: 커뮤니티는 그래디언트가 함께 움직이는 패턴으로 나뉘었지만, 학습률을 정하는 데 필요한 수준(크기, 곡률, 방향 유지도)은 커뮤니티마다 다르지 않았어요. 그래서 R2처럼 수준으로 학습률을 배정하면 무작위 분할과 차이가 없었던 거예요. 슬라이드 제목 "'패턴'으로 나뉘고 '수준'으로 배정"이 이 뜻이에요.
` + `
[오른쪽 그림 R4]
b 실험의 정확도 곡선을 새 학습 없이 다시 읽었습니다. 목표 정확도 0.85, 0.88, 0.90을 미리 정하고, 평가 세트 정확도가 목표를 처음 넘은 step을 셌습니다. y축은 core 분할이 무작위 분할 20개보다 먼저 도달한 비율이고 0.5가 우연입니다. x축은 관측 길이 L입니다. 모든 점이 0.24–0.64로 0.5 근처에 있습니다.`);
img(sc1, "docs/figures/R3_community_feature_reliability.png", 0.5, 1.05, 5.9, 2.2, "R3");
img(sc1, "docs/figures/R4_convergence_speed.png", 6.75, 1.05, 6.1, 2.2, "R4");
cap(sc1, "왼쪽. seed마다 특징 6개의 순열검정 p값, 초록 = 커뮤니티끼리 무작위보다 다름. 오른쪽. core가 무작위보다 목표 정확도에 먼저 도달한 비율, 0.5 = 우연.", 0.9, 3.27, 11.5, 0.3);
four(sc1, [
  ["b에서 효과가 없었던 이유를 찾는다. 학습률을 정하는 기존 방법은 그래디언트 성질을 근거로 쓴다. **곡률이 크면 학습률을 줄이고, 방향이 꾸준하면 키운다.** 커뮤니티마다 학습률을 다르게 주려면 이런 **근거 값이 커뮤니티마다 달라야** 한다. 그래서 seed마다 커뮤니티끼리 이 값들이 실제로 다른지 확인했다."],
  ["**1.** 학습률 근거가 될 특징 6개를 뉴런마다 계산했다: 방향 유지도 q̄(R2가 쓴 값), 크기 추세, 크기 진동, 크기 변동성, 방향 꺾임, 곡률. 분기 직전 step 976–1000, probe 1–50을 썼다.",
   "**2.** 커뮤니티별 평균을 내고, 커뮤니티 평균들 사이의 분산으로 '커뮤니티끼리 얼마나 다른가'를 쟀다.",
   "**3.** 뉴런을 같은 크기의 무작위 그룹으로 **1,000번** 다시 나눠 같은 분산을 구했다(순열검정). p는 무작위 그룹이 실제 커뮤니티만큼 또는 더 다를 비율이고, **p < 0.05면 무작위보다 확실히 다르다**.",
   "**4.** 평가 지표를 목표 정확도에 처음 도달한 step(수렴 속도)으로 바꿔 b 결과를 다시 읽었다."],
  ["커뮤니티 간 차이가 무작위 그룹 간 차이와 비슷하면, 그 특징으로 학습률을 나누는 것은 **무작위로 나누는 것과 같다**. 끝 손실이 같아도 더 빨리 도달할 수는 있어 수렴 속도도 봤다(사용자 제안)."],
  ["30칸 중 **p < 0.05는 3칸**으로, 30번 시험하면 우연히 1.5개쯤 나오는 수준이다. 여러 seed에서 **일관되게 다른 특징은 없었고**, 수렴 속도도 우연 수준(0.24–0.64)이었다. 원인은 **규칙이 틀렸거나 커뮤니티 자체가 측정마다 흔들리는 것**이므로, 커뮤니티가 믿을 만한지부터 확인했다."],
], 0.5, 3.62, 12.3, [0.72, 1.55, 0.5, 0.72], 10.5);

// ---------- c-2 (재작성) ----------
let sc2 = slide("c-2. 30장 probe 하나의 그래디언트는 잡음이 지배한다", "RQ3 강건성",
`[발표] 커뮤니티가 믿을 만한지 확인했습니다. 질문은 'probe 1로 찾은 커뮤니티가 다른 batch에서도 비슷한가'였습니다. 그래디언트 공동변동이 뉴런의 성질이라면, 같은 뉴런이 다른 이미지를 봐도 경향이 같아야 합니다.
중요한 점은 probe는 학습에 쓰지 않고 측정에만 쓴다는 것입니다. 매 step 같은 가중치를 그대로 둔 채 probe마다 그래디언트를 계산하므로, probe끼리의 차이는 입력한 이미지 30장뿐입니다. 이미지 한 장의 그래디언트는 그 이미지 자체 방향에 오차 신호를 곱한 것이어서, 30장의 합은 어떤 이미지가 들어왔는지에 크게 좌우됩니다.
결과는 같은 뉴런, 같은 step인데도 30장만 바뀌면 그래디언트 방향 코사인이 학습 초기 0.28에서 step 200 이후 0.05로 떨어졌습니다. 같은 창의 커뮤니티 분할 일치도도 0.04–0.24로 낮았습니다. probe 25개, 750장을 평균하자 일치도가 0.17–0.45로 2–3배 올랐습니다. 그래서 여러 batch 평균 그래디언트와 학습 초기 구간으로 네트워크를 다시 만들었습니다. 이것이 v3입니다.

[그림 R5 상세]
(a) x축은 step 구간, y축은 서로 다른 probe에서 잰 같은 뉴런의 그래디언트 방향 코사인 평균(seed 0, probe 1–10)입니다. 0.28에서 0.05로 떨어집니다.
(b) x축은 step 창, y축은 같은 창 분할 ARI입니다. 파랑은 750장 평균 묶음 A와 B, 회색은 단일 batch 1과 2입니다. 평균하면 2–3배 높습니다.
(c) 각 방식으로 고른 기준 분할끼리의 ARI입니다. 평균해도 고른 한 장은 여전히 서로 다릅니다(d-1에서 다룸).`);
img(sc2, "docs/figures/R5_batch_dependence_v3_agreement.png", 0.5, 1.05, 12.3, 2.3, "R5");
cap(sc2, "그림. (a) step 구간별 batch 간 그래디언트 코사인. (b) 같은 창 분할 ARI, 파랑 = 750장 평균 A vs B, 회색 = 단일 batch. (c) 고른 기준 분할끼리의 ARI.", 0.9, 3.36, 11.5, 0.3);
four(sc2, [
  ["probe 1로 찾은 커뮤니티가 **다른 batch에서도 비슷한가?** 그래디언트 공동변동이 뉴런의 성질이라면, 같은 뉴런이 다른 이미지를 봐도 경향이 같아야 한다. batch가 바뀌어도 같아야 그 위의 엣지와 커뮤니티가 **모델의 성질**이다."],
  ["**1.** 같은 step, 같은 뉴런에서 서로 다른 probe(각 30장)로 잰 그래디언트끼리 **방향 코사인**을 구했다.",
   "**2.** 같은 5-step 창에서 서로 다른 batch로 만든 네트워크의 커뮤니티 분할 일치도 **ARI**를 구했다. ARI는 뉴런 쌍마다 '같은 커뮤니티인가'가 두 분할에서 일치하는 정도로, 0은 우연, 1은 완전 일치다.",
   "**3.** probe 25개(750장)씩 평균한 두 묶음 A(probe 1–25)와 B(26–50)로 같은 비교를 반복했다."],
  ["probe는 학습에 쓰지 않고 측정에만 쓴다. **가중치는 완전히 같고 입력 이미지 30장만 다르므로**, 차이는 학습 경로가 아니라 측정 잡음이다."],
  ["30장만 바뀌어도 방향 코사인이 **0.28에서 0.05로** 떨어져 거의 무관해졌고, 같은 창 ARI도 **0.04–0.24**였다. 750장을 평균하자 **0.17–0.45로 2–3배** 올랐다. 그래서 **여러 batch 평균 그래디언트와 학습 초기 구간(step 200 이하)**으로 네트워크를 다시 만들었다(v3, 사용자 결정)."],
], 0.5, 3.72, 12.3, [0.72, 1.3, 0.5, 0.72], 10.5);

// ---------- 결론 (재작성: 번호 + 문장형) ----------
let scl = slide("결론: 구조는 있지만, 학습률을 나눌 구조는 찾지 못했다", null,
`[발표] 결론입니다. 첫째, 그래디언트 공동변동 네트워크에는 무작위보다 뚜렷한 구조가 있습니다. 둘째, 그러나 그 커뮤니티로 학습률을 나눠도 학습이 나아지지 않았습니다. 셋째, 원인은 커뮤니티끼리 학습률 근거가 다르지 않았고, 30장 batch 하나로 잰 커뮤니티가 batch마다 달라졌기 때문입니다. 넷째, 측정을 평균으로 안정시키고 학습률을 직접 찾아도 네트워크 분할은 무작위와 같았고, 효과가 있었던 것은 층별 학습률뿐이었습니다. 정리하면 구조는 있지만 이 실험 범위에서는 학습률을 나눌 네트워크 구조와 배정 방식을 찾지 못했습니다. 이 연구는 그래디언트 네트워크를 무작위 모델로 검증하는 틀과 재현 가능한 음성 결과를 남깁니다.`);
const CL = [
  ["1", "그래디언트 공동변동 네트워크에는 무작위보다 뚜렷한 구조가 있다.", "기준 네트워크 66개 모두 연결 수를 유지한 채 무작위로 다시 이은 그래프보다 모듈러리티가 높았다. 같은 커뮤니티에 3장 이상 연속으로 머문 뉴런 쌍은 228쌍으로 우연 기대값 39쌍의 약 6배였고, 엣지로 묶은 그룹은 다음 구간에도 무작위의 약 2배로 함께 움직였다.", "RQ1 구조: 예"],
  ["2", "그러나 이 커뮤니티로 학습률을 나눠도 학습이 나아지지 않았다.", "커뮤니티별 학습률은 같은 크기의 무작위 분할과 구별되지 않았다. seed 42에서 보인 이득은 다른 seed와 다른 측정 batch에서 재현되지 않았다.", "RQ2 효용: 아니오"],
  ["3", "원인은 두 가지였다.", "커뮤니티끼리 학습률의 근거가 될 성질이 다르지 않았다. 또 30장 batch 하나로 잰 커뮤니티는 batch가 바뀌면 다른 커뮤니티가 되었다.", "RQ3 강건성: 아니오"],
  ["4", "측정을 안정시키고 학습률을 직접 찾아도 결과는 같았다.", "750장을 평균하자 커뮤니티 일치도는 2–3배 높아졌지만, 그룹마다 학습률을 직접 튜닝해도 네트워크 분할은 무작위 분할과 같았다. 효과가 있었던 것은 층마다 학습률을 나눈 경우뿐이었고, 층 안을 커뮤니티로 더 나눠도 이득은 없었다.", "RQ3 부분적으로 예"],
];
let cy = 1.12;
CL.forEach(([n, head, body, rq]) => {
  scl.addShape(pres.shapes.OVAL, { x: 0.55, y: cy + 0.02, w: 0.42, h: 0.42, fill: { color: NAVY }, line: { type: "none" } });
  txt(scl, n, { x: 0.55, y: cy + 0.02, w: 0.42, h: 0.42, fontSize: 14, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  txt(scl, head, { x: 1.15, y: cy, w: 9.5, h: 0.42, fontSize: 14, bold: true, color: NAVY, valign: "middle" });
  scl.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.95, y: cy + 0.06, w: 1.85, h: 0.32, fill: { color: C.accent3 }, line: { type: "none" }, rectRadius: 0.16 });
  txt(scl, rq, { x: 10.95, y: cy + 0.06, w: 1.85, h: 0.32, fontSize: 10.5, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0 });
  txt(scl, body, { x: 1.15, y: cy + 0.42, w: 11.65, h: 0.62, fontSize: 11.5, color: C.text1 });
  cy += 1.1;
});
scl.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 5.6, w: 12.33, h: 1.0, fill: { color: NAVY }, line: { type: "none" }, rectRadius: 0.08 });
txt(scl, rich(["**답:** 그래디언트 공동변동 네트워크에 구조는 있지만, 이 실험 범위에서는 **학습률을 나눌 네트워크 구조와 배정 방식을 찾지 못했다.** 쓸모 있었던 구조는 그래디언트 크기가 서로 다른 층뿐이다.",
                 "이 연구는 그래디언트 네트워크를 무작위 모델로 검증하는 틀과, 재현 가능한 음성 결과를 남긴다."]),
  { x: 0.75, y: 5.6, w: 11.9, h: 1.0, fontSize: 12, color: "FFFFFF", valign: "middle" });

(async () => {
  const out = process.argv[2] || "/tmp/v3/cde_raw.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
