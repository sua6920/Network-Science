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
const FOOT = "그래디언트 네트워크 학습률 연구 · 2026-12-12";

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
function card(s, x, y, w, h, head, body, fill, headColor, name, bodyColor) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || C.background2 }, line: { type: "none" }, rectRadius: 0.08, objectName: name });
  txt(s, head, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.45, fontSize: 15, bold: true, color: headColor || C.text2 });
  txt(s, body, { x: x + 0.15, y: y + 0.55, w: w - 0.3, h: h - 0.65, fontSize: 13.5, color: bodyColor || headColor || C.text1 });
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
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: section });
s.addText("그래디언트 공동변동 네트워크로\n학습률 공유 단위를 정할 수 있는가", { placeholder: "title" });
s.addText("MNIST MLP 784→10→20→10 · v1 → v2 → v3 연구 결과 보고\n전수아 · 2026-12-12", { placeholder: "body" });
s.addNotes("이 발표는 학습 중 그래디언트가 비슷하게 움직이는 뉴런들을 네트워크 커뮤니티로 묶어 학습률을 공유하게 하는 아이디어를 검증한 과정과 결과입니다. 결론부터 말하면 구조는 있었지만 성능 이득은 무작위 그룹과 구별되지 않았고, 그 원인과 다음 단계를 정리합니다.");

// ---------------- 2. Purpose / gap / RQ ----------------
s = content("목적, 메우려는 갭, 연구 질문",
  "갭: 학습률 단위는 보통 전역, 파라미터별, 층별처럼 미리 정해져 있습니다. 우리는 학습 동역학에서 데이터로 찾은 '함께 움직이는 뉴런 집단'을 단위로 쓰려 했습니다. 체계적 문헌 조사는 범위 밖이고 배경 문헌은 Baydin et al. 2018입니다.");
card(s, 0.5, 1.4, 3.9, 2.2, "목적", "학습 중 그래디언트가 비슷하게 변하는 뉴런을 네트워크 커뮤니티로 찾아, 학습률을 공유하는 단위로 쓴다");
card(s, 4.7, 1.4, 3.9, 2.2, "갭", "학습률 단위는 전역(SGD), 파라미터별(Adam), 층별처럼 고정되어 있음. 그 중간인 '데이터로 찾은 동역학 집단'을 겨냥");
card(s, 8.9, 1.4, 3.9, 2.2, "주 질문", "커뮤니티로 학습률을 공유하면 Adam이나 같은 크기의 무작위 그룹보다 빨리, 또는 낮은 손실로 수렴하는가?", C.text2, C.background1, "mainq", C.background1);
const rq = [["RQ1", "구조", "그래디언트 공동변동 네트워크의 커뮤니티는 우연 이상인가?"],
            ["RQ2", "강건성", "측정 batch·학습 seed가 바뀌어도 구조가 유지되는가?"],
            ["RQ3", "효용", "커뮤니티 단위 학습률이 무작위 분할보다 나은가? (규칙 배정 / 튜닝)"]];
rq.forEach(([k, h, b], i) => {
  const y = 3.95 + i * 0.7;
  chip(s, 0.5, y + 0.05, k, C.accent1);
  txt(s, [{ text: h + "  ", options: { bold: true, color: C.text2 } }, { text: b }], { x: 1.45, y, w: 11.3, h: 0.5, fontSize: 15, valign: "middle" });
});

// ---------------- 3. Terms ----------------
s = content("핵심 용어 (모든 정의는 보고서 §0)",
  "q는 다른 뉴런과의 비교가 아니라 자기 직전 방향 유지도라는 점, 손실면적비가 ROC-AUC가 아니라는 점, 무작위 대비 백분위 0.5가 우연 수준이라는 점을 강조합니다.");
const terms = [
  ["probe (검증 배치)", "검증 3,000장을 30장씩 나눈 고정 배치 100개. 매 step 직후 역전파만 해서 뉴런별 그래디언트 g_i(t)를 잰다"],
  ["s · Δs · q", "s=‖g‖ 크기, Δs 크기 증감, q=cos(g(t),g(t+1)) 자기 방향 유지도"],
  ["엣지 점수", "5 step 창에서 corr(Δs)+corr(s)+corr(q)의 평균. > 0.5면 엣지, Louvain(seed 42)으로 커뮤니티"],
  ["core · 기준 네트워크", "오래·반복해서 함께 묶인 뉴런 집합(core)이 들어 있는 스냅샷 중 평균 ARI 최대인 한 장"],
  ["L (분기)", "네트워크를 보는 마지막 step. L+1부터 커뮤니티별 학습률로 학습"],
  ["손실면적비", "분기 후 평가 손실 곡선의 평균 ÷ 기준 조건. 1 미만이면 좋음 (ROC-AUC 아님)"],
  ["무작위 대비 백분위", "크기가 같은 무작위 분할 중 더 나쁜 비율. 0.5 = 우연 수준"],
  ["학습률 튜닝", "단일 lr을 2배 간격 격자에서 1,000 step씩 시험해 채점 세트 손실로 고르고, 그룹 배수는 ×¼~×4 좌표 탐색"],
];
terms.forEach(([h, b], i) => {
  const col = i % 2, row = Math.floor(i / 2);
  card(s, 0.5 + col * 6.25, 1.35 + row * 1.38, 6.05, 1.25, h, b);
});

// ---------------- 4. Flow ----------------
s = content("전체 흐름: 문제를 발견할 때마다 한 단계씩 좁혔다",
  "각 단계는 앞 단계에서 발견한 문제를 해결하려고 시작했습니다. 아래 슬라이드에서 단계마다 결과, 좋았던 점, 다음으로 넘어간 이유를 봅니다.");
const flow = [
  ["a", "v1", "원 파이프라인\ncore {n2,n25,n39}", "seed 없음 → 재현 불가"],
  ["a-1", "v2", "seed 고정·저장\ncore {n7,n12,n17}", "재결합 지표 의심"],
  ["a-2", "A-1", "returns → N₃\n구조는 우연 이상", "엣지가 목적에 맞나?"],
  ["a-3", "엣지", "현재 점수 유지\nh 상관 0.218 vs 0.10", "성능 검증으로"],
  ["b", "비교", "core+R2\n이득 재현 안 됨", "원인 분리"],
  ["b-1·2", "원인", "수준 특징 차이 없음\n수렴속도도 우연", "측정 자체 의심"],
  ["c", "batch", "단일 batch는\n잡음 지배", "평균 + 이른 구간"],
  ["d", "v3", "일치도 2–3배↑\nnetwork ≈ random", "층 이상 정보?"],
  ["e", "층×망", "층 안 세분도\n우연 (0.51)", "결론: 층뿐"],
];
flow.forEach(([k, h, b, nx], i) => {
  const x = 0.5 + i * 1.385, W = 1.29;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: W, h: 2.6, fill: { color: C.background2 }, line: { color: i === 8 ? HEX.accent2 : HEX.accent3, width: i === 8 ? 2 : 0.75 }, rectRadius: 0.08 });
  chip(s, x + (W - 0.75) / 2, 1.75, k, i < 4 ? C.accent1 : (i < 8 ? C.accent4 : C.accent2));
  txt(s, h, { x: x + 0.03, y: 2.25, w: W - 0.06, h: 0.4, fontSize: 14, bold: true, color: C.text2, align: "center" });
  txt(s, b, { x: x + 0.03, y: 2.75, w: W - 0.06, h: 1.4, fontSize: 11.5, align: "center" });
  txt(s, "→ " + nx, { x, y: 4.35, w: W, h: 0.8, fontSize: 10.5, color: C.accent3, align: "center" });
});
txt(s, [{ text: "청록 = 구조 검증(긍정 결과)   ", options: { color: C.accent1, bold: true } }, { text: "적갈 = 효용 검증(부정 결과)   ", options: { color: C.accent4, bold: true } }, { text: "주황 = 최신 단계", options: { color: C.accent2, bold: true } }], { x: 0.5, y: 5.5, w: 12.3, h: 0.4, fontSize: 14 });

