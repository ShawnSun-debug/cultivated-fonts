# Cultivated Open Fonts

一套可公开、可商用的「Claude 观感」字体，用来替代 CultivatED 站点里仅供自用的 Anthropic 商业字体。

## 组成

| 角色 | 西文骨架 | 中文 | 授权 |
|---|---|---|---|
| 衬线 Serif | Newsreader | Noto Serif SC（思源宋体） | OFL 1.1 |
| 无衬线 Sans | Inter | Noto Sans SC（思源黑体） | OFL 1.1 |
| 等宽 Mono | JetBrains Mono | 回退系统字体 | OFL 1.1 |

做的是**排版参数对齐**：统一竖直度量（ascent 1160 / descent −320）、字重 400/700、按站点用字做子集。
字形轮廓来自上述开源字体，**未复制任何商业字体轮廓**。

## 目录

- `ttf/`：整字字体（含站点用字 + GB2312 一级常用字 3755），可装进设计软件或阅读 App
- `web/`：站点用 woff2 子集，每份 120–160 KB
- `LICENSES/`：OFL 1.1 原文与字体版权归属
- `LICENSE-MIT`：仅覆盖脚本
- `build_open.py`：重新生成脚本（MIT）
- `preview-compare.png`：与商业字体版的对比样张

## 重新生成

```bash
python3 build_open.py
```

脚本会扫描 `site/` 收集用字，生成整字 TTF，再裁出网页子集。

## 用法

网页直接引用 `web/*.woff2`；字重映射：300–599 → 400，600–900 → 700。

```css
@font-face {
  font-family: "Cultivated Serif";
  src: url("web/cultivated-serif-400.woff2") format("woff2");
  font-weight: 300 599;
  font-display: swap;
}
```

## 和商业版的差别

Newsreader 的衬线笔画比 Anthropic Serif 更细、更书卷；Inter 比 Anthropic Sans 更中性。
整体观感接近，但不是同一个字形——这是为了能合法开源必须付出的代价。
