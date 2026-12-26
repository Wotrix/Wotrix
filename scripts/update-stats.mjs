import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { THEMES, FONT_MONO, escXml } from "./theme.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ASSETS_DIR = path.resolve(__dirname, "..", "assets");
const USERNAME = process.env.GITHUB_USERNAME || "3-threes";
const TOKEN = process.env.GITHUB_TOKEN || process.env.GH_TOKEN || "";
const WEEK_COUNT = 42;
const ROWS = 7;

async function fetchViaGraphQL(username, token) {
  const query = `
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionLevel
              }
            }
          }
        }
      }
    }
  `;

  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      "User-Agent": "3threes-Profile-Stats",
    },
    body: JSON.stringify({ query, variables: { login: username } }),
  });

  if (!res.ok) throw new Error(`GraphQL HTTP ${res.status}`);
  const json = await res.json();
  if (json.errors) throw new Error(json.errors.map((e) => e.message).join("; "));

  const cal = json.data.user.contributionsCollection.contributionCalendar;
  const levelMap = {
    NONE: 0,
    FIRST_QUARTILE: 1,
    SECOND_QUARTILE: 2,
    THIRD_QUARTILE: 3,
    FOURTH_QUARTILE: 4,
  };

  const weeks = (cal.weeks || []).slice(-WEEK_COUNT).map((w) =>
    w.contributionDays.map((d) => ({
      date: d.date,
      level: levelMap[d.contributionLevel] ?? 0,
    }))
  );

  return {
    totalContributions: cal.totalContributions || 0,
    weeks,
  };
}