// ---------------- Section: methods & results ----------------
sec("방법론과 결과");
s = pres.addSlide({ masterName: "SECTION", sectionTitle: section });
s.addText("방법론과 결과", { placeholder: "title" });
s.addText("a → a-1 → a-2 → a-3 → b → b-1·b-2 → c → d", { placeholder: "body" });

function table(s, rows, colW, y, fs, rowH) {
  s.addTable(rows.map((r, i) => r.map(c => ({ text: c, options: { bold: i === 0, color: i === 0 ? HEX.lt1 : HEX.dk1, fill: { color: i === 0 ? HEX.dk2 : (i % 2 ? HEX.lt2 : HEX.lt1) } } }))),
    { x: 0.5, y: y || 1.3, w: 12.3, colW, fontSize: fs || 11.5, fontFace: "Malgun Gothic", border: { type: "solid", pt: 0.5, color: "D5DCE3" }, rowH: rowH || 0.5, valign: "middle", margin: 0.06 });
}

// methods overview (report §3)
s = content("방법론 한눈에 (1/2): 구조를 찾고 검증한 단계",
  "보고서 §3 방법론 요약입니다. 공통 원칙은 쟁점 제기 → 제안 → 사용자 결정 → git 반영 → 실제 실행이며, 모의 실행은 하지 않았습니다. 결정 번호는 docs/status_2026-12-12.md §10 결정 기록입니다.");
table(s, [
  ["단계", "무엇을 했나", "코드", "결정"],
  ["a v1", "Adam 0.001·1,000 step, 매 step probe 100개 그래디언트 → 5 step 창 엣지 점수(> 0.5) → Louvain → J < 0.79 stable span → core 점수 → 기준 네트워크. 폭 25–250 비교는 미채택", "step_probe/exp.py, new_exp.py, image*.py, select_core*.py", "원 md"],
  ["a-1 v2", "SEED로 초기화·셔플 고정, cuda 자동, 그림 KeyError 수정. 가중치·편향·Adam 상태·RNG 저장. 엣지 함수 불변. run 폴더 덮어쓰지 않음", "exp.py, runs_log.csv", "#1, #2"],
  ["a-2 A-1", "v2 seed42 update1 200장·780쌍. null = 스냅샷별 라벨 섞기 200회. run·gap 분포, N_ℓ 유의성, 앞 100장 → 뒤 100장 예측 ρ, coverage 통제 ρ", "analysis/run_metric_check.py, select_core.py (min_run=3)", "#3"],
  ["a-3 엣지", "h_i = −g_i·u_i(가중치 차분). h 상관 엣지 vs 현재 엣지. 창 w 그룹이 창 w+1에서 h를 함께 움직이는지 무작위 그룹과 비교(편향 포함 재확인)", "analysis/hypergrad_edge_compare.py (--bias)", "#4"],
  ["보충 Q", "저장된 기준 분할 66개의 가중 모듈러리티. null: 크기 맞춘 라벨 섞기 200개, 차수 유지 재배선 50개 + Louvain", "analysis/modularity_check.py", "–"],
], [1.2, 6.9, 3.2, 1.0], 1.3, 13, 0.85);

s = content("방법론 한눈에 (2/2): 효용을 검증한 단계",
  "b의 R2 규칙: 커뮤니티 평균 q̄의 커뮤니티 간 z점수 → 배수 2^clip(z,−1,1). q̄는 분기 직전 25 step, probe 1–50으로 계산하고, Adam step 뒤 행별 이동에 배수를 곱합니다(compare.py:78 r2_mults). d의 SGD 단일 lr 격자는 0.003–0.4(2배 간격), Adam은 0.0000625–0.008입니다.");
table(s, [
  ["단계", "무엇을 했나", "코드", "결정"],
  ["b 비교", "1–1000 관측 → 1001부터 2,000 step, 배치 순서 3개. ① Adam ② Adam-HD ③ core+R2 ④ 직전 스냅샷+R2 ⑤ seed 0–3 각자 ⑥ 무작위 20개+R2. 강건성 16회, 절제 L=500/200/100. 평가 2,500장 손실면적비", "experiments/compare.py, run_all.sh, summarize.py", "#5–#13"],
  ["b-1 원인", "seed 0–3 커뮤니티별 1−q̄를 probe 절반·시간 절반으로 나눠 순위 재현성, 무작위 그룹 대비 순열 검정. 후보 특징 5개(trend·osc·vol·turn·bb), K=25/100", "analysis/q_reliability.py, community_feature_reliability.py", "–"],
  ["b-2 속도", "기존 curves.json에서 정확도 0.85/0.88/0.90 첫 도달 step → 무작위 대비 백분위 (새 학습 없음)", "analysis/convergence_speed.py", "사용자 제안"],
  ["c batch", "seed 0–3에서 batch 1–5로 고른 기준 분할 간 ARI, 같은 step·뉴런의 batch 간 방향 코사인(시기별), s·Δs 시계열 상관", "analysis/batch_robustness.py", "사용자 질문"],
  ["d v3", "묶음 A(1–25)·B(26–50) 750장 평균 그래디언트, step 1–200, L ∈ {100,150,200}. 튜닝: 단일 lr 격자 → 그룹 배수 ×¼–×4 좌표 탐색 2 pass, 반대 묶음 채점, 평가 세트 최종. network·layer·single·random×10·default × SGD·Adam = 60조합", "experiments/v3_avg_network.py, tune.py, analysis/v3_set_agreement.py, v3_consensus_check.py", "2026-12-12"],
  ["e 층×망", "층 3개 × v3 커뮤니티 교차 그룹(layernet) vs 층 안 무작위 세분 10개(layerrand, 그룹 수·크기 동일). d와 같은 튜닝 규칙·예산, SGD, 30조합 330회", "tune.py (layernet, layerrandNN), run_v3_layernet.sh, summarize_v3_layernet.py", "P1 승인"],
], [1.2, 6.9, 3.2, 1.0], 1.3, 11.5, 0.76);

