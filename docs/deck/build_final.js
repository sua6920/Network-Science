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

// ================= 도입 =================
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: section });
s.addText("그래디언트 공동변동 네트워크로\n학습률 공유 단위를 정할 수 있는가", { placeholder: "title" });
s.addText("전수아 · [소속] · [이메일]\n[과목명] 기말 프로젝트 발표 · 2026년 12월", { placeholder: "body" });
s.addNotes("(0:00–0:20) 학습 중 그래디언트가 비슷하게 움직이는 뉴런들을 네트워크 커뮤니티로 묶어 학습률을 공유하게 할 수 있는지 검증한 연구입니다.");

s = content("왜 이 질문인가: 학습률을 공유할 '단위'를 데이터로 찾을 수 있을까",
  "(0:20–1:00) 학습률 단위는 전역, 파라미터별, 층별처럼 미리 정해져 있습니다. 학습 중 실제로 함께 움직이는 뉴런 집단을 네트워크 커뮤니티로 찾으면, 그것이 새로운 공유 단위가 될 수 있을지 물었습니다. 연구 질문은 진행한 순서대로 세 개이고, 각 결과 슬라이드 오른쪽 위에 어느 질문의 답인지 표시합니다.");
card(s, 0.5, 1.4, 3.9, 2.25, "동기", "학습률은 성능을 가장 크게 좌우하는 설정. 그런데 공유 단위는 전역(SGD)·파라미터별(Adam)·층별처럼 고정");
card(s, 4.7, 1.4, 3.9, 2.25, "갭", "학습 동역학에서 '함께 움직이는 뉴런 집단'을 데이터로 찾아 그 단위로 학습률을 공유하는 방법, 그리고 무작위 모델로 검증한 결과는 없음");
card(s, 8.9, 1.4, 3.9, 2.25, "아이디어", "뉴런 = 노드, 그래디언트 공동변동 = 엣지 → 시간에 따라 변하는 네트워크. 그 커뮤니티 = 학습률 공유 단위", C.text2, C.background1, "idea", C.background1);
[["RQ1", "구조", "그래디언트 공동변동 네트워크의 커뮤니티는 무작위 모델보다 뚜렷한가?"],
 ["RQ2", "효용", "커뮤니티 단위 학습률이 같은 크기의 무작위 분할보다 학습을 낫게 하는가?"],
 ["RQ3", "강건성", "측정 batch·seed가 바뀌어도 구조가 유지되는가? 유지되게 하면 효용이 생기는가?"]].forEach(([k, h, b], i) => {
  const y = 3.95 + i * 0.68;
  chip(s, 0.5, y + 0.05, k, C.accent2);
  txt(s, [{ text: h + "  ", options: { bold: true, color: C.text2 } }, { text: b }], { x: 1.45, y, w: 11.3, h: 0.5, fontSize: 15, valign: "middle" });
});

userSlide("뉴럴넷", "배치의 개수  = 그래디언트 업데이트의 개수 .\n나는 여기서, 그래디언트를 저장하도록 코딩함. ");
userSlide("뉴럴넷", "배치의 개수  = 그래디언트 업데이트의 개수 .\n나는 여기서, 그래디언트를 저장하도록 코딩함. ");
userSlide("뉴럴넷", "배치의 개수  = 그래디언트 업데이트의 개수 .\n나는 여기서, 그래디언트를 저장하도록 코딩함. ");
userSlide("실험 설정(v1)", "(약 2:30) 이 세 줄이 처음 세운 연구 설계입니다. 1000개의 그래디언트 변화를 모으고, 그것으로 뉴런을 분류하고, 묶음마다 다른 학습률을 줘 봅니다.");

// ================= 데이터 =================
sec("데이터와 네트워크");
s = content("데이터: MNIST와 '그래디언트를 재는 시험지' probe",
  "(2:50) 데이터는 MNIST입니다. 학습 6,000장은 학습에만, 검증 3,000장은 30장씩 probe 100개로 나눠 매 step 그래디언트를 재는 데만 씁니다. 학습률을 정하는 데이터와 평가하는 데이터를 나눠 정보 누수를 막았습니다. 원본 그래디언트는 GitHub LFS에 있고, seed를 고정하면 비트 단위로 다시 만들어집니다.");
stat(s, 0.6, 1.4, 2.9, "6,000", "학습 이미지 (batch 30 → 1 epoch = 200 step)");
stat(s, 3.7, 1.4, 2.9, "100", "probe (검증 3,000장 ÷ 30장)");
stat(s, 6.8, 1.4, 2.9, "1,000", "관측 step (5 epoch)");
stat(s, 9.9, 1.4, 2.9, "40", "노드 = 뉴런 (10 + 20 + 10)");
const roles = [["네트워크 측정", "probe 1(v2) 또는 1–25 평균(v3)", C.accent1], ["학습률 결정·튜닝 채점", "probe 26–50", C.accent2], ["최종 평가", "probe 51–100 + 시험 1,000장", C.text2]];
roles.forEach(([h, b, col], i) => {
  const x = 0.5 + i * 4.15;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.35, w: 3.95, h: 1.25, fill: { color: col }, line: { type: "none" }, rectRadius: 0.08 });
  txt(s, h, { x: x + 0.15, y: 3.45, w: 3.65, h: 0.4, fontSize: 15, bold: true, color: C.background1 });
  txt(s, b, { x: x + 0.15, y: 3.88, w: 3.65, h: 0.6, fontSize: 13.5, color: C.background1 });
});
bullets(s, ["MNIST test split 10,000장을 seed 42로 6,000 / 3,000 / 1,000 분할 · 모델 784→10→20→10, ReLU, Adam 0.001",
  "저장: 매 step probe별 뉴런 입력 가중치 행 그래디언트 g_i(t), 가중치·Adam 상태(v2부터) · 데이터 가용성: GitHub 저장소 + Git LFS(그래디언트 1.95 GB)"],
  { x: 0.5, y: 4.85, w: 12.3, h: 1.1, fontSize: 13.5 });