async function fetchViaPublicContributions(username) {
  const res = await fetch(`https://github.com/users/${username}/contributions`, {
    headers: { "User-Agent": "Mozilla/5.0" },
  });
  if (!res.ok) throw new Error(`Contributions HTTP ${res.status}`);
  const html = await res.text();

  const totalMatch = html.match(/([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year/i);
  const totalContributions = totalMatch
    ? parseInt(totalMatch[1].replace(/,/g, ""), 10)
    : 0;

  const dayRegex = /data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"/g;
  const days = [];
  let m;
  while ((m = dayRegex.exec(html)) !== null) {
    days.push({ date: m[1], level: parseInt(m[2], 10) });
  }
  days.sort((a, b) => a.date.localeCompare(b.date));

  const recent = days.slice(-(WEEK_COUNT * 7));
  const weeks = [];
  for (let i = 0; i < recent.length; i += 7) {
    weeks.push(recent.slice(i, i + 7));
  }

  return { totalContributions, weeks };
}

function buildFallbackData() {
  const weeks = Array.from({ length: WEEK_COUNT }, () =>
    Array.from({ length: ROWS }, () => ({ date: "", level: 0 }))
  );
  return { totalContributions: 0, weeks };
}

// 规划贪吃蛇路线：从左到右逐个吃掉所有有贡献的紫色格子，最后平滑回到起点形成循环
function planSnakePath(weeks) {
  const cols = weeks.length;
  const targets = new Map();
  for (let x = 0; x < cols; x++) {
    for (let y = 0; y < weeks[x].length; y++) {
      if ((weeks[x][y]?.level || 0) > 0) {
        targets.set(`${x},${y}`, { x, y });
      }
    }
  }

  const path = [{ x: 0, y: 3 }];
  const eatenStep = new Map();

  function stepToward(tx, ty) {
    let cur = path[path.length - 1];
    while (cur.x !== tx || cur.y !== ty) {
      let nx = cur.x;
      let ny = cur.y;
      // 优先保持顺畅方向（先沿水平或垂直接近，减少锯齿抖动）
      if (Math.abs(tx - cur.x) >= Math.abs(ty - cur.y)) {
        nx += tx > cur.x ? 1 : -1;
      } else {
        ny += ty > cur.y ? 1 : -1;
      }
      cur = { x: nx, y: ny };
      path.push(cur);
      const key = `${nx},${ny}`;
      if (targets.has(key) && !eatenStep.has(key)) {
        eatenStep.set(key, path.length - 1);
        targets.delete(key);
      }
    }
  }

  // 检查起点本身是否有贡献
  if (targets.has("0,3")) {
    eatenStep.set("0,3", 0);
    targets.delete("0,3");
  }

  // 贪心选最近的活跃紫格（略偏从左往右扫荡，视觉最优雅）
  while (targets.size > 0) {
    const cur = path[path.length - 1];
    let best = null;
    let bestScore = Infinity;
    for (const pt of targets.values()) {
      const dist = Math.abs(pt.x - cur.x) + Math.abs(pt.y - cur.y);
      const leftBias = pt.x * 0.12;
      const score = dist + leftBias;
      if (score < bestScore) {
        bestScore = score;
        best = pt;
      }
    }
    stepToward(best.x, best.y);
  }

  // 若暂无任何贡献格子，给一条优雅的巡游路线
  if (path.length < 12) {
    stepToward(cols - 1, 3);
  }

  // 吃完后沿底边平滑巡游一圈回到起点，确保无缝闭环
  const last = path[path.length - 1];
  if (last.x < cols - 1) stepToward(cols - 1, Math.min(ROWS - 1, last.y + 1));
  stepToward(cols - 1, ROWS - 1);
  stepToward(0, ROWS - 1);
  stepToward(0, 3);

  return { path, eatenStep };
}

// 压缩关键帧：只保留拐点与起止点，大幅减小 SVG 体积同时保持 100% 精准直线匀速运动！
function buildSegmentKeyframes(path, segOffset, startX, startY, pitch, totalSteps) {
  const pts = [];
  for (let i = 0; i < totalSteps; i++) {
    const idx = (i - segOffset + totalSteps) % totalSteps;
    pts.push(path[idx]);
  }
  // 加上末尾闭环点
  pts.push(pts[0]);

  const keyframes = [];
  for (let i = 0; i < pts.length; i++) {
    const isEnd = i === 0 || i === pts.length - 1;
    let isCorner = isEnd;
    if (!isEnd) {
      const prev = pts[i - 1];
      const cur = pts[i];
      const next = pts[i + 1];
      const dx1 = cur.x - prev.x;
      const dy1 = cur.y - prev.y;
      const dx2 = next.x - cur.x;
      const dy2 = next.y - cur.y;
      if (dx1 !== dx2 || dy1 !== dy2) isCorner = true;
    }
    if (isCorner) {
      const pct = ((i / totalSteps) * 100).toFixed(3);
      const px = startX + pts[i].x * pitch;
      const py = startY + pts[i].y * pitch;
      keyframes.push(`${pct}% { transform: translate(${px}px, ${py}px); }`);
    }
  }
  return keyframes.join(" ");
}

function renderStatsSvg(t, data) {
  const w = 880;
  const h = 186;
  const weeks = data.weeks.slice(-WEEK_COUNT);
  const cell = 14;
  const gap = 5;
  const pitch = cell + gap;
  const gridW = weeks.length * pitch - gap;
  const startX = Math.round((w - gridW) / 2);
  const startY = 22;

  const { path: snakePath, eatenStep } = planSnakePath(weeks);
  const totalSteps = snakePath.length;
  const durationSec = Math.max(12, Math.min(24, totalSteps * 0.095)).toFixed(1);

  const cellStyles = [];
  const heatCells = [];
  let eatIdx = 0;

  weeks.forEach((week, wi) => {
    week.forEach((day, di) => {
      const cx = startX + wi * pitch;
      const cy = startY + di * pitch;
      const level = Math.max(0, Math.min(4, day.level || 0));
      const key = `${wi},${di}`;
      const step = eatenStep.get(key);

      if (step !== undefined && level > 0) {
        const cls = `e_${eatIdx++}`;
        const tEat = ((step / totalSteps) * 100).toFixed(2);
        const tBefore = Math.max(0, Number(tEat) - 0.45).toFixed(2);
        const origColor = t.heat[level];
        const emptyColor = t.heat[0];
        cellStyles.push(
          `@keyframes k_${cls} { 0%, ${tBefore}% { fill: ${origColor}; } ${tEat}%, 95.5% { fill: ${emptyColor}; } 99%, 100% { fill: ${origColor}; } }`,
          `.${cls} { animation: k_${cls} ${durationSec}s linear infinite; }`
        );
        heatCells.push(
          `<rect class="${cls}" x="${cx}" y="${cy}" width="${cell}" height="${cell}" rx="3.4" fill="${origColor}"/>`
        );
      } else {
        heatCells.push(
          `<rect x="${cx}" y="${cy}" width="${cell}" height="${cell}" rx="3.4" fill="${t.heat[level]}"/>`
        );
      }
    });
  });

  // 6 节紫色发光贪吃蛇（头部略大带亮白小眼，尾部渐细渐柔）
  const snakePalette =
    t.mode === "dark"
      ? ["#f0abfc", "#d946ef", "#a855f7", "#8b5cf6", "#7c3aed", "#6d28d9"]
      : ["#9333ea", "#7c3aed", "#6d28d9", "#8b5cf6", "#a78bfa", "#c4b5fd"];

  const segSizes = [14.6, 13.4, 12.2, 11.0, 9.6, 8.2];
  const snakeStyles = [];
  const snakeElements = [];

  // 倒序渲染，确保蛇头压在最上层
  for (let s = segSizes.length - 1; s >= 0; s--) {
    const kf = buildSegmentKeyframes(snakePath, s, startX, startY, pitch, totalSteps);
    snakeStyles.push(`@keyframes snk_${s} { ${kf} }`);
    snakeStyles.push(`.snk_${s} { animation: snk_${s} ${durationSec}s linear infinite; }`);

    const sz = segSizes[s];
    const inset = ((cell - sz) / 2).toFixed(2);
    const rx = (sz * 0.34).toFixed(2);

    if (s === 0) {
      // 蛇头 + 两颗灵动小眼睛
      snakeElements.push(
        `<g class="snk_0">
          <rect x="${inset}" y="${inset}" width="${sz}" height="${sz}" rx="${rx}" fill="${snakePalette[0]}"/>
          <circle cx="5.2" cy="5.2" r="1.35" fill="#ffffff"/>
          <circle cx="9.2" cy="5.2" r="1.35" fill="#ffffff"/>
          <circle cx="5.4" cy="5.2" r="0.6" fill="#2e1065"/>
          <circle cx="9.4" cy="5.2" r="0.6" fill="#2e1065"/>
        </g>`
      );
    } else {
      snakeElements.push(
        `<g class="snk_${s}">
          <rect x="${inset}" y="${inset}" width="${sz}" height="${sz}" rx="${rx}" fill="${snakePalette[s]}" opacity="${(1 - s * 0.08).toFixed(2)}"/>
        </g>`
      );
    }
  }

  const heatLegend = t.heat
    .map(
      (color, idx) =>
        `<rect x="${idx * 15}" y="0" width="11" height="11" rx="2.8" fill="${color}"/>`
    )
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" role="img" aria-label="3.threes Purple Snake Contributions">
  <style>
    ${cellStyles.join("\n    ")}
    ${snakeStyles.join("\n    ")}
  </style>

  <rect x="0.5" y="0.5" width="${w - 1}" height="${h - 1}" rx="14" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>

  <!-- 真实贡献热力图（逐格被紫色小蛇吃掉） -->
  ${heatCells.join("\n  ")}

  <!-- 紫色贪吃蛇 -->
  ${snakeElements.join("\n  ")}

  <!-- 极简统计与紫色阶 -->
  <text x="${startX}" y="${h - 16}" font-family="${FONT_MONO}" font-size="11.5" font-weight="600" fill="${t.accent}">${escXml(String(data.totalContributions))}</text>
  <g transform="translate(${startX + gridW - 71}, ${h - 25})">
    ${heatLegend}
  </g>
</svg>`;
}

// 根据最近 3 天真实提交活跃度自动切换敲代码猫 / 趴键盘打盹猫
function syncCatMoodInReadme(weeks) {
  const flatDays = weeks.flat().filter((d) => d && d.date);
  if (!flatDays.length) return;
  const lastThree = flatDays.slice(-3);
  const isCoding = lastThree.some((d) => (d.level || 0) > 0);
  const targetGif = isCoding ? "./assets/coding-cat.gif" : "./assets/sleeping-cat.gif";
  const targetAlt = isCoding ? "coding cat" : "sleeping cat";

  const readmePath = path.resolve(__dirname, "..", "README.md");
  if (!fs.existsSync(readmePath)) return;
  const raw = fs.readFileSync(readmePath, "utf8");
  const updated = raw.replace(
    /(<!-- CAT_MOOD_START -->)<img src="[^"]+" alt="[^"]+" height="102" \/>(<!-- CAT_MOOD_END -->)/,
    `$1<img src="${targetGif}" alt="${targetAlt}" height="102" />$2`
  );
  if (updated !== raw) {
    fs.writeFileSync(readmePath, updated, "utf8");
  }
  console.log(`Cat mood synced: ${isCoding ? "coding (active in last 3 days)" : "sleeping (resting)"}`);
}

async function main() {
  fs.mkdirSync(ASSETS_DIR, { recursive: true });
  let data;

  if (TOKEN) {
    try {
      data = await fetchViaGraphQL(USERNAME, TOKEN);
      console.log(`Fetched stats via GitHub GraphQL API for ${USERNAME}.`);
    } catch (err) {
      console.warn("GraphQL fetch failed, falling back:", err.message);
    }
  }

  if (!data) {
    try {
      data = await fetchViaPublicContributions(USERNAME);
      console.log(
        `Fetched public contributions for ${USERNAME} (${data.totalContributions} in last year).`
      );
    } catch (err) {
      console.warn("Public contributions fetch failed, using fallback:", err.message);
      data = buildFallbackData();
    }
  }

  for (const mode of ["dark", "light"]) {
    const svg = renderStatsSvg(THEMES[mode], data);
    fs.writeFileSync(path.join(ASSETS_DIR, `stats-${mode}.svg`), svg, "utf8");
  }

  syncCatMoodInReadme(data.weeks);
  console.log("Purple snake contribution heatmaps generated.");
}

main();