// transition logic (report §4 "→ 넘어간 로직")
s = content("단계 전환 로직 (1/2): 왜 다음 단계로 갔나",
  "보고서 §4의 '넘어간 로직'을 그대로 옮겼습니다. 각 단계는 앞 단계에서 드러난 문제를 해결하려고 시작했습니다.");
table(s, [
  ["전환", "이유 (보고서 §4)"],
  ["a → a-1", "① seed가 데이터 분할에만 있어 초기화·셔플이 재현되지 않음 ② 학습률 원리에 필요한 실제 이동 u, Adam 상태, 편향 그래디언트 미저장 ③ 기준 네트워크가 1–1000 전체를 보고 고른 사후 선정이라 개입 실험에 못 씀"],
  ["a-1 → a-2", "평균 ARI 1위와 2위 차이 0.0003으로 선택이 불안정. 재결합(returns)이 1장짜리 깜빡임도 세서 우연한 변동에 점수를 주는지 의심. 사용자 요청: 재결합의 잦음과 지속성을 둘 다 확보"],
  ["a-2 → a-3", "core 고르는 방식은 정리됨. 남은 질문은 엣지 자체가 학습률 공유라는 목적에 맞는 관계를 담는가. 사용자가 하이퍼그래디언트 신호 상관과의 비교를 요청"],
  ["a-3 → b", "구조가 있고(a-2) 목적에 맞는 신호도 있으니(a-3), 실제 학습에서 성능 이득이 나는지 볼 차례"],
  ["b → b-1", "실패한 것은 'core 분할 × R2' 조합. 분할 탓인지 규칙 탓인지 분리 필요. 사용자: '할당 방식이 잘못됐다는 것이지 네트워크로 나누는 게 무의미하다는 뜻은 아니지?' → R2의 입력 q̄부터 점검"],
], [1.9, 10.4], 1.3, 14, 0.88);

s = content("단계 전환 로직 (2/2): 왜 다음 단계로 갔나",
  "c에서 d로 갈 때 엣지 점수 식, 문턱 0.5, Louvain seed 42는 그대로 두고 측정 방식(평균)과 시기(이른 구간)만 바꿨습니다.");
table(s, [
  ["전환", "이유 (보고서 §4)"],
  ["b-1 → b-2, d", "사용자 대안 두 가지: ① 분기가 너무 늦어(둘 다 충분히 배운 뒤) 차이가 없을 수 있으니 수렴속도로 보자 ② 규칙을 찾지 말고 튜닝으로 커뮤니티별 lr 조합을 찾고, Adam은 이미 적응형이니 SGD와도 비교하자"],
  ["b-2 → c", "튜닝 설계 중 사용자 지적: 'batch 1로 고른 네트워크를 다른 probe에 똑같이 적용하려면, 그 네트워크가 다른 batch에서도 best여야 하지 않나?' → 기존 값으로 바로 검증"],
  ["c → d", "사용자: '그러면 step 1000이 너무 늦게 자른 것 때문이냐?' → 시기(늦을수록 코사인 하락)와 측정량(이른 시기에도 0.26–0.28) 둘 다 원인 → 여러 batch 평균(잡음↓) + 이른 구간(step ≤ 200)"],
  ["d 안에서", "두 묶음이 다른 네트워크를 고름 → 사용자 해석: '네트워크 고르는 기준도 규칙을 찾을 수 없다' → 대신 '각각 따로 해도 다 잘 나오면 강건'으로 각각 튜닝. 2묶음에서 이득이 없어 합의대로 5묶음은 생략"],
  ["d → e", "쓸모가 확인된 유일한 구조는 층(그래디언트 크기 수준). 다음 질문은 '네트워크가 층 구분 이상의 정보를 주는가'(P1: 층 + 네트워크 세분 vs 층 + 무작위 세분)"],
  ["e → 결론", "규칙 배정(b), 튜닝(d), 층 안 세분(e) 세 방식 모두 무작위와 구별 안 됨 → RQ3 '아니오'. 남은 방향은 엣지에 크기 수준 포함(P2), 다른 과제(P6)"],
], [1.9, 10.4], 1.3, 13, 0.78);

// a: v1
s = content("a. v1 원 파이프라인: '전체 군집' 대신 '지속되는 core'를 보다",
  "v1은 학교 GPU에서 실행했고 그 그림들(641–645, v1 SVG, ARI 100장)은 git에 없습니다. 그래서 수치는 원 결정 문서에서 인용했고, 그림은 같은 파이프라인의 v2 결과로 다음 슬라이드에서 보여 줍니다.");
const steps = [["1", "관측", "Adam 0.001, 1,000 step. 매 step 후 probe 100개 그래디언트 저장"], ["2", "네트워크", "probe별 5 step 창 → 엣지 점수 → Louvain\n(probe당 스냅샷 200장)"], ["3", "시간 추적", "인접 스냅샷 교체율 J < 0.79로 이어지는 stable span"], ["4", "core 선정", "표시 빈도·크기·재결합·최장 유지의 백분위 평균"], ["5", "기준 네트워크", "core가 함께 있는 스냅샷 중 평균 ARI 최대 1장"]];
steps.forEach(([n, h, b], i) => {
  const y = 1.4 + i * 0.88;
  chip(s, 0.5, y + 0.12, n, C.accent1);
  txt(s, h, { x: 1.45, y, w: 1.9, h: 0.6, fontSize: 15, bold: true, color: C.text2, valign: "middle" });
  txt(s, b, { x: 3.35, y, w: 4.2, h: 0.75, fontSize: 12.5, valign: "middle" });
});
card(s, 8.0, 1.4, 4.8, 2.1, "v1 결과 (원 md)", "막대 416개, 라벨 375개 → core {n2, n25, n39}\n기준 네트워크 steps0641-0645_update1");
card(s, 8.0, 3.7, 4.8, 2.2, "좋았던 점 · 의의", "전체 분할은 계속 바뀌어도 일부 뉴런은 반복해서 함께 묶인다는 관찰을 정식화. '누가 공유할지(커뮤니티)'와 '얼마로(lr 방향)'를 나눈 설계 원칙", C.background2);
takeaway(s, "→ a-1로: seed가 데이터 분할에만 있어 재현 불가, 실제 이동 u·Adam 상태 미저장, 1–1000을 다 보고 고른 사후 선정");

// a-1: v2
s = content("a-1. v2: 같은 seed면 비트 단위로 재현된다",
  "seed, cuda 자동 선택, 그림 KeyError만 고치고 저장 항목을 추가했습니다. 엣지 점수 함수는 바꾸지 않았습니다. 1위와 2위 평균 ARI 차이가 0.0003이라 선택이 불안정하다는 점이 다음 단계의 출발점입니다.");