term(s, "probe: 학습에 쓰지 않고 그래디언트만 재는 30장 묶음");

// network definition (user's slide 11 + content) — left graphic copied by script
s = content("네트워크 정의: ① 관측 → ② 네트워크",
  "(3:30) 사용자 정의 그대로입니다. 노드는 층과 상관없이 숫자를 부여받는 모든 뉴런 40개입니다. 엣지는 두 뉴런의 그래디언트 신호가 5 step 동안 함께 움직이는 정도입니다. q는 다른 뉴런과의 비교가 아니라 자기 직전 방향을 얼마나 유지했는지입니다.");
card(s, 5.2, 1.3, 7.6, 1.15, "노드", "계층에 상관없이, 숫자를 부여받는 모든 뉴런들 (40개: n1–10 · n11–30 · n31–40)");
card(s, 5.2, 2.6, 7.6, 2.05, "엣지", "5 step 창에서 두 뉴런의 신호 상관 평균 = [corr(Δs) + corr(s) + corr(q)] / 3\n점수 > 0.5 이면 연결, 점수를 가중치로 사용 (끝까지 유지한 정의)");
card(s, 5.2, 4.8, 7.6, 1.2, "스냅샷과 커뮤니티", "1,000 step ÷ 5 = probe마다 200장 → Louvain(seed 42)으로 커뮤니티");
txt(s, [{ text: "① 관측  ", options: { bold: true, color: C.accent1 } }, { text: "매 step 업데이트 직후 probe 100개로 역전파 → 뉴런별 g_i(t) 저장" }], { x: 0.5, y: 4.85, w: 4.5, h: 0.75, fontSize: 13 });
txt(s, [{ text: "② 신호  ", options: { bold: true, color: C.accent1 } }, { text: "s = ‖g‖ 크기 · Δs 크기 증감 · q = cos(g(t), g(t+1))" }], { x: 0.5, y: 5.6, w: 4.5, h: 0.75, fontSize: 13 });
term(s, "q: 다른 뉴런과의 비교가 아니라 자기 직전 방향 유지도");

// ================= v1 =================
sec("v1 원 파이프라인");
s = content("③ 시간 추적 + ④ core 선정: 오래 함께 있는 뉴런",
  "(4:10) 인접 스냅샷의 커뮤니티 분할은 계속 바뀝니다(ARI가 낮음). 그래서 전체 군집이 아니라 반복해서 오래 함께 묶이는 뉴런 몇 개, 즉 core를 찾기로 했습니다. J 회전율이 0.79보다 작게 이어지는 구간을 안정 구간으로 잡고, 네 지표의 백분위 평균으로 core를 골랐습니다.");
steps4(s, ["인접 스냅샷의 분할은 계속 바뀐다(인접 ARI가 0–0.5에서 흔들림). 전체 군집을 그대로 쓸 수 없음",
  "③ 인접 스냅샷 J 회전율 < 0.79로 이어지는 안정 구간(stable span) 추출 → ④ 표시 빈도·크기·재결합·최장 유지 4개 지표의 백분위 평균으로 core 선정",
  "v1: 막대 416개, 라벨 375개 중 core {n2, n25, n39}",
  "'누가 학습률을 공유할지'를 지속적 공동소속으로 정의하는 출발점"], 0.5, 1.35, 6.2, 1.1, 13);
// simple visual: timeline bars
const tl = [[0.2, 1.6, C.accent1], [2.0, 0.6, C.accent1], [2.9, 2.2, C.accent1], [0.6, 1.0, C.accent2], [1.9, 2.4, C.accent2], [4.6, 0.6, C.accent2], [0.1, 0.5, C.accent4], [1.2, 3.5, C.accent4]];
txt(s, "core 후보가 같은 커뮤니티에 함께 있는 구간 (개념도)", { x: 7.1, y: 1.35, w: 5.7, h: 0.4, fontSize: 12, bold: true, color: C.text2 });
tl.forEach(([x0, w0, col], i) => {
  const row = i < 3 ? 0 : i < 6 ? 1 : 2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.6 + x0, y: 1.95 + row * 0.65, w: w0, h: 0.4, fill: { color: col }, line: { type: "none" }, rectRadius: 0.05 });
});
["후보 A", "후보 B", "후보 C"].forEach((t, i) => txt(s, t, { x: 6.8, y: 1.95 + i * 0.65, w: 0.8, h: 0.4, fontSize: 11, color: C.text1, valign: "middle" }));
s.addShape(pres.shapes.LINE, { x: 7.6, y: 3.95, w: 5.1, h: 0, line: { color: C.accent3, width: 1, endArrowType: "triangle" } });
txt(s, "step 1 → 1000 (스냅샷 200장)", { x: 7.6, y: 4.0, w: 5.1, h: 0.35, fontSize: 11, color: C.accent3 });
cap(s, "개념도: 막대 = 후보 집합이 한 커뮤니티에 함께 있는 안정 구간. 길고 자주 나타나는 후보(C)가 core가 된다. (실제 v1 SVG는 학교 서버에만 있음)", 6.8, 4.4, 6.0, 0.7);
takeaway(s, "핵심: 분할 전체는 불안정해도, 일부 뉴런은 반복해서 오래 함께 묶인다", 5.9);
term(s, "J 회전율: 인접 스냅샷 간 커뮤니티 구성 변화 · ARI: 두 분할의 일치도(1 = 동일, 0 = 우연)");

