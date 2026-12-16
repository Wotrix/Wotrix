// 对齐 TongZip 电光紫罗兰色系的亮/暗双主题 Tokens

export const FONT_SANS =
  "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif";

export const FONT_DISPLAY =
  "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif";

export const FONT_MONO =
  "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', Menlo, monospace";

export const THEMES = {
  dark: {
    mode: "dark",
    canvas: "#0d1117",
    surface: "#12101d",
    surfaceHover: "#181428",
    border: "#282240",
    textPrimary: "#f5f3ff",
    textSecondary: "#9f96bf",
    textMuted: "#6c638c",
    // 纯粹紫色动态波浪 Banner（对齐 TongZip 蓝紫色相）
    bannerA: "#4520b8",
    bannerB: "#5d35e6",
    bannerC: "#6d3df0",
    bannerText: "#ffffff",
    waveBack: "rgba(196, 181, 253, 0.22)",
    waveMid: "rgba(139, 92, 246, 0.36)",
    waveFront: "#0d1117",
    accent: "#a78bfa",
    // 紫色贡献热力图 5 档色阶
    heat: ["#181426", "#311f6b", "#522ec4", "#7c52f5", "#c4b5fd"],
  },
  light: {
    mode: "light",
    canvas: "#ffffff",
    surface: "#faf8ff",
    surfaceHover: "#f4f0ff",
    border: "#e4dcf8",
    textPrimary: "#1d1433",
    textSecondary: "#615482",
    textMuted: "#8d81ad",
    bannerA: "#5028d1",
    bannerB: "#633ae8",
    bannerC: "#7c4dff",
    bannerText: "#ffffff",
    waveBack: "rgba(237, 233, 254, 0.34)",
    waveMid: "rgba(221, 214, 254, 0.52)",
    waveFront: "#ffffff",
    accent: "#633ae8",
    heat: ["#f3effc", "#ddd6fe", "#a78bfa", "#6d3df0", "#4520b8"],
  },
};

export function escXml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}