img(s, "docs/figures/N1_v2_seed42_steps0721-0725_fa2.png", 0.4, 1.15, 5.9, 5.05, "v2 기준 네트워크 (ForceAtlas2)");
stat(s, 6.6, 1.25, 3.3, "{n7, n12, n17}", "v2 core · 기준 steps0721-0725 · 커뮤니티 14/13/11 + 엣지 없는 n3·n30", C.accent1, 30);
stat(s, 10.1, 1.25, 2.7, "0.0003", "평균 ARI 1위(0.1333)와 2위(0.1330)의 차이 → 선택 불안정", C.accent1, 30);
img(s, "outputs/run_v2_seed42_20261211_155144_914058/ari/update1_ari.png", 6.6, 2.85, 6.2, 1.45, "v2 인접 스냅샷 ARI");
txt(s, "인접 스냅샷 ARI (200장): 0–0.5에서 크게 흔들림 → 전체 분할은 계속 바뀜", { x: 6.6, y: 4.3, w: 6.2, h: 0.3, fontSize: 10.5, color: C.accent3 });
card(s, 6.6, 4.65, 6.2, 1.45, "좋았던 점 · 의의", "같은 출발점·배치 순서를 공유하는 쌍대 비교가 가능해짐. v1과 core가 달라 seed 강건성 검증의 근거가 됨");
takeaway(s, "→ a-2로: 재결합(returns)이 1장짜리 깜빡임도 세서 우연한 변동에 점수를 주는 것 아닌가?", 6.3);

// a-1 supplement: modularity
s = content("a-1 보충. 기준 분할의 모듈러리티 Q는 무작위 그래프보다 뚜렷하다",
  "'Q 0.43–0.56'은 v2, probe 1, L=1000의 기준 분할 5개(seed 0, 1, 2, 3, 42)에서 나온 값입니다. git의 graphml로 다시 계산해 0.425–0.555로 확인했습니다. 무작위 라벨 비교는 Louvain이 Q를 최대화하므로 약한 null입니다. 그래서 차수를 유지한 재배선 그래프 50개에 같은 Louvain을 돌린 null도 썼고, 저장된 기준 분할 66개가 모두 그보다 높았습니다. 다만 Q는 한 장 안에서의 뚜렷함일 뿐, batch를 바꿔도 같은지나 학습률 공유에 쓸모 있는지는 말해 주지 않습니다.");
img(s, "docs/figures/R7_modularity.png", 0.5, 1.25, 7.9, 4.75, "R7 모듈러리티");
stat(s, 8.7, 1.3, 4.1, "0.43–0.56", "출처: v2 probe 1 · L=1000 · seed 0–3, 42 (0.425 / 0.475 / 0.470 / 0.509 / 0.555)", C.accent2, 36);
stat(s, 8.7, 2.85, 4.1, "66 / 66", "기준 분할이 재배선 null 50개의 최대 Q보다 높음 (v2 36 + v3 30)", C.accent1, 36);
card(s, 8.7, 4.4, 4.1, 1.6, "좋았던 점 · 의의", "RQ1 근거 추가: 그래디언트 공동변동 그래프 자체에 커뮤니티 구조가 있음 (Q − 재배선 평균 중앙값 +0.19–0.31)");
takeaway(s, "한계: Q는 '그 한 장'의 뚜렷함만 말함. 강건성(c, d)과 효용(b, d)은 따로 검증해야 함 · 코드 analysis/modularity_check.py", 6.15);

// a-2
s = content("a-2. A-1: 재결합은 '자주'가 아니라 '길게'일 때 의미 있다",
  "null은 스냅샷마다 커뮤니티 라벨을 섞은 것 200회입니다. returns는 유의 쌍 35개로 우연 기대치 39개와 같고, N₃는 228개입니다. 사용자 가설(길이로 판정하면 너무 많이 탈락)은 데이터로 기각했습니다. core는 그대로 유지됐습니다.");
img(s, "analysis/figures/fig2_Nl_significance.png", 0.5, 1.3, 5.6, 3.5, "fig2 N_l 유의성");
img(s, "analysis/figures/fig3_predictive_validity.png", 6.3, 1.3, 6.5, 2.3, "fig3 예측 타당도");
stat(s, 6.4, 3.55, 3.0, "35 → 228", "null보다 유의한 쌍: returns → N₃ (우연 기대 39)");
stat(s, 9.7, 3.55, 3.1, "+0.11", "coverage 통제 후 N₃의 추가 예측력 (returns −0.09)");
card(s, 0.5, 5.0, 12.3, 1.05, "좋았던 점 · 의의 (RQ1 첫 긍정 증거)", "공동소속 run은 null보다 덜 자주, 더 길게 나타남 → 우연으로 설명되지 않는 지속적 구조. 근거: fig1–3, fig5 · analysis/run_metric_check.py");
takeaway(s, "다음 장: fig1(run 길이 분포)과 fig5(A-1 전후 core 순위)로 가설 검정과 core 유지를 확인", 6.15);

// a-2 supplement: fig1, fig5
s = content("a-2 보충. 공동소속은 '덜 자주, 길게' · A-1 후에도 core 유지",
  "fig1은 관측 run 길이 분포가 null보다 긴 쪽에 몰려 있음을 보여 줍니다(run=1 비율 0.648 vs null 0.742, run 수 31.7 vs 38.0). fig5는 원래 점수(returns)와 A-1 점수(N₃)로 매긴 core 후보 순위입니다. 1위 {n7,n12,n17}이 유지됐지만 2위 {n14,n35,n40}와의 차이가 0.868 vs 0.865로 작습니다.");
img(s, "analysis/figures/fig1_run_gap_distribution.png", 0.5, 1.3, 6.0, 3.3, "fig1 run·gap 길이 분포");
img(s, "analysis/figures/fig5_core_ranking_orig_vs_A1.png", 6.8, 1.3, 6.0, 3.3, "fig5 core 순위 원본 vs A-1");
txt(s, "fig1. 공동소속 run·gap 길이: 관측 vs null", { x: 0.5, y: 4.65, w: 6.0, h: 0.35, fontSize: 12, color: C.accent3, align: "center" });
txt(s, "fig5. core 순위: returns 점수 vs N₃ 점수(A-1)", { x: 6.8, y: 4.65, w: 6.0, h: 0.35, fontSize: 12, color: C.accent3, align: "center" });
card(s, 0.5, 5.05, 6.0, 1.0, "사용자 가설 검정", "'길이로 판정하면 너무 많이 탈락한다' → 기각. gap 허용(g=2)은 유의 쌍이 21–31개로 오히려 감소", C.background2);
card(s, 6.8, 5.05, 6.0, 1.0, "결정 #3", "재결합 지표 returns → N₃ (select_core.py min_run=3). v2 core {n7,n12,n17} 유지 (0.868, 2위 0.865)", C.background2);
takeaway(s, "→ a-3로: core 선정은 정리됨. 그런데 엣지 자체가 '학습률 공유'라는 목적에 맞는 관계를 담는가?", 6.25);

// a-3
s = content("a-3. 현재 엣지로 묶은 그룹은 다음 구간 학습률 신호를 함께 움직인다",
  "h = −g·u는 직전 이동을 키웠다면 probe 손실이 더 줄었을지를 보는 하이퍼그래디언트 신호입니다. 창 w의 그룹을 창 w+1에서 평가했습니다. 편향을 넣어도 결과가 같습니다(비중 1.6%). 단, seed 42와 probe 하나로 얻은 결과입니다.");