s = content("⑤ 기준 네트워크: 가장 대표적인 한 장",
  "(4:50) core 세 개가 같은 커뮤니티에 있는 스냅샷들 중에서, 전체 200장과의 평균 ARI가 가장 높은 한 장을 기준 네트워크로 골랐습니다. 이 한 장의 커뮤니티가 학습률을 나누는 단위가 됩니다.");
steps4(s, ["학습률을 나눌 '하나의 분할'이 필요", "core 3개가 같은 커뮤니티에 있는 스냅샷 후보 → 각 후보와 200장 전체의 평균 ARI 계산 → 최대 1장 선택",
  "v1 기준 네트워크 steps 641–645 (update 1)", "이 한 장의 커뮤니티 = 학습률 공유 단위"], 0.5, 1.35, 6.2, 1.1, 13);
const cand = [0.08, 0.11, 0.13, 0.09, 0.12, 0.10];
txt(s, "후보 스냅샷별 평균 ARI (개념도)", { x: 7.1, y: 1.35, w: 5.7, h: 0.4, fontSize: 12, bold: true, color: C.text2 });
cand.forEach((v, i) => {
  const hh = v * 22; const best = v === 0.13;
  s.addShape(pres.shapes.RECTANGLE, { x: 7.4 + i * 0.9, y: 4.6 - hh, w: 0.6, h: hh, fill: { color: best ? C.accent2 : C.accent3 }, line: { type: "none" } });
  txt(s, "t" + (i + 1), { x: 7.4 + i * 0.9, y: 4.65, w: 0.6, h: 0.3, fontSize: 11, align: "center", color: C.text1 });
});
txt(s, "선택", { x: 9.2, y: 1.75, w: 0.6, h: 0.3, fontSize: 12, bold: true, color: C.accent2, align: "center" });
cap(s, "개념도: x = core가 함께 있는 후보 스냅샷, y = 200장 전체와의 평균 ARI. 가장 높은 한 장(주황)이 기준 네트워크.", 6.9, 5.0, 5.9, 0.6);
takeaway(s, "'누가 공유할지'(커뮤니티)와 '얼마로 할지'(학습률)를 나눈 설계가 이후 모든 단계의 뼈대", 5.9);
term(s, "기준 네트워크: 사후 선정된 한 장 → 이후 개입 실험에서는 관측 구간을 분기 전으로 제한");

s = content("v1 결과와 의의, 그리고 다시 만들어야 했던 이유",
  "(5:20) v1에서 core와 기준 네트워크를 얻었고, 지속되는 core라는 관점과 누가/얼마 설계가 남았습니다. 그러나 seed가 데이터 분할에만 있어 재현이 안 됐고, 실제 이동량과 Adam 상태가 저장되지 않았습니다. 그래서 같은 로직을 재현 가능하게 다시 돌린 것이 v2입니다.");
stat(s, 0.6, 1.4, 3.8, "{n2, n25, n39}", "v1 core (네 지표 종합)", C.accent1, 30);
stat(s, 4.7, 1.4, 3.8, "641–645", "v1 기준 네트워크 (steps)", C.accent1, 30);
stat(s, 8.8, 1.4, 4.0, "1,000 × 100", "step × probe 그래디언트 관측", C.accent1, 30);
card(s, 0.5, 3.05, 6.05, 2.55, "좋았던 점 · 의의", "• 전체 분할이 바뀌어도 반복해서 함께 묶이는 뉴런이 있다는 관찰을 처음 정식화\n• '누가 공유할지'(커뮤니티)와 '얼마로 할지'(학습률)를 나눈 설계 원칙\n• step 단위 관측 파이프라인 완성");
card(s, 6.75, 3.05, 6.05, 2.55, "다시 만들어야 했던 이유 → v2", "• 초기화·셔플 seed가 없어 재현 불가\n• 학습률 원리에 필요한 실제 이동량·Adam 상태 미저장\n• 기준 네트워크가 1–1000 전체를 보고 고른 사후 선정", C.text2, C.background1, "why", C.background1);
takeaway(s, "→ seed 고정, 저장 추가, 이전 seed 기록 보존 (사용자 결정)", 5.9);

// ================= a: 구조 =================
sec("a. 구조 검증 (v2)");
sideSlide("a-1. v2: 같은 seed면 비트 단위로 재현된다", "RQ1 구조",
  ["v1은 재현 불가, 분석·개입에 필요한 값 미저장", "seed 고정(초기화·셔플), 가중치·Adam 상태·편향 그래디언트 저장, 이전 run 기록 보존",
   "같은 seed 두 번 → 비트 단위 일치. core {n7,n12,n17}, 기준 721–725, 커뮤니티 5개", "모든 비교가 같은 출발점·같은 batch 순서를 공유하는 쌍대 비교가 됨"],
  "docs/figures/N1_v2_seed42_steps0721-0725_fa2.png",
  "그림. v2 기준 네트워크(ForceAtlas2, 위치는 엣지 점수 힘 균형으로 축 수치 의미 없음). 점 = 뉴런(●은닉1 ■은닉2 ▲출력), 크기 = 평균 ‖g‖, 색 = 커뮤니티, 굵은 테두리 = core, 선 굵기 = 엣지 점수. 커뮤니티가 층을 가로지른다.",
  null, "ForceAtlas2: 엣지 점수만큼 당기고 연결 수만큼 미는 힘 균형 배치",
  "(5:50) 같은 seed로 두 번 돌리면 비트 단위로 같습니다. seed 42의 기준 네트워크입니다. 커뮤니티 셋이 뚜렷하고, 커뮤니티마다 세 층이 섞여 있습니다. 1위와 2위 평균 ARI 차이가 0.0003뿐이라 선정이 불안정하다는 점이 다음 단계로 이어졌습니다.");

