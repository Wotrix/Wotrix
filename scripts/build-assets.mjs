import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { THEMES, FONT_SANS, FONT_DISPLAY, FONT_MONO, escXml } from "./theme.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ASSETS_DIR = path.resolve(__dirname, "..", "assets");

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

// 真实高级代码语料库（C++17 / TypeScript / PyTorch / Rust / GLSL，每次生成随机洗牌）
const CODE_SNIPPETS = [
  [
    { t: "pub fn ", k: "kw" },
    { t: "rerank_lattice", k: "fn" },
    { t: "<const ", k: "op" },
    { t: "K", k: "num" },
    { t: ": usize>(beam: &[", k: "op" },
    { t: "Candidate", k: "ty" },
    { t: "]) -> ", k: "op" },
    { t: "SmallVec", k: "ty" },
    { t: "<[Score; K]>", k: "op" },
  ],
  [
    { t: "pub fn ", k: "kw" },
    { t: "mixAudio", k: "fn" },
    { t: "(comptime ", k: "kw" },
    { t: "T", k: "ty" },
    { t: ": type, out: []T, gain: ", k: "op" },
    { t: "f32", k: "ty" },
    { t: ") void { @setFloatMode(.optimized); }", k: "op" },
  ],
  [
    { t: "template", k: "kw" },
    { t: "<typename ", k: "op" },
    { t: "ScoreFn", k: "ty" },
    { t: "> ", k: "op" },
    { t: "constexpr auto ", k: "kw" },
    { t: "viterbi_decode", k: "fn" },
    { t: "(std::span<const ", k: "op" },
    { t: "Node", k: "ty" },
    { t: "> lattice) noexcept", k: "op" },
  ],
  [
    { t: "const ", k: "kw" },
    { t: "reconcile", k: "fn" },
    { t: " = <", k: "op" },
    { t: "T ", k: "ty" },
    { t: "extends ", k: "kw" },
    { t: "ArchiveEntry", k: "ty" },
    { t: ">(stream: ", k: "op" },
    { t: "ReadableStream", k: "ty" },
    { t: "<T>): ", k: "op" },
    { t: "Promise", k: "ty" },
    { t: "<void> => {", k: "op" },
  ],
  [
    { t: "auto ", k: "kw" },
    { t: "[best, cost] = ", k: "op" },
    { t: "std::ranges::min_element", k: "fn" },
    { t: "(candidates, {}, &", k: "op" },
    { t: "Hypothesis", k: "ty" },
    { t: "::log_prob);", k: "op" },
  ],
  [
    { t: "quantized = ", k: "op" },
    { t: "torch.ao.quantization.quantize_dynamic", k: "fn" },
    { t: "(model, {nn.", k: "op" },
    { t: "Linear", k: "ty" },
    { t: "}, dtype=torch.", k: "op" },
    { t: "qint8", k: "num" },
    { t: ")", k: "op" },
  ],
  [
    { t: "vec3 ", k: "ty" },
    { t: "aurora = ", k: "op" },
    { t: "mix", k: "fn" },
    { t: "(vec3(", k: "op" },
    { t: "0.27, 0.13, 0.72", k: "num" },
    { t: "), vec3(", k: "op" },
    { t: "0.49, 0.32, 0.96", k: "num" },
    { t: "), ", k: "op" },
    { t: "smoothstep", k: "fn" },
    { t: "(0.0, 1.0, uv.y));", k: "op" },
  ],
  [
    { t: "export type ", k: "kw" },
    { t: "DeepReadonly", k: "ty" },
    { t: "<T> = { readonly [K in keyof T]: T[K] extends object ? ", k: "op" },
    { t: "DeepReadonly", k: "ty" },
    { t: "<T[K]> : T[K] };", k: "op" },
  ],
  [
    { t: "inline void ", k: "kw" },
    { t: "simd_dot_i8", k: "fn" },
    { t: "(const int8_t* __restrict a, const int8_t* __restrict b, ", k: "op" },
    { t: "size_t ", k: "ty" },
    { t: "n) {", k: "op" },
  ],
  [
    { t: "async function* ", k: "kw" },
    { t: "walkArchive", k: "fn" },
    { t: "(fd: ", k: "op" },
    { t: "FileHandle", k: "ty" },
    { t: ", offset = ", k: "op" },
    { t: "0n", k: "num" },
    { t: "): ", k: "op" },
    { t: "AsyncGenerator", k: "ty" },
    { t: "<Entry>", k: "op" },
  ],
  [
    { t: "with ", k: "kw" },
    { t: "torch.inference_mode", k: "fn" },
    { t: "(): logits = ", k: "op" },
    { t: "reranker", k: "fn" },
    { t: "(input_ids, mask).", k: "op" },
    { t: "softmax", k: "fn" },
    { t: "(dim=", k: "op" },
    { t: "-1", k: "num" },
    { t: ")", k: "op" },
  ],
  [
    { t: "pub fn ", k: "kw" },
    { t: "dispatch", k: "fn" },
    { t: "<F: FnOnce() + Send + 'static>(pool: &", k: "op" },
    { t: "WorkStealingQueue", k: "ty" },
    { t: ", task: F) -> ", k: "op" },
    { t: "JoinHandle", k: "ty" },
  ],
  [
    { t: "std::atomic_ref", k: "ty" },
    { t: "<uint64_t> cursor(ring.head); ", k: "op" },
    { t: "while ", k: "kw" },
    { t: "(!cursor.", k: "op" },
    { t: "compare_exchange_weak", k: "fn" },
    { t: "(exp, next, std::memory_order_acq_rel));", k: "op" },
  ],
  [
    { t: "const ", k: "kw" },
    { t: "pipeline", k: "fn" },
    { t: " = ", k: "op" },
    { t: "compose", k: "fn" },
    { t: "(tokenize, lookupTrie, beamPrune(", k: "op" },
    { t: "k = 8", k: "num" },
    { t: "), neuralRerank);", k: "op" },
  ],
  [
    { t: "using ", k: "kw" },
    { t: "ArenaAllocator", k: "ty" },
    { t: " = std::pmr::monotonic_buffer_resource; ", k: "op" },
    { t: "alignas", k: "kw" },
    { t: "(", k: "op" },
    { t: "64", k: "num" },
    { t: ") std::byte slab[", k: "op" },
    { t: "1 << 20", k: "num" },
    { t: "];", k: "op" },
  ],
  [
    { t: "float ", k: "ty" },
    { t: "sdf = ", k: "op" },
    { t: "length", k: "fn" },
    { t: "(max(abs(p) - b, 0.0)) + min(max(q.x, q.y), ", k: "op" },
    { t: "0.0", k: "num" },
    { t: ") - radius;", k: "op" },
  ],
];