img(s, "analysis/figures/fig4_edge_score_vs_hypergrad.png", 0.5, 1.35, 8.2, 2.85, "fig4 엣지 점수 vs 하이퍼그래디언트");
stat(s, 9.0, 1.35, 3.8, "0.218", "현재 엣지 그룹의 다음 창 그룹 내 h 상관");
stat(s, 9.0, 2.75, 3.8, "0.10", "같은 크기 무작위 그룹 (h 상관 엣지 그룹 0.159)", C.accent3);
card(s, 0.5, 4.4, 6.0, 1.6, "좋았던 점 · 의의", "프로젝트에서 가장 강한 긍정 결과. 네트워크가 '학습률을 같은 방향으로 원하는 정도'를 무작위의 약 2배로 함께 묶음 → 원 엣지 정의 유지의 근거");
card(s, 6.8, 4.4, 6.0, 1.6, "한계", "seed 42 · probe 1 하나. 이후 c 단계에서 단일 probe 측정이 잡음 지배임이 드러나 재검증이 필요");
takeaway(s, "→ b로: 구조도 있고 목적에 맞는 신호도 있다. 이제 실제 학습에서 성능 이득이 나는가?", 6.15);

// b design
s = content("b. 비교 실험 설계: 무작위 분할이 핵심 대조군",
  "분기는 step 1000 직후이고 2,000 step 학습합니다. R2는 커뮤니티 평균 q의 z점수로 배수를 정했습니다. 사용자 결정으로 하이퍼그래디언트를 쓰는 R1은 제외했습니다. 학습률 결정용 probe 1–50과 평가용 51–100+test를 분리했습니다.");
const arms = [["①", "Adam 0.001", "기준선"], ["②", "Adam-HD", "일반 lr 적응 대비"], ["③", "core 분할 + R2", "연구 가설"], ["④", "직전 스냅샷 + R2", "'고르는 과정'의 효과"], ["⑤", "seed 0–3 각자", "seed 재현성"], ["⑥", "무작위 분할 ×20 + R2", "'누구와 묶었나'의 효과"]];
arms.forEach(([k, h, b], i) => {
  const col = i % 3, row = Math.floor(i / 3);
  card(s, 0.5 + col * 4.15, 1.35 + row * 1.35, 3.95, 1.2, k + " " + h, b, i === 5 ? C.text2 : C.background2, i === 5 ? C.background1 : C.text2, "arm" + i, i === 5 ? C.background1 : C.text1);
});
bullets(s, [
  "R2 배수: 2^clip(z, −1, 1), z = 커뮤니티 평균 q̄의 커뮤니티 간 z점수 → lr 0.0005–0.002, 분기 후 고정",
  "강건성: seed {0,1,2,3} × 검증 배치 2–5 = 16회 · 관측 길이 절제 L = 500, 200, 100",
  "평가: probe 51–100 + test 2,500장의 손실면적비, 배치 순서 3개 · 총 core 선정 36건, 실패 0",
], { x: 0.5, y: 4.2, w: 12.3, h: 1.8, fontSize: 14 });

// b result
s = content("b 결과. seed 42의 '95%'는 재현되지 않았다",
  "seed 42 본 실험에서 core는 무작위 20개 중 95%보다 좋았지만, 36건 전체 백분위는 0.05–1.0에 고르게 퍼져 평균 0.50입니다. 로직이 같은지 재선정으로 확인했고, seed 5개 중 하나가 우연히 0.95 이상일 확률은 약 23%입니다.");
img(s, "docs/figures/R2_v2_comparison_core_vs_random.png", 0.5, 1.3, 12.3, 2.9, "R2 core vs 무작위");
stat(s, 0.6, 4.3, 3.0, "0.50", "36건 무작위 대비 백분위 평균 (우연 0.5)", C.accent4);
stat(s, 3.9, 4.3, 3.0, "±1–2%", "모든 조건의 Adam 대비 차이 = 무작위끼리 차이", C.accent4);
card(s, 7.2, 4.3, 5.6, 1.7, "좋았던 점 · 의의", "seed 하나만 봤다면 '효과 있음'으로 잘못 결론. 무작위 대비 백분위 + seed×batch 반복이 거짓 양성을 실제로 걸러냄 → 이 평가 틀을 v3에서도 재사용. probe 1–50(결정용)과 51–100(평가용) 분리로 누수 차단");
takeaway(s, "다음 장: seed 42만 높았던 이유, 관측 길이 절제, 천장 효과(R1)", 6.15);

// b result supplement
s = content("b 결과 보충. seed 42는 우연, 절제·천장 효과 점검",
  "R1은 v2 seed 42의 저장된 가중치로 평가한 step별 정확도입니다. 분기 시점(step 1000) test 정확도가 0.890이고 test 1,000장의 표준오차가 약 1%p라서, 남은 개선 여지가 작습니다.");
img(s, "docs/figures/R1_accuracy_by_step.png", 0.5, 1.3, 6.3, 3.7, "R1 천장 효과");
txt(s, "R1. v2 seed 42 step별 정확도 (train · val · test)", { x: 0.5, y: 5.1, w: 6.3, h: 0.4, fontSize: 12, color: C.accent3, align: "center" });
card(s, 7.1, 1.3, 5.7, 1.5, "seed 42만 높았던 이유", "로직은 모든 seed에서 동일(같은 조건 재선정으로 분할 완전 일치 확인). seed 5개 중 하나가 우연히 0.95 이상일 확률 약 23%");
card(s, 7.1, 2.95, 5.7, 1.5, "관측 길이 절제 (L = 500, 200, 100)", "L=100에서 core 0.988이지만 Adam-HD도 0.984로 함께 좋아짐 → 초기 구간에 lr 조정 여지가 크다는 뜻이지 core의 효과 아님");
card(s, 7.1, 4.6, 5.7, 1.4, "천장 효과 (R1)", "분기 시점 test 0.890, 표준오차 약 1%p. 모든 조건이 Adam 대비 ±1–2%, Adam-HD도 0.999");
takeaway(s, "→ b-1로: 실패한 것은 'core 분할 × R2' 조합. 분할 탓인가, 배정 규칙 탓인가?", 6.15);

// b-1
s = content("b-1. 원인: 커뮤니티는 '패턴'으로 나뉘는데 배정은 '수준'으로",
  "q̄는 모든 커뮤니티에서 0.993–0.998로 거의 같았고, seed 0–2에서는 반분하면 순위가 뒤집혔습니다. seed 3의 p=0.005는 log(1−q)로 바꾸면 0.62로 사라졌습니다. 후보 특징 5개도 커뮤니티 간 차이가 무작위 그룹보다 크지 않았습니다.");