sideSlide("a-1 보충. 모듈러리티: 66개 모두 무작위보다 높다", "RQ1 구조",
  ["커뮤니티 구조가 '무작위 그래프에서도 나오는 수준'인지 확인 필요", "기준 분할 66개(v2 36, v3 30)의 모듈러리티 Q를 차수 유지 재배선 50회·라벨 섞기 200회와 비교",
   "66/66이 재배선 null 최댓값보다 높음. Q − null 평균 중앙값 +0.19–+0.31", "그래디언트 공동변동 그래프 자체에 우연 이상의 커뮤니티 구조가 있다"],
  "docs/figures/R7_modularity.png",
  "그림. x: 실험 묶음(v2 probe1 L=1000 / v2 probe2–5 / v2 절제 / v3 평균), y: 가중 모듈러리티 Q. 점 = 실제 분할, 진회색 = 차수 유지 재배선 최대, 연회색 = 라벨 섞기 최대. 비교: 모든 점이 막대 위.",
  null, "모듈러리티 Q: 커뮤니티 안 엣지가 무작위 기대보다 많은 정도 · 재배선 null: 연결 수 유지 무작위 그래프",
  "(6:20) 구조가 우연인지 보려고 무작위 모델 두 가지와 비교했습니다. 라벨 섞기는 약한 기준이고, 핵심은 연결 수를 유지한 재배선 그래프입니다. 66개 모두 그보다 높았습니다.");

sideSlide("a-2. 재결합은 '자주'보다 '길게'가 의미 있다", "RQ1 구조",
  ["기존 core 지표 returns는 1장짜리 깜빡임도 셈 → 우연에 점수를 주는가? (사용자: 재결합 + 지속성 둘 다)", "N_ℓ(ℓ장 이상 연속 재결합 횟수)을 라벨 섞기 null 200회와 비교, 사용자의 '짧은 공백' 가설도 검정",
   "returns 35쌍 ≈ 우연 39쌍, N₃ 228쌍(뉴런 38/40). 공백 허용은 오히려 감소 → N₃ 채택, core 유지", "구조를 '지속적 공동소속'으로 잴 수 있는 검증된 지표"],
  "analysis/figures/fig2_Nl_significance.png",
  "그림. x: 최소 run 길이 ℓ(1 = returns), y: null보다 유의한 뉴런 쌍 수(780쌍 중), 선 = 허용 공백 g, 점선 = 우연 기대 39. 비교: ℓ = 1은 우연, ℓ = 3에서 최대.",
  null, "N₃: 같은 커뮤니티에 3장(15 step) 이상 연속 묶인 횟수",
  "(6:50) 사용자 요청은 재결합이 잦음과 지속성을 함께 잡는 것이었습니다. 짧은 공백도 그룹으로 보자는 가설을 검정했더니 공백을 허용할수록 오히려 신호가 줄었고, 3장 이상 연속이 가장 강했습니다.");

wideSlide("a-3. 엣지 그룹은 다음 구간에도 함께 움직인다", "RQ1 구조",
  ["엣지가 '학습률 공유'라는 목적에 맞는 관계를 담는가?", "현재 엣지 vs 하이퍼그래디언트 상관 엣지 vs 무작위 그룹: 다음 5 step 창의 그룹 내 h 상관",
   "현재 엣지 0.218 > h 상관 0.159 > 무작위 0.10. 편향 포함해도 동일 → 엣지 정의 유지", "커뮤니티가 가까운 미래의 공동 움직임을 무작위의 약 2배로 예측"],
  "analysis/figures/fig4_edge_score_vs_hypergrad.png",
  "그림. x: 그룹 방식(현재 엣지 / h 상관 / 무작위 2종), y: 다음 창의 부호 일치율(파랑)과 그룹 내 h 상관(주황). 왼쪽 = 가중치, 오른쪽 = 편향 포함. 비교: 주황 막대가 현재 엣지에서 가장 높다.",
  null, "h = −g·u: 학습률을 키우면 손실이 줄어드는 정도(하이퍼그래디언트)", 
  "(7:15) 엣지가 학습률 목적과 맞는지 직접 봤습니다. 지금 엣지로 묶은 그룹은 다음 구간에도 학습률 신호가 무작위의 2배로 함께 움직였습니다. 가장 강한 긍정 결과입니다.", 2.75);

s = content("a 요약: 구조는 있다",
  "(7:40) 여기까지가 RQ1의 답입니다. 재현 가능한 파이프라인 위에서, 무작위 모델 두 종류와 비교해 구조가 있음을 보였습니다. 그다음 질문은 이 구조가 실제 학습에 쓸모 있는가입니다.");
rqTag(s, "RQ1 답: 예");
stat(s, 0.6, 1.45, 2.9, "66 / 66", "재배선 null보다 높은 모듈러리티", C.accent1, 34);
stat(s, 3.7, 1.45, 2.9, "228 vs 39", "N₃ 유의 쌍 vs 우연 기대", C.accent1, 34);
stat(s, 6.8, 1.45, 2.9, "0.218 / 0.10", "다음 창 그룹 내 h 상관 (엣지 / 무작위)", C.accent1, 34);
stat(s, 9.9, 1.45, 2.9, "비트 일치", "v2 재현성", C.accent1, 34);
card(s, 0.5, 3.25, 6.05, 2.4, "바뀐 로직", "• v1 → v2: seed 고정, 값 저장\n• core 지표: returns → N₃ (사용자 요구 + 검정)\n• 엣지 정의: 대안과 비교 후 유지");
card(s, 6.75, 3.25, 6.05, 2.4, "남은 한계", "• 긍정 결과는 seed 42, probe 1 하나에서\n• 기준 한 장은 사후 선정\n• 구조가 있다 ≠ 학습률에 쓸모 있다", C.text2, C.background1, "lim", C.background1);
takeaway(s, "→ b: 이 커뮤니티로 학습률을 나누면 실제로 학습이 나아지는가?", 5.9);