// Fisher-Yates 真随机洗牌（每次生成随机排列）
function shuffle(arr) {
  const copy = arr.slice();
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

const SYNTAX_COLORS = {
  kw: "#f0abfc",  // 关键字：柔品红紫
  fn: "#e9d5ff",  // 函数名：亮薰衣草白
  ty: "#c4b5fd",  // 类型名：柔蓝紫
  num: "#f9a8d4", // 数值常量：粉紫
  op: "#a78bfa",  // 运算符/主体：中浅紫
};

function renderTokensTspan(tokens) {
  return tokens
    .map(
      (tok) =>
        `<tspan fill="${SYNTAX_COLORS[tok.k] || "#c4b5fd"}">${escXml(tok.t)}</tspan>`
    )
    .join("");
}

// 1. 紫色真实高级代码流动 Banner（12 行水平视差无缝流动 + 居中超大 WOTRIX）
function renderHero(t) {
  const w = 880;
  const h = 240;
  const uid = `hero_${t.mode}`;

  const rowCount = 11;
  const rowStep = 20;
  const startY = 22;
  const shuffled = shuffle(CODE_SNIPPETS);

  const rowStyles = [];
  const rowLayers = [];

  for (let r = 0; r < rowCount; r++) {
    const y = startY + r * rowStep;
    const s1 = shuffled[r % shuffled.length];
    const s2 = shuffled[(r + 5) % shuffled.length];
    const s3 = shuffled[(r + 9) % shuffled.length];
    const sep = [{ t: "    //    ", k: "op" }];
    const lineTokens = [...s1, ...sep, ...s2, ...sep, ...s3, ...sep];

    // 估算整段周期宽度（等宽 11px 每字符约 6.6px，用大周期保证绝不重叠）
    const plainLen = lineTokens.reduce((acc, item) => acc + item.t.length, 0);
    const fontSize = r % 3 === 0 ? 11.5 : r % 3 === 1 ? 10.5 : 10;
    const cycleW = Math.ceil(plainLen * fontSize * 0.62) + 40;

    // 上下边缘较亮、中间大字区域稍淡，形成高级景深
    const distFromMid = Math.abs(y - h * 0.48) / (h * 0.5);
    const baseOp = t.mode === "dark" ? 0.24 : 0.26;
    const op = (baseOp + distFromMid * 0.30).toFixed(2);

    // 奇偶行反向缓慢流动，速度略微随机
    const dir = r % 2 === 0 ? -1 : 1;
    const duration = (28 + Math.random() * 18).toFixed(2);
    const delay = (-(Math.random() * Number(duration))).toFixed(2);
    const cls = `code_r${r}`;

    if (dir === -1) {
      rowStyles.push(
        `@keyframes flow_r${r} { from { transform: translateX(0px); } to { transform: translateX(-${cycleW}px); } }`
      );
    } else {
      rowStyles.push(
        `@keyframes flow_r${r} { from { transform: translateX(-${cycleW}px); } to { transform: translateX(0px); } }`
      );
    }
    rowStyles.push(
      `.${cls} { animation: flow_r${r} ${duration}s linear ${delay}s infinite; }`
    );

    const tspanHtml = renderTokensTspan(lineTokens);
    rowLayers.push(
      `<g opacity="${op}" font-family="${FONT_MONO}" font-size="${fontSize}" font-weight="500">
        <g class="${cls}">
          <text x="0" y="${y}" xml:space="preserve">${tspanHtml}</text>
          <text x="${cycleW}" y="${y}" xml:space="preserve">${tspanHtml}</text>
        </g>
      </g>`
    );
  }

  // 底部克制单层波浪收口
  const waveBack =
    "M 0 202 C 220 182, 440 222, 660 200 C 770 190, 825 196, 880 202 C 1100 182, 1320 222, 1540 200 C 1650 190, 1705 196, 1760 202 L 1760 255 L 0 255 Z";
  const waveFront =
    "M 0 218 C 240 202, 490 232, 720 216 C 800 211, 845 214, 880 218 C 1120 202, 1370 232, 1600 216 C 1680 211, 1725 214, 1760 218 L 1760 255 L 0 255 Z";

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" role="img" aria-label="3threes">
  <defs>
    <linearGradient id="${uid}_bg" x1="0" y1="0" x2="${w}" y2="${h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="${t.mode === "dark" ? "#221059" : "#3f19b5"}"/>
      <stop offset="50%" stop-color="${t.bannerB}"/>
      <stop offset="100%" stop-color="${t.mode === "dark" ? "#361687" : "#6b3bf0"}"/>
    </linearGradient>
    <radialGradient id="${uid}_vignette" cx="0.5" cy="0.46" r="0.45">
      <stop offset="0%" stop-color="${t.mode === "dark" ? "#331687" : "#5126d4"}" stop-opacity="0.78"/>
      <stop offset="68%" stop-color="${t.mode === "dark" ? "#331687" : "#5126d4"}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="${t.mode === "dark" ? "#331687" : "#5126d4"}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="${uid}_edgeX" x1="0" y1="0" x2="${w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.15"/>
      <stop offset="10%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="90%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.15"/>
    </linearGradient>
    <mask id="${uid}_codeMask">
      <rect width="${w}" height="${h}" fill="url(#${uid}_edgeX)"/>
    </mask>
    <filter id="${uid}_titleShadow" x="-10%" y="-20%" width="120%" height="150%">
      <feDropShadow dx="0" dy="4" stdDeviation="11" flood-color="#140638" flood-opacity="0.48"/>
    </filter>
    <clipPath id="${uid}_clip">
      <rect x="0" y="0" width="${w}" height="${h}" rx="14"/>
    </clipPath>
  </defs>

  <style>
    @keyframes waveA { from { transform: translateX(0); } to { transform: translateX(-880px); } }
    @keyframes waveB { from { transform: translateX(-880px); } to { transform: translateX(0); } }
    .w-a { animation: waveA 13s linear infinite; }
    .w-b { animation: waveB 8.5s linear infinite; }
    ${rowStyles.join("\n    ")}
  </style>

  <g clip-path="url(#${uid}_clip)">
    <rect width="${w}" height="${h}" fill="url(#${uid}_bg)"/>

    <!-- 真实高级代码流动层 -->
    <g mask="url(#${uid}_codeMask)">
      ${rowLayers.join("\n      ")}
    </g>

    <!-- 中心柔和托底 -->
    <rect width="${w}" height="${h}" fill="url(#${uid}_vignette)"/>

    <!-- 居中超大 3threes -->
    <g filter="url(#${uid}_titleShadow)">
      <text x="440" y="138" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="82" font-weight="900" letter-spacing="4" fill="${t.bannerText}">3threes</text>
    </g>

    <!-- 底部轻柔波浪过渡 -->
    <g class="w-a"><path d="${waveBack}" fill="${t.waveBack}"/></g>
    <g class="w-b"><path d="${waveFront}" fill="${t.waveFront}"/></g>
  </g>
</svg>`;
}

// 2. 极简项目双列对称卡片工厂（432×92，右上角克制呈现语言色点 + 实时最新 Release 版本号）
function renderProjectCard(t, { title, desc, iconDataUri, langColor, badgeText }) {
  const w = 432;
  const h = 92;

  const badgeMarkup = badgeText
    ? `<g transform="translate(${w - 46}, 26)">
        <circle cx="${-(badgeText.length * 6.4 + 8)}" cy="-3.5" r="3" fill="${langColor}"/>
        <text x="0" y="0" text-anchor="end" font-family="${FONT_MONO}" font-size="10.5" font-weight="500" fill="${t.textMuted}">${escXml(badgeText)}</text>
      </g>`
    : "";

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" role="img" aria-label="${escXml(title)}">
  <rect x="0.5" y="0.5" width="${w - 1}" height="${h - 1}" rx="14" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  <image href="${iconDataUri}" x="18" y="20" width="52" height="52" preserveAspectRatio="xMidYMid meet"/>
  <text x="84" y="42" font-family="${FONT_SANS}" font-size="17.5" font-weight="700" letter-spacing="-0.2" fill="${t.textPrimary}">${escXml(title)}</text>
  <text x="84" y="64" font-family="${FONT_SANS}" font-size="12.5" fill="${t.textSecondary}">${escXml(desc)}</text>
  ${badgeMarkup}
  <g transform="translate(${w - 32}, 17)">
    <path d="M 2 10 L 10 2 M 4.5 2 L 10 2 L 10 7.5" stroke="${t.textMuted}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>`;
}

// 3. 极简邮箱联系胶囊（wotrix@foxmail.com）
function renderEmailPill(t) {
  const w = 168;
  const h = 34;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" role="img" aria-label="wotrix@foxmail.com">
  <rect x="0.5" y="0.5" width="${w - 1}" height="${h - 1}" rx="17" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  <g transform="translate(14, 10.5)" stroke="${t.accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    <rect x="0.5" y="0.5" width="14" height="11" rx="2"/>
    <path d="M 1.5 2 L 7.5 6.8 L 13.5 2"/>
  </g>
  <text x="36" y="21" font-family="${FONT_MONO}" font-size="11.5" font-weight="500" fill="${t.textPrimary}">wotrix@foxmail.com</text>
</svg>`;
}

// 3.5 极简 Steam 胶囊（34px 高，与邮箱、Spotify 胶囊同款并排）
function renderSteamPill(t, iconCache) {
  const w = 94;
  const h = 34;
  const steamColor = t.mode === "dark" ? "#66c0f4" : "#1b2838";
  const entry = iconCache.Steam;
  const iconSvg = entry
    ? entry.svg
        .replace(/^[\s\S]*?<svg[^>]*>/i, "")
        .replace(/<\/svg>\s*$/i, "")
        .replace(/currentColor/g, steamColor)
        .trim()
    : "";

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" role="img" aria-label="Steam">
  <rect x="0.5" y="0.5" width="${w - 1}" height="${h - 1}" rx="17" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  <svg x="13" y="9.5" width="15" height="15" viewBox="0 0 24 24">${iconSvg}</svg>
  <text x="35" y="21" font-family="${FONT_SANS}" font-size="12" font-weight="500" fill="${t.textPrimary}">Steam</text>
</svg>`;
}

// 4. 真实官方彩色图标 + 柔和微圆角胶囊技术栈（严格对齐参考图质感，全部取自 Wotrix 真实项目依赖）
function estimatePillWidth(label) {
  let w = 0;
  for (const ch of label) {
    if (/[ijlftI1.]/.test(ch)) w += 4.2;
    else if (/[rm]/.test(ch)) w += ch === "m" ? 10.2 : 5.0;
    else if (/[MW]/.test(ch)) w += 10.6;
    else if (/[A-Z]/.test(ch)) w += 8.2;
    else if (/[a-z0-9]/.test(ch)) w += 6.8;
    else if (/[\s/+]/.test(ch)) w += 5.2;
    else w += 12.2;
  }
  return Math.ceil(w) + 37;
}

function inlineBrandIcon(rawSvg, idx, label, t) {
  // 提取 viewBox 与内部内容，给所有局部 id 加唯一前缀防止冲突
  const vbMatch = rawSvg.match(/viewBox="([^"]+)"/);
  const viewBox = vbMatch ? vbMatch[1] : "0 0 24 24";
  let inner = rawSvg
    .replace(/^[\s\S]*?<svg[^>]*>/i, "")
    .replace(/<\/svg>\s*$/i, "")
    .trim();

  const prefix = `ico${idx}_${t.mode}_`;
  const idSet = new Set();
  inner.replace(/\bid="([^"]+)"/g, (_, id) => {
    idSet.add(id);
    return "";
  });
  for (const id of idSet) {
    const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    inner = inner
      .replace(new RegExp(`\\bid="${escaped}"`, "g"), `id="${prefix}${id}"`)
      .replace(new RegExp(`url\\(#${escaped}\\)`, "g"), `url(#${prefix}${id})`)
      .replace(new RegExp(`href="#${escaped}"`, "g"), `href="#${prefix}${id}"`);
  }

  // 处理 simple-icons 的 currentColor，还原官方真实色
  if (label === "shadcn/ui") {
    const boxBg = t.mode === "dark" ? "#f4f4f5" : "#111827";
    const strokeCol = t.mode === "dark" ? "#111827" : "#ffffff";
    const colored = inner.replace(/currentColor/g, strokeCol);
    return `<g>
      <rect x="0" y="0" width="15" height="15" rx="3.2" fill="${boxBg}"/>
      <svg x="2" y="2" width="11" height="11" viewBox="${viewBox}">${colored}</svg>
    </g>`;
  }

  const monoColors = {
    Rust: t.mode === "dark" ? "#fb923c" : "#c2410c",
    ONNX: t.mode === "dark" ? "#60a5fa" : "#005CED",
    Electron: t.mode === "dark" ? "#7dd3fc" : "#2b6cb0",
    "GitHub Actions": t.mode === "dark" ? "#60a5fa" : "#2088ff",
    "Radix UI": t.mode === "dark" ? "#f4f4f5" : "#18181b",
    Lucide: "#f56565",
  };
  if (monoColors[label]) {
    inner = inner.replace(/currentColor/g, monoColors[label]);
  }

  return `<svg x="0" y="0" width="15" height="15" viewBox="${viewBox}" preserveAspectRatio="xMidYMid meet">${inner}</svg>`;
}