img(s, "docs/figures/R3_community_feature_reliability.png", 0.5, 1.3, 6.4, 3.6, "R3 커뮤니티 특징 재현성");
card(s, 7.2, 1.35, 5.6, 1.5, "관찰", "q̄_C = 0.993–0.998, 순열 p = 0.86–0.94 (seed 0–2). 특징 5개(trend·osc·vol·turn·bb) 모두 통과 seed 0–1/5");
card(s, 7.2, 3.0, 5.6, 1.9, "해석", "엣지는 '언제 함께 오르내리는가'(공동변동)를 본다. 평균 수준은 커뮤니티마다 같다 → R2는 그래프가 구별하지 않는 성질로 lr을 정한 셈");
card(s, 0.5, 5.05, 12.3, 0.95, "좋았던 점 · 의의", "실패 원인을 구체적으로 특정: 네트워크 구조에서 lr 값을 유도하려면 이론적 근거가 필요하다 (큰 그래디언트에 큰 lr이 유리하다는 보장 없음)");
takeaway(s, "→ b-2·d로: 분기가 늦어서일 수도 있으니 수렴속도로 보자 / 규칙 대신 튜닝, Adam 대신 SGD도", 6.15);

// b-2
s = content("b-2. 수렴속도로 바꿔 봐도 core ≈ 무작위",
  "새 학습 없이 기존 곡선에서 목표 정확도 도달 step을 계산했습니다. L=100(분기 시 정확도 약 57%)에서도 이득이 없어서, 분기가 늦어서라는 설명만으로는 부족합니다.");
img(s, "docs/figures/R4_convergence_speed.png", 0.5, 1.3, 7.2, 3.9, "R4 수렴속도");
stat(s, 8.1, 1.4, 4.7, "0.24–0.64", "core가 무작위보다 빨리 도달한 비율 (L × 목표 0.85/0.88/0.90)", C.accent4);
stat(s, 8.1, 3.0, 4.7, "8 / 21", "L=1000, 목표 0.90에서 core가 Adam보다 빠른 경우", C.accent4);
card(s, 8.1, 4.5, 4.7, 1.5, "좋았던 점 · 의의", "결론이 지표 선택(손실면적 vs 도달 시간)에 따른 것이 아님. L=100(정확도 약 57%)에서도 이득 없음 → '분기가 늦어서'만으로는 설명 안 됨");
takeaway(s, "→ c로: 'batch 1로 고른 네트워크가 다른 batch에서도 best인가?' (사용자 질문)", 6.15);

// c
s = content("c. 30장짜리 probe 하나의 그래디언트는 batch 잡음이 대부분이다",
  "같은 step, 같은 뉴런인데 측정 batch만 바꾸면 방향 코사인이 step 200 이후 0.05 수준입니다. batch 1–5로 각각 고른 기준 분할의 ARI는 seed별 0.03–0.19이고, core도 batch마다 다릅니다. 시기와 측정량 둘 다 원인입니다.");
img(s, "docs/figures/R5_batch_dependence_v3_agreement.png", 0.5, 1.3, 12.3, 3.3, "R5 batch 의존성과 v3 일치도");
stat(s, 0.6, 4.7, 3.6, "0.28 → 0.05", "batch 간 그래디언트 코사인 (step 1–20 → 200 이후)", C.accent4);
stat(s, 4.4, 4.7, 3.6, "0.03–0.19", "batch 1–5 기준 분할 간 ARI (seed 0–3)", C.accent4);
card(s, 8.2, 4.7, 4.6, 1.35, "좋았던 점 · 의의", "v2 실패의 근본 원인 후보 특정(s 상관 0.05, Δs 0.08도 낮음). a-3도 단일 batch 기반이라 재검증 필요");
takeaway(s, "→ d로: 여러 batch 평균(잡음↓) + 이른 구간 step ≤ 200 (시기). 엣지 점수 식은 그대로", 6.15);

// d design
s = content("d. v3 설계: 평균 그래디언트 네트워크 + 같은 예산의 학습률 튜닝",
  "튜닝은 사용자 지정 방식인 '배정 → val 채점 → 수정 → 재채점'입니다. 단일 lr은 SGD 0.003–0.4, Adam 0.0000625–0.008 격자(2배 간격)에서 1,000 step씩 시험해 채점 세트 손실로 고릅니다. 그 뒤 그룹 배수를 ×¼–×4 좌표 탐색으로 2회 반복합니다. 최종 평가는 2,000 step 학습 후 평가 세트에서 합니다.");
const v3 = [["네트워크 측정", "묶음 A = probe 1–25, B = 26–50 (각 750장) 평균 그래디언트로 step 1–200 네트워크. L ∈ {100, 150, 200}"],
            ["튜닝 채점", "반대 묶음으로 채점 (A 네트워크 → B). 측정에 쓴 이미지로 채점하지 않음"],
            ["최종 평가", "probe 51–100 + test 2,500장, 배치 순서 3개 평균의 손실면적"]];