// ================= b: 효용 =================
sec("b. 효용 검증 (v2)");
s = content("b. 비교 실험 설계: 무작위 분할이 핵심 대조군",
  "(8:00) step 1000에서 저장된 상태로 분기해 2,000 step 더 학습하는 시뮬레이션입니다. 비교 대상 여섯 개는 사용자가 정했습니다. 핵심은 같은 크기의 무작위 분할에도 똑같은 규칙을 적용하는 것입니다. 학습률 배정은 네트워크 동역학 지표만 쓰기로 사용자가 결정했습니다.");
rqTag(s, "RQ2 효용");
// branch diagram
s.addShape(pres.shapes.LINE, { x: 0.7, y: 2.2, w: 3.2, h: 0, line: { color: C.text2, width: 3 } });
txt(s, "관측 step 1–1000\n(네트워크·core)", { x: 0.6, y: 1.35, w: 3.3, h: 0.75, fontSize: 13, color: C.text2, bold: true });
txt(s, "분기 1001", { x: 3.5, y: 2.3, w: 1.4, h: 0.35, fontSize: 12, color: C.accent2, bold: true });
const arms = ["① Adam 0.001", "② Adam-HD (전역 하이퍼그래디언트)", "③ core 분할 + R2", "④ 직전 스냅샷 분할 + R2", "⑤ 다른 seed 4개의 ③④", "⑥ 무작위 분할 20개 + R2"];
arms.forEach((a, i) => {
  const y = 1.3 + i * 0.5;
  s.addShape(pres.shapes.LINE, { x: 3.9, y: 2.2, w: 1.0, h: y + 0.18 - 2.2, line: { color: C.accent3, width: 1 } });
  txt(s, a, { x: 5.0, y, w: 3.6, h: 0.38, fontSize: 13, color: i === 5 ? C.accent2 : C.text1, bold: i === 5 || i === 2, valign: "middle" });
});
card(s, 8.9, 1.3, 3.9, 1.35, "배정 규칙 R2", "커뮤니티 평균 q̄의 z점수 → 학습률 × 2^clip(z, −1, 1)");
card(s, 8.9, 2.8, 3.9, 1.35, "평가", "평가 세트 손실 곡선 면적 ÷ Adam (손실면적비), batch 순서 3개");
card(s, 0.5, 4.45, 6.05, 1.3, "강건성", "seed 0–3 × probe 2–5 = 16회, 관측 길이 L = 1000 → 500 → 200 → 100 (처음 L step만 관측)");
card(s, 6.75, 4.45, 6.05, 1.3, "데이터 분리", "결정 probe 1–50 / 평가 probe 51–100 + 시험 세트 · 총 선정 36건, 실패 0");
term(s, "손실면적비: 1보다 작으면 좋음(ROC-AUC 아님) · 무작위 대비 백분위: 0.5 = 우연");

wideSlide("b 결과. seed 42의 '95%'는 재현되지 않았다", "RQ2 효용",
  ["seed 42 본 실험에서 core가 무작위 20개 중 95%보다 좋았음 → 사용자: '간극이 너무 크지 않아?'", "seed 5개 × 관측 길이, 16회 강건성 실행까지 같은 로직으로 확인",
   "백분위 평균 0.50(우연), seed 5개 0.48, 16회 0.55. 모든 조건이 Adam 대비 ±1–2%", "무작위 대조군이 거짓 양성을 걸러냄. seed 42 결과는 우연(약 23% 확률)"],
  "docs/figures/R2_v2_comparison_core_vs_random.png",
  "그림. (a) x: seed, y: Adam 대비 손실면적비. 파란 점 = core + R2, 회색 막대 = 무작위 20개 범위, 보라 = Adam-HD. (b) x: 무작위 대비 백분위, y: 선정 건수(36). 비교: seed 42만 좋고 전체는 우연 분포.",
  null, "무작위 대비 백분위 0.5 = 우연 수준", "(8:40) seed 42에서는 좋아 보였지만, 사용자가 의심해서 확인한 결과 다른 seed와 batch에서는 재현되지 않았습니다. 백분위가 0과 1 사이에 고르게 퍼졌습니다.", 2.75);

s = content("b-1·2. 원인: '패턴'으로 나뉘고 '수준'으로 배정",
  "(9:10) 원인을 찾았습니다. R2가 쓴 q̄는 모든 커뮤니티에서 0.993–0.998로 거의 같았고, 사용자가 제안한 추세·진동·최적점 거리 같은 다른 특징도 커뮤니티마다 다르지 않았습니다. 수렴속도로 지표를 바꿔도 우연 수준이었습니다.");