function renderTechStack(t, iconCache) {
  const w = 880;
  const pillH = 28;
  const pillGapX = 8;
  const pillGapY = 9;
  const padX = 24;

  const pillBg = t.mode === "dark" ? "#1a1729" : "#f1f1f5";
  const pillBorder = t.mode === "dark" ? "#2b2542" : "#e5e4ee";
  const pillText = t.mode === "dark" ? "#e5e0f7" : "#3f3f46";
  const headingColor = t.mode === "dark" ? "#d4cdf0" : "#27272a";
  const dotColor = t.mode === "dark" ? "#5b4f82" : "#d4d4d8";

  const sections = [
    {
      title: "使用框架：",
      groups: [
        ["Rust", "TypeScript", "React", "Electron", "Vite", "Flutter", "Dart", "C++", "Python", "PyTorch", "ONNX", "Streamlit"],
        ["Node.js", "CMake", "esbuild", "GitHub Actions"],
      ],
    },
    {
      title: "样式与组件：",
      groups: [["Tailwind CSS", "shadcn/ui", "Radix UI", "Lucide"]],
    },
  ];

  const maxRowRight = w - padX;
  const elements = [];
  let y = 26;
  let iconCounter = 0;

  for (const sec of sections) {
    elements.push(
      `<text x="${padX}" y="${y}" font-family="${FONT_SANS}" font-size="13.5" font-weight="600" fill="${headingColor}">${escXml(sec.title)}</text>`
    );
    y += 16;

    for (const group of sec.groups) {
      const startX = padX + 18;
      // 左侧参考图风格的精致圆点
      elements.push(`<circle cx="${padX + 5}" cy="${y + pillH / 2}" r="2.6" fill="${dotColor}"/>`);

      let x = startX;
      for (const label of group) {
        const pw = estimatePillWidth(label);
        if (x + pw > maxRowRight && x > startX) {
          x = startX;
          y += pillH + pillGapY;
        }
        const entry = iconCache[label];
        const iconMarkup = entry
          ? inlineBrandIcon(entry.svg, iconCounter++, label, t)
          : "";

        elements.push(`<g transform="translate(${x}, ${y})">
          <rect width="${pw}" height="${pillH}" rx="6.5" fill="${pillBg}" stroke="${pillBorder}" stroke-width="1"/>
          <g transform="translate(8.5, 6.5)">${iconMarkup}</g>
          <text x="29" y="18.2" font-family="${FONT_SANS}" font-size="12.5" font-weight="500" fill="${pillText}">${escXml(label)}</text>
        </g>`);

        x += pw + pillGapX;
      }
      y += pillH + 14;
    }
    y += 10;
  }

  const totalH = y + 4;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${totalH}" viewBox="0 0 ${w} ${totalH}" fill="none" role="img" aria-label="3threes 技术栈">
  <rect x="0.5" y="0.5" width="${w - 1}" height="${totalH - 1}" rx="14" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  ${elements.join("\n  ")}
</svg>`;
}

async function fetchLatestReleaseTag(repo) {
  const token = process.env.GITHUB_TOKEN || process.env.GH_TOKEN || "";
  try {
    if (token) {
      const res = await fetch(`https://api.github.com/repos/${repo}/releases/latest`, {
        headers: {
          Authorization: `Bearer ${token}`,
          "User-Agent": "3threes-Profile-Builder",
        },
      });
      if (res.ok) {
        const data = await res.json();
        if (data?.tag_name) return data.tag_name;
      }
      return null;
    }
    // 无 Token 时通过 GitHub 公开 /releases/latest 重定向稳定获取（不消耗 API 额度）
    const res = await fetch(`https://github.com/${repo}/releases/latest`, {
      headers: { "User-Agent": "Mozilla/5.0" },
      redirect: "follow",
    });
    const m = res.url.match(/\/releases\/tag\/([^/?#]+)/);
    return m ? decodeURIComponent(m[1]) : null;
  } catch {
    return null;
  }
}

async function main() {
  ensureDir(ASSETS_DIR);
  const tongzipIconUri = `data:image/png;base64,${fs
    .readFileSync(path.join(ASSETS_DIR, "tongzip-icon-128.png"))
    .toString("base64")}`;
  const tongjiaIconUri = `data:image/png;base64,${fs
    .readFileSync(path.join(ASSETS_DIR, "tongjia-icon-128.png"))
    .toString("base64")}`;
  const iconCache = JSON.parse(
    fs.readFileSync(path.join(__dirname, "icons-cache.json"), "utf8")
  );

  const [tongjiaTag, tongzipTag] = await Promise.all([
    fetchLatestReleaseTag("3-threes/TongjiaIME"),
    fetchLatestReleaseTag("3-threes/Tongzip"),
  ]);
  console.log(`Latest releases -> TongjiaIME: ${tongjiaTag || "(none)"}, TongZip: ${tongzipTag || "(none)"}`);

  for (const mode of ["dark", "light"]) {
    const t = THEMES[mode];
    fs.writeFileSync(path.join(ASSETS_DIR, `hero-${mode}.svg`), renderHero(t), "utf8");
    fs.writeFileSync(
      path.join(ASSETS_DIR, `card-tongjia-${mode}.svg`),
      renderProjectCard(t, {
        title: "桐家输入法",
        desc: "现代开源中文与语音输入法",
        iconDataUri: tongjiaIconUri,
        langColor: mode === "dark" ? "#fb923c" : "#ea580c",
        badgeText: tongjiaTag || "Rust",
      }),
      "utf8"
    );
    fs.writeFileSync(
      path.join(ASSETS_DIR, `card-tongzip-${mode}.svg`),
      renderProjectCard(t, {
        title: "TongZip",
        desc: "Windows 现代压缩包管理器",
        iconDataUri: tongzipIconUri,
        langColor: mode === "dark" ? "#60a5fa" : "#2563eb",
        badgeText: tongzipTag || "TypeScript",
      }),
      "utf8"
    );
    fs.writeFileSync(
      path.join(ASSETS_DIR, `email-${mode}.svg`),
      renderEmailPill(t),
      "utf8"
    );
    fs.writeFileSync(
      path.join(ASSETS_DIR, `steam-${mode}.svg`),
      renderSteamPill(t, iconCache),
      "utf8"
    );
    fs.writeFileSync(
      path.join(ASSETS_DIR, `tech-stack-${mode}.svg`),
      renderTechStack(t, iconCache),
      "utf8"
    );
  }

  console.log("3threes hero, live-version cards, pills, and authentic tech stack generated.");
}

main();