v3.forEach(([h, b], i) => card(s, 0.5, 1.35 + i * 1.3, 6.2, 1.15, h, b));
const grp = [["network", "기준 네트워크 커뮤니티", C.accent1], ["layer", "층별 3그룹", C.accent2], ["single", "전역 lr 하나만 튜닝", C.accent5], ["random ×10", "같은 크기 무작위 분할", C.accent3], ["default", "튜닝 없음 (Adam 0.001, SGD 0.1)", C.text2]];
txt(s, "비교 그룹 (SGD · Adam 각각)", { x: 7.0, y: 1.35, w: 5.8, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
grp.forEach(([k, b, c], i) => {
  const y = 1.85 + i * 0.68;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.0, y, w: 1.7, h: 0.5, fill: { color: c }, line: { type: "none" }, rectRadius: 0.1 });
  txt(s, k, { x: 7.0, y, w: 1.7, h: 0.5, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  txt(s, b, { x: 8.85, y, w: 3.95, h: 0.5, fontSize: 13, valign: "middle" });
});
takeaway(s, "규모: seed 5 × L 3 × 묶음 2 × 옵티마이저 2 = 60조합, 실행 780 + default 30, 실패 0", 5.4);

// d result 1
s = content("d 결과 ①: 평균하면 네트워크는 안정, '한 장 고르기'는 불안정",
  "같은 창 분할 ARI는 평균 묶음 0.17–0.45, 단일 batch 0.04–0.24입니다. 그런데 기준 네트워크 한 장을 고르면 두 묶음이 다른 시점을 고르는 경우가 많아 ARI가 대부분 −0.02–0.25입니다. 예시는 seed 42, L=200입니다. 합의 분할은 조각나서 대안이 되지 못했습니다.");
img(s, "docs/figures/N2_v3_setA_steps0171-0175_fa2.png", 0.4, 1.15, 4.75, 4.45, "v3 A 묶음 기준 네트워크 (ForceAtlas2)");
img(s, "docs/figures/N3_v3_setB_steps0056-0060_fa2.png", 5.15, 1.15, 4.75, 4.45, "v3 B 묶음 기준 네트워크 (ForceAtlas2)");
txt(s, "묶음 A (probe 1–25): step 171–175, core {n4, n16}", { x: 0.4, y: 5.65, w: 4.75, h: 0.35, fontSize: 11.5, color: C.accent3, align: "center" });
txt(s, "묶음 B (probe 26–50): step 56–60, core {n17, n29}", { x: 5.15, y: 5.65, w: 4.75, h: 0.35, fontSize: 11.5, color: C.accent3, align: "center" });
stat(s, 10.1, 1.25, 2.7, "0.17–0.45", "같은 창 분할 ARI, 평균 A vs B (단일 batch 0.04–0.24)", C.accent1, 28);
stat(s, 10.1, 2.75, 2.7, "−0.02–0.25", "기준 한 장의 분할 ARI (예외 seed 1 L=150: 0.55)", C.accent4, 28);
card(s, 10.1, 4.25, 2.7, 1.8, "좋았던 점 · 의의", "평균하면 네트워크가 batch에 2–3배 안정 → 측정 지침");
takeaway(s, "사용자 판단: 규칙은 못 찾아도 '두 묶음을 따로 돌려 둘 다 잘 나오면 강건' → 각각 튜닝", 6.15);

// d result 2
s = content("d 결과 ②: 튜닝해도 network ≈ random, 쓸모 있던 구조는 층뿐",
  "Adam 0.001 대비 낮은 손실은 성과가 아닙니다. 같은 방식으로 튜닝한 Adam(대부분 0.004)이 튜닝한 SGD보다 약 9% 좋았으므로, 이 결과는 '이 분기 구간에서 Adam 0.001이 최적 lr이 아니었다'는 뜻일 뿐입니다. 그룹 튜닝은 채점 세트에서만 좋아지고 평가 세트에서 사라졌습니다(과적합).");
img(s, "docs/figures/R6_v3_tuning.png", 0.5, 1.3, 12.3, 3.15, "R6 v3 튜닝");
stat(s, 0.6, 4.5, 3.2, "0.56 / 0.48", "network의 무작위 대비 백분위 Adam / SGD (n=30씩, 우연 0.5)", C.accent4, 32);
stat(s, 3.9, 4.5, 2.8, "0.985", "SGD 층별 3그룹 손실면적비 (약 1.5% 개선)", C.accent2);
card(s, 7.0, 4.5, 5.8, 1.5, "좋았던 점 · 의의", "다이얼 수 효과를 무작위로 통제해 잘못된 귀인을 막음. 층(크기 수준 차이)이 유효한 분리 기준이라는 단서. 그룹 튜닝은 과적합(단일 lr 대비 1.005/1.002), test 0.902–0.905");
takeaway(s, "튜닝 SGD < Adam 0.001은 성과 아님: 튜닝한 Adam(0.004)이 튜닝 SGD보다 약 9% 더 좋음 → 'Adam 0.001이 최적이 아니었다'", 6.15);

// e: layer x network
s = content("e. 층 안을 네트워크로 더 나눠도 무작위 세분과 같다",
  "제안 P1을 사용자 승인 후 실행했습니다. layernet은 층 3개 × v3 기준 네트워크 커뮤니티의 교차 그룹(9–21개), layerrand는 각 층 안에서 커뮤니티 라벨만 섞어 그룹 수와 크기를 맞춘 무작위 세분 10개입니다. 튜닝 규칙과 예산은 d와 같고 SGD만 썼습니다. 튜닝 SGD가 Adam 기본값보다 낮은 손실을 보여도 성과로 보지 않습니다(튜닝 Adam이 약 9% 더 좋음).");
img(s, "docs/figures/R8_layer_network_subdivision.png", 0.5, 1.3, 12.3, 3.15, "R8 층 + 네트워크 세분");
stat(s, 0.6, 4.5, 3.0, "0.51", "층×네트워크의 층×무작위 대비 백분위 (n=30, 우연 0.5)", C.accent4);
stat(s, 3.7, 4.5, 3.6, "0.985 / 0.986 / 0.983", "손실면적비: 층 3그룹 / 층×네트워크 / 층×무작위", C.accent4, 20);
card(s, 7.4, 4.5, 5.4, 1.5, "좋았던 점 · 의의", "같은 예산·같은 그룹 크기의 무작위 세분과 맞붙여 P1을 한 번에 판정. 학습률에 쓸모 있는 구조는 층(크기 수준)뿐임을 확인");
takeaway(s, "→ 결론: 규칙(b)·튜닝(d)·층 안 세분(e) 모두 무작위와 구별 안 됨. 남은 방향은 엣지에 크기 수준 포함(P2)", 6.15);

// ---------------- Conclusions ----------------
sec("결론과 제안");
s = pres.addSlide({ masterName: "SECTION", sectionTitle: section });
s.addText("결론과 제안", { placeholder: "title" });
s.addText("구조는 있었다. 그러나 학습률 공유 단위로서의 이득은 무작위와 구별되지 않았다", { placeholder: "body" });

s = content("연구 질문별 답",
  "결론은 이 설정(MNIST, 소형 MLP, 학습 5 epoch) 범위에 한정됩니다. 모든 결론의 그림, 코드, 값 파일은 보고서 §5.4 대응표에 있습니다.");
const ans = [
  ["RQ1 구조", "예", "N₃ 유의 228쌍 (우연 39) · 다음 구간 h 상관 0.218 vs 0.10 · Q 66개 모두 재배선 null 초과", C.accent5],
  ["RQ2 강건성", "부분적", "단일 batch: 아니오 (코사인 0.05, ARI 0.03–0.19) · 평균: 네트워크는 2–3배↑, 기준 한 장 선정은 불안정", C.accent2],
  ["RQ3 효용", "아니오", "R2 백분위 0.48–0.55 · 수렴속도 0.24–0.64 · 튜닝 0.56 / 0.48 · 층 안 세분 0.51", C.accent4],
  ["주 질문", "증거 없음", "Adam·무작위보다 빠르거나 낮다는 증거 없음. 층별만 SGD 약 1.5%, 층을 더 나눠도 이득 없음", C.accent4],
];
ans.forEach(([q, a, e, c], i) => {
  const y = 1.4 + i * 1.12;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 12.3, h: 0.98, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.08 });
  txt(s, q, { x: 0.7, y, w: 2.3, h: 0.98, fontSize: 16, bold: true, color: C.text2, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.0, y: y + 0.24, w: 1.6, h: 0.5, fill: { color: c }, line: { type: "none" }, rectRadius: 0.1 });
  txt(s, a, { x: 3.0, y: y + 0.24, w: 1.6, h: 0.5, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  txt(s, e, { x: 4.85, y, w: 7.8, h: 0.98, fontSize: 13.5, valign: "middle" });
});
takeaway(s, "실패 원인: ① 단일 batch 측정 잡음 ② 패턴으로 나뉜 커뮤니티에 수준으로 배정 ③ 한 장 선정의 불안정 ④ 효과 여지 자체가 작음(±1–2%, 천장)", 6.0);

s = content("단계별로 남은 성과",
  "부정적 결론이지만 각 단계가 남긴 것은 다음 연구에서 그대로 쓸 수 있습니다.");
const wins = [
  ["재현 가능한 파이프라인", "비트 단위 재현, 버전별 run 기록, LFS 아카이브, 사후 선정과 개입 시점 분리 (a-1)"],
  ["구조의 존재", "두 종류의 null 검정으로 그래디언트 공동변동 구조가 우연 이상임을 보임 (a-2, a-3)"],
  ["평가 틀", "무작위 분할·seed·batch·데이터 역할 분리 → 거짓 양성(seed 42의 95%)과 잘못된 귀인(튜닝 효과)을 실제로 걸러냄 (b, d)"],
  ["측정 지침", "단일 30장 대신 평균 그래디언트를 쓰면 네트워크 일치도 2–3배 (c, d)"],
  ["다음 단서", "층(그래디언트 크기 수준)이 유효한 분리 기준이고 네트워크는 그 위에 정보를 더하지 않음. 현재 엣지는 크기 수준을 보지 않음 (d, e)"],
  ["원인 특정", "lr은 그래프가 구별하는 성질(공동변동)로 정해야 한다는 설계 교훈 (b-1)"],
];
wins.forEach(([h, b], i) => {
  const col = i % 3, row = Math.floor(i / 3);
  card(s, 0.5 + col * 4.15, 1.4 + row * 2.4, 3.95, 2.2, h, b);
});

s = content("제안: P1은 완료, 다음은 엣지에 크기 수준을 넣을지",
  "P1은 실행했고 결과는 e 슬라이드입니다(백분위 0.51). 다음 후보는 P2인데, 커뮤니티가 층을 다시 찾아낼 위험이 있어 결정이 필요합니다. P4는 사용자 결정 #7(네트워크 지표만)과 충돌하므로 결정이 필요합니다.");
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.4, w: 5.6, h: 4.5, fill: { color: C.text2 }, line: { type: "none" }, rectRadius: 0.08 });
txt(s, "P1 (완료) 층 + 네트워크 세분", { x: 0.75, y: 1.6, w: 5.1, h: 0.5, fontSize: 18, bold: true, color: C.background1 });
txt(s, [
  { text: "각 층 안을 v3 커뮤니티로 나눠 튜닝하고, 층 + 같은 크기 무작위 세분과 비교", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "확인: 네트워크가 층 이상의 정보를 주는가", options: { breakLine: true } },
  { text: "위험: 그룹 수 증가 → 튜닝 과적합. 무작위 세분 대조가 필수", options: { breakLine: true } },
  { text: "결과(e): 백분위 0.51, 층 3그룹 0.985 vs 층×네트워크 0.986 → 층 위 추가 정보 없음" },
], { x: 0.75, y: 2.2, w: 5.1, h: 3.5, fontSize: 14, color: C.background1 });
const props = [["P2", "엣지 점수에 크기 수준(평균 log‖g‖) 포함", "결정 필요"], ["P3", "기준 '한 장' 선정 없애기 (직전 스냅샷, 여러 분할 집계)", "제안"], ["P4", "커뮤니티 단위 온라인 lr 적응 (커뮤니티별 Adam-HD)", "결정 필요"], ["P5", "측정 표본 확대·5묶음 강건성", "보류(합의)"], ["P6", "천장 효과 완화: 더 어려운 과제·큰 모델", "제안"], ["P7", "미결: 엣지 > vs ≥, J 문턱, L=50, 그래디언트 보관", "결정 필요"], ["P8", "모듈러리티 Q 계산 스크립트 (analysis/modularity_check.py)", "완료"]];
props.forEach(([k, b, st], i) => {
  const y = 1.4 + i * 0.66;
  chip(s, 6.4, y + 0.12, k, C.accent1);
  txt(s, b, { x: 7.3, y, w: 4.1, h: 0.65, fontSize: 13, valign: "middle" });
  txt(s, st, { x: 11.4, y, w: 1.4, h: 0.65, fontSize: 12, bold: true, color: st === "결정 필요" ? C.accent4 : (st === "완료" ? C.accent5 : C.accent3), valign: "middle", align: "right" });
});