rqTag(s, "RQ2 효용");
img(s, "docs/figures/R3_community_feature_reliability.png", 0.5, 1.3, 6.0, 3.25, "R3");
img(s, "docs/figures/R4_convergence_speed.png", 6.8, 1.3, 6.0, 3.25, "R4");
cap(s, "왼쪽. x: seed, y: 후보 특징(q̄, 추세, 진동, 변동성, log(1−q), 최적점 거리), 값 = 커뮤니티 vs 무작위 순열 p(초록 = 차이 있음). 비교: 대부분 차이 없음.", 0.5, 4.58, 6.0, 0.7);
cap(s, "오른쪽. x: 관측 길이 L, y: core가 무작위보다 목표 정확도(0.85/0.88/0.90)에 빨리 도달한 비율, 점선 0.5 = 우연. 비교: 0.24–0.64.", 6.8, 4.58, 6.0, 0.7);
takeaway(s, "R2는 그래프가 구별하지 않는 성질로 학습률을 정한 셈 → 규칙 대신 튜닝, Adam 대신 SGD도 (사용자 제안)", 5.45);
term(s, "q̄: 커뮤니티 평균 방향 유지도 · 수렴속도: 목표 정확도 첫 도달 step");

// ================= c/d: 강건성 =================
sec("c–e. 강건성과 재검증 (v3)");
wideSlide("c. 30장 probe 하나의 그래디언트는 잡음 지배", "RQ3 강건성",
  ["사용자: 'batch 1에서 고른 네트워크를 다른 probe에 그대로 써도 되나?'", "같은 step·뉴런에서 batch끼리 그래디언트 코사인, batch별 기준 분할 ARI, 평균 그래디언트 네트워크의 묶음 간 일치도",
   "단일 batch 코사인 0.28 → 0.05(step 200 이후). 평균 750장 네트워크는 같은 창 ARI 0.04–0.24 → 0.17–0.45", "측정 잡음 문제와 해법(평균 + 이른 구간)을 찾음 → v3 (사용자 결정)"],
  "docs/figures/R5_batch_dependence_v3_agreement.png",
  "그림. (a) x: step 구간, y: batch 간 그래디언트 코사인. (b) x: step 창, y: 같은 창 분할 ARI, 파랑 = 평균 750장(A vs B), 회색 = 단일 batch. (c) x: v2 단일 기준 / v3 평균 기준, y: 고른 기준 분할 간 ARI. 비교: 평균하면 같은 창 일치도 2–3배, 한 장 선정은 여전히 불안정.",
  null, "묶음 A/B: probe 1–25 / 26–50 그래디언트 평균 · L: 관측 마지막 step = 분기 시점", "(9:40) 사용자의 질문으로 측정 자체를 점검했습니다. 30장 하나의 그래디언트는 학습 중반 이후 batch마다 방향이 거의 무관했습니다. 여러 batch를 평균하자 네트워크가 2–3배 안정됐습니다.", 2.75);

s = content("d. 평균 네트워크: 안정, 그러나 다른 '한 장'",
  "(10:05) 같은 모델에서 두 묶음이 고른 기준 네트워크입니다. 둘 다 구조는 뚜렷하지만 시점, 분할, core가 다릅니다. 사용자는 이것을 네트워크 고르는 규칙도 찾을 수 없다는 뜻으로 보고, 두 묶음을 따로 써서 각각 잘 되는지로 강건성을 보기로 했습니다.");
rqTag(s, "RQ3 강건성");
img(s, "docs/figures/N2_v3_setA_steps0171-0175_fa2.png", 0.4, 1.2, 4.6, 4.2, "v3 A");
img(s, "docs/figures/N3_v3_setB_steps0056-0060_fa2.png", 5.1, 1.2, 4.6, 4.2, "v3 B");
cap(s, "그림. seed 42, L = 200. 왼쪽 묶음 A(step 171–175, core {n4,n16}, Q 0.475), 오른쪽 묶음 B(step 56–60, core {n17,n29}, Q 0.468). ForceAtlas2, 표기는 a-1과 같음. 비교: 구조는 둘 다 뚜렷, 고른 시점·core는 다름.", 0.5, 5.4, 9.2, 0.5);
card(s, 9.95, 1.3, 2.85, 1.4, "같은 창", "A–B 분할 ARI 0.17–0.45 (단일 batch의 2–3배)");
card(s, 9.95, 2.85, 2.85, 1.4, "기준 한 장", "대부분 ARI −0.02–0.25 (두 묶음이 다른 시점 선택)");
card(s, 9.95, 4.4, 2.85, 1.0, "사용자 결정", "두 묶음 따로 튜닝", C.accent2, C.background1, "dec", C.background1);
takeaway(s, "→ 규칙은 없어도 각 묶음에서 각각 잘 되면 강건하다: A/B 각각 튜닝", 5.95);

wideSlide("d. 튜닝해도 network ≈ random, 층만 유효", "RQ2 재검증",
  ["규칙이 근거 없으니 튜닝으로 찾고, Adam이 적응형이라 SGD와도 비교(사용자 제안)", "그룹 배수 ×¼–×4 좌표 탐색 2회, network / layer / single / random×10, 60조합 810회",
   "network 백분위 Adam 0.56 · SGD 0.48(우연). 단일 lr보다 낫지 않음(과적합). 층 3그룹만 SGD 0.985", "같은 틀이 층 효과는 잡음 → 음성 결과는 검정력 부족이 아님"],
  "docs/figures/R6_v3_tuning.png",
  "그림. (a) x: network의 무작위 10개 대비 백분위, y: 조합 수, 색 = Adam·SGD. (b) x: 옵티마이저 × 그룹, y: 단일 lr 튜닝 대비 손실면적비. (c) x: 조건, y: Adam 0.001 대비 손실면적비. 비교: network = random, SGD layer만 좋음.",
  null, "튜닝 Adam(0.004)이 튜닝 SGD보다 약 9% 좋음 → 'Adam 0.001이 최적이 아니었다'일 뿐", "(10:35) 튜닝해도 네트워크 분할은 무작위와 같았습니다. 효과가 있었던 건 층별 그룹뿐입니다. 튜닝 SGD가 Adam 기본값보다 낮은 건 성과가 아니라, 0.001이 최적이 아니었다는 뜻입니다.", 2.75);