s = content("근거 지도: 결론마다 그림·코드·값",
  "모든 그림, 코드, 값 파일은 저장소 sua6920/network-science, 브랜치 claude/project-thread-i0nl3h와 PR 2에 있습니다. R1–R8은 기존 CSV·로그·그래프만 읽어 그린 요약 그림이고, N1–N3은 보관된 그래디언트로 당시 로직을 재현해 ForceAtlas2로 그린 네트워크입니다. v1 그림은 git에 없어서 결론에 쓰지 않았습니다.");
const rows = [
  ["결론", "그림", "코드", "값"],
  ["C1–C2 지속 구조, core 유지", "fig1–3, fig5, N1", "run_metric_check.py, select_core.py", "run_metric_check_v2seed42.log"],
  ["C3 엣지 → 다음 구간 h 공동변동", "fig4", "hypergrad_edge_compare.py", "hypergrad_edge_compare_*.log"],
  ["C4–C5 v2 이득 재현 안 됨, 천장", "R2, R1", "compare.py, summarize.py", "summary.csv, accuracy_by_step.csv"],
  ["C6 수준 특징 차이 없음", "R3", "q_reliability.py, community_feature_reliability.py", "q_reliability_v2.log, *_K25/K100.log"],
  ["C7 수렴속도도 우연", "R4", "convergence_speed.py", "logs_convergence_speed.txt"],
  ["C8–C9 batch 잡음, 평균 효과", "R5, N2, N3", "batch_robustness.py, v3_set_agreement.py", "batch_robustness.log, v3_set_agreement.log"],
  ["C10 튜닝 network ≈ random", "R6", "tune.py, summarize_v3_tune.py", "v3_tune_summary.csv, v3_tune_by_arm.csv"],
  ["C11 기준 분할 Q (0.43–0.56 출처)", "R7", "modularity_check.py", "modularity_check.csv, .log"],
  ["C12 층 안 세분 ≈ 무작위", "R8", "tune.py (layernet), summarize_v3_layernet.py", "v3_layernet_summary.csv"],
];
s.addTable(rows.map((r, i) => r.map(c => ({ text: c, options: { bold: i === 0, color: i === 0 ? HEX.lt1 : HEX.dk1, fill: { color: i === 0 ? HEX.dk2 : (i % 2 ? HEX.lt2 : HEX.lt1) } } }))),
  { x: 0.5, y: 1.35, w: 12.3, colW: [3.2, 2.5, 3.6, 3.0], fontSize: 11.5, fontFace: "Malgun Gothic", border: { type: "solid", pt: 0.5, color: "D5DCE3" }, rowH: 0.44, valign: "middle" });
txt(s, "R1–R8: make_report_figures.py · N1–N3: make_network_fa2.py · 보고서: docs/research_report.md", { x: 0.5, y: 6.25, w: 12.3, h: 0.4, fontSize: 12, color: C.accent3 });

(async () => {
  await pres.writeFile({ fileName: "/tmp/deck/research_deck.pptx" });
  await applyTheme("/tmp/deck/research_deck.pptx", THEME);
  console.log("written");
})();