wideSlide("e. 층 안을 네트워크로 나눠도 무작위와 같다", "RQ2 재검증",
  ["효과가 확인된 유일한 구조는 층 → 네트워크가 층 위에 정보를 더하는가?", "층 × 커뮤니티 세분 vs 층 안에서 라벨만 섞은 무작위 세분 10개(그룹 수·크기 동일), SGD 30조합 330회",
   "백분위 0.51(우연). 손실면적비 층 0.985 · 층×네트워크 0.986 · 층×무작위 0.983", "질문이 깔끔하게 닫힘: 학습률에 쓸모 있는 구조는 층(크기 수준)뿐"],
  "docs/figures/R8_layer_network_subdivision.png",
  "그림. (a) x: 층×네트워크의 층×무작위 대비 백분위, y: 조합 수, 주황 = 평균 0.51. (b) x: 조건, y: 단일 lr 대비 손실면적비, 회색 선 = 같은 조합. 비교: 세 조건이 구별되지 않음.",
  null, "층 3그룹: 은닉1·은닉2·출력층마다 학습률 하나", "(11:00) 사용자가 고른 마지막 실험입니다. 층 안을 커뮤니티로 나눠도, 무작위로 나눈 것과 같았습니다.", 2.75);

s = content("비교 실험 간 비교: 무엇을 바꿔도 판정은 같았다",
  "(11:20) 측정, 관측 시점, 배정 방식을 차례로 바꿨지만 판정은 모두 우연 수준이었고, 같은 틀에서 층 효과만 잡혔습니다.");
const rows = [["실험", "네트워크", "학습률 방식", "대조군", "핵심 수치", "판정"],
  ["v2 비교 (b)", "단일 probe, 1–1000", "R2 규칙", "무작위 20", "백분위 0.48–0.55", "우연"],
  ["수렴속도 (b-2)", "〃", "〃", "〃", "빠른 비율 0.24–0.64", "우연"],
  ["v3 튜닝 Adam (d)", "750장 평균, ≤ 200", "그룹 튜닝", "무작위 10", "백분위 0.56", "우연"],
  ["v3 튜닝 SGD (d)", "〃", "〃", "〃", "백분위 0.48", "우연"],
  ["층 3그룹 (d)", "사용 안 함", "그룹 튜닝", "단일 lr", "SGD 0.985", "SGD 유효"],
  ["층×네트워크 (e)", "750장 평균", "그룹 튜닝", "층 안 무작위 10", "백분위 0.51", "추가 정보 없음"]];
s.addTable(rows.map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0, color: i === 0 ? HEX.lt1 : HEX.dk1, fill: { color: i === 0 ? HEX.dk2 : (i % 2 ? HEX.lt1 : HEX.lt2) }, fontSize: 13 } }))),
  { x: 0.5, y: 1.35, w: 12.3, colW: [2.3, 2.3, 1.7, 2.0, 2.4, 1.6], rowH: 0.52, border: { type: "solid", pt: 0.5, color: "CFD6DE" }, valign: "middle" });
takeaway(s, "바꾼 것: 측정(단일 → 평균) · 시점(1000 → ≤ 200) · 배정(규칙 → 튜닝 → 층 안 세분). 판정은 그대로", 5.35);
term(s, "백분위 0.5 = 우연 · 손실면적비 < 1 = 좋음");

// ================= 결론 =================
sec("결론");
s = content("결론: 구조는 뚜렷하다. 그러나 학습률로 바꾸는 방법은 아직 없다",
  "(11:40) 결론입니다. 네트워크 구조는 분명히 있습니다. 하지만 학습률 배정 방식도, 학습률 분리에 쓸 수 있는 네트워크 구조도 정하지 못했습니다. 그래도 근거 있는 성과 다섯 가지가 남았습니다.");
const sig = [["구조 입증", "66/66 재배선 null보다 높은 모듈러리티"], ["지속성 지표", "N₃ 228쌍 vs 우연 39 (returns는 우연)"], ["예측력", "다음 창 공동 움직임 0.218 vs 0.10"],
  ["측정 해법", "평균 그래디언트로 일치도 2–3배"], ["검증된 음성 결과", "무작위와 구별 불가, 같은 틀이 층 효과는 포착"]];
sig.forEach(([h, b], i) => {
  const x = 0.5 + i * 2.48;
  s.addShape(pres.shapes.OVAL, { x: x + 0.85, y: 1.35, w: 0.6, h: 0.6, fill: { color: C.accent1 }, line: { type: "none" } });
  txt(s, String(i + 1), { x: x + 0.85, y: 1.35, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  card(s, x, 2.1, 2.3, 2.15, h, b);
});
card(s, 0.5, 4.45, 6.05, 1.3, "정하지 못한 것", "학습률 배정 방식(규칙·튜닝 모두 개선 없음), 학습률 분리에 쓸 네트워크 구조", C.accent4, C.background1, "nf", C.background1);
card(s, 6.75, 4.45, 6.05, 1.3, "RQ 답", "RQ1 구조: 예 · RQ2 효용: 아니오 · RQ3 강건성: 단일 batch 아니오, 평균하면 부분적으로 예");
takeaway(s, "그래디언트 네트워크의 구조를 무작위 모델로 검증하는 틀과, 신뢰할 수 있는 음성 결과를 남겼다", 5.95);

s = content("한계와 후속 제안",
  "(12:10) 한계는 과제와 모델이 작고, 긍정 결과 일부가 단일 seed·probe라는 점입니다. 다음 단계로는 엣지에 그래디언트 크기 수준을 넣어 층 효과를 그래프 안으로 가져오는 것을 가장 먼저 제안합니다.");
card(s, 0.5, 1.35, 6.05, 4.4, "한계", "• MNIST · 뉴런 40개 MLP 하나, 분기 시점 정확도 0.89(천장 효과)\n• 예측력·N₃ 결과는 seed 42, probe 1에서 얻음\n• 기준 네트워크는 사후 선정된 한 장\n• 입력 가중치 행 그래디언트만 관측\n• v3 측정 묶음 2개, L = 50 제외\n• 체계적 문헌 조사 없음", null, null, null, null, 16);
card(s, 6.75, 1.35, 6.05, 4.4, "후속 제안", "P2 엣지 점수에 그래디언트 크기 수준 포함 (층 효과를 그래프로)\nP3 기준 '한 장' 선정 없이 여러 스냅샷 결과 집계\nP4 커뮤니티별 온라인 학습률 적응 (예측력 직접 활용)\nP5 평균 묶음 확대, 모든 묶음에서 무작위보다 나은지\nP6 더 어려운 과제·큰 모델·학습 초기 평가\nP7 시간 네트워크 확장: 커뮤니티 수명, 중심성 변화", C.text2, C.background1, "next", C.background1, 16);

s = content("AI의 역할과 감사의 말",
  "(12:30) AI는 도구로만 썼습니다. 결정은 모두 제가 내렸고, 그 기록을 제출물에 넣었습니다.");
card(s, 0.5, 1.35, 6.05, 4.0, "연구자(전수아)가 한 일", "• 연구 질문, 노드·엣지·core·기준 네트워크 정의(v1)\n• 비교 대상, 평가 지표, 관측 길이 절제 설계\n• 로직 변경 결정: seed 고정, N₃, 네트워크 지표만, 튜닝 전환, batch 평균·이른 구간, 두 묶음 분리, 층×네트워크\n• 결과 검증: seed 42 우연성, 엣지 정의 불변, batch 강건성, Q 출처", null, null, null, null, 15);
card(s, 6.75, 1.35, 6.05, 4.0, "AI(Claude)가 한 일 (도구)", "• 정해진 규칙(쟁점 제기 → 제안 → 연구자 결정 → 실행) 아래 코드 작성·실행\n• 통계 집계, 무작위 모델 계산, 그림·문서 초안\n• 후보안 제시 (채택 여부는 연구자 결정)\n• 모든 질문·검증·결정 기록: user_interaction_log.md", C.background2, null, null, null, 15);
takeaway(s, "감사의 말: [지도교수·조교·팀원 등 기입]", 5.6);

// ================= 부록 =================
sec("부록");
s = content("부록 A. 공동소속 run 분포와 core 순위",
  "부록: a-2의 보충 그림입니다.");
img(s, "analysis/figures/fig1_run_gap_distribution.png", 0.5, 1.3, 6.0, 2.3, "fig1");
img(s, "analysis/figures/fig5_core_ranking_orig_vs_A1.png", 6.8, 1.3, 6.0, 2.3, "fig5");
cap(s, "왼쪽. x: run·공백 길이(스냅샷 수), y: 비율(로그), 파랑 = 실제, 주황 = 라벨 섞기 null. 비교: 실제 run이 더 길다.", 0.5, 3.65, 6.0, 0.6);
cap(s, "오른쪽. x: core 점수(백분위 평균), y: 상위 후보 집합. 왼쪽 returns, 오른쪽 N₃. 비교: 1위 {n7,n12,n17} 유지.", 6.8, 3.65, 6.0, 0.6);
img(s, "analysis/figures/fig3_predictive_validity.png", 0.5, 4.3, 7.3, 2.15, "fig3");
cap(s, "아래. x: 지표, y: 뒤 100장 공동소속 예측 Spearman ρ(왼쪽)와 coverage 통제 부분 ρ(오른쪽). 비교: 통제 후 returns만 음수.", 8.0, 4.6, 4.8, 1.0);

s = content("부록 B. 천장 효과",
  "부록: 분기 시점 정확도가 0.89로 개선 여지가 작습니다.");
img(s, "docs/figures/R1_accuracy_by_step.png", 0.5, 1.3, 7.5, 4.3, "R1");
cap(s, "그림. x: 학습 step(Adam 0.001), y: 정확도(학습·검증·시험). 비교: step 1000에서 시험 0.890으로 평탄.", 8.3, 2.0, 4.5, 1.2);

s = content("부록 C. 재현 방법",
  "부록: 제출 zip의 README에 같은 내용이 명령어와 함께 있습니다.");
bullets(s, ["저장소: GitHub sua6920/Network-Science (코드·요약 결과), 대용량 값은 Git LFS data_archive/",
  "① step_probe/exp.py (SEED 환경변수, 기본 42) → ② new_exp.py → image2.py → select_core_action.py",
  "③ experiments/run_all.sh (v2 비교) → ④ run_v3_select.sh · run_v3_tune.sh · run_v3_layernet.sh (v3)",
  "⑤ analysis/*.py (무작위 모델 검정) → ⑥ docs/figures/make_report_figures.py · make_network_fa2.py (그림)",
  "같은 SEED로 두 번 실행하면 비트 단위로 같은 결과 (CPU, torch 2.x)"], { x: 0.5, y: 1.4, w: 12.3, h: 4.5, fontSize: 16 });

(async () => {
  const out = process.argv[2] || "/tmp/deck/final_raw.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
