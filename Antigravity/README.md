# Antigravity 图标重设计

日期：2026-12-07
最终方案：**方案 7 · Bell（白底版）**

![最终图标](icons/round2/antigravity-7-bell-light.png)

---

## 1. 背景

Google Antigravity（本机装的是 2.38.0）的默认图标是一个彩虹渐变的「A」形拱门，没有底板。放在 Dock 里，它和其他圆角方形图标不统一，渐变色也偏花哨。这次参照 [OpenCode](../OpenCode/README.md) 和 [OpenIdea](../OpenIdea/README.md) 重新设计。

## 2. 设计过程

所有对比图都是同样的排法：上排放在浅色背景上，下排放在深色背景上，最下面一行缩到 Dock 大小。

### 第一轮（已否决）

完全沿用前两个图标的设计语言：浅灰底板、深藏青几何字形，加一个橙色小块。题眼是名字里的「反重力」，所以让橙色小块飘起来。

![第一轮方案对比](icons/preview.png)

| 方案 | 思路 |
|---|---|
| 1 · Lift | 去掉横杠的「A」（Λ），横杠变成橙色块，飘到顶点上方 |
| 2 · Arch | 等宽笔画的 ∩ 拱门，呼应原图标的轮廓，橙色块悬浮在拱门里 |
| 3 · ag | 小写 `ag` 字母标，和 `oc`、`oi` 成套，橙色光标块飘到字母顶部的高度 |
| 4 · Lift Dark | 方案 1 的深色版 |

结论：四个都不好看，全部否决。

### 第二轮

不再局限于「字母 + 橙色块」，换了四个完全不同的方向。后三个改用深色底板加渐变，颜色更鲜艳：

![第二轮方案对比](icons/round2/preview.png)

| 方案 | 思路 |
|---|---|
| 5 · Levitate | 一个立方体悬在半空，下面隔开一段是它的影子。顶面橙色，侧面深藏青，浅色底板 |
| 6 · Field | 引力场的网格本来应该往下陷，这里反过来往上鼓起。七条曲线从后往前由淡变亮，顶上飘着一颗橙色小球 |
| **7 · Bell** ✅ | 保留原图标「A」形拱门的轮廓，改成粗细均匀的笔画，从底部的青色经紫色渐变到顶部的橙色，顶点上方飘着一颗橙色小球 |
| 8 · Orbit | 紫蓝色星球套着倾斜的橙色光环，旁边一颗小卫星 |

对比图最右边一列是后来加的方案 7 白底版。

选定 7 的原因：

- 保留了原图标的轮廓，换上新图标后不会认不出来。
- 颜色比原来的彩虹色更统一，缩到 Dock 大小仍然清楚。
- 顶上那颗小球就是「反重力」：它离开了拱门，飘在半空。

### 定稿：改成白底

方案 7 原来是深色底板，最终改成白底，和 OpenCode、OpenIdea 放在 Dock 里更像一套。为了适应浅色底板做了两处调整：

- 渐变底部的青色加深一些（`#2DD4FF` → `#1EA7F2`），否则在浅灰底上发虚。
- 深色版拱门四周的紫色辉光，在白底上会显得脏，改成向下偏移的淡紫色投影。

## 3. 设计规格（方案 7 白底版）

画布 1024 × 1024，遵循 macOS 图标网格。

### 配色

| 用途 | 色值 |
|---|---|
| 底板渐变（上） | `#F9FAFB` |
| 底板渐变（下） | `#E2E5EB` |
| 拱门渐变（底 → 中 → 顶） | `#1EA7F2` → `#7255F5`（55% 处）→ `#FF6B35`，从 y 780 到 y 270 |
| 拱门投影 | `#5B3FD9`，不透明度 28%，向下 18px，模糊 26 |
| 小球 | `#FFC07A` → `#FF6B35`，从上到下渐变 |
| 小球辉光 | `#FF6B35`，不透明度 35%，模糊 22 |
| 底板投影 | `#0B1020`，不透明度 22%，向下 14px，模糊 18 |
| 底板描边 | `#0B1020`，不透明度 6% |

深色版：底板渐变 `#1E2638` → `#0C1019`，拱门渐变底部 `#2DD4FF`、中间 `#7C5CFF`，拱门四周是紫色辉光（`#7C5CFF`，不透明度 45%，模糊 40，不偏移），小球辉光不透明度 60%。

### 几何

| 元素 | 参数 |
|---|---|
| 底板 | x/y 100，边长 824，圆角 185 |
| 拱门中线 | 高斯曲线 y = 724 − 400 · e^(−(x−512)² / (2 · 102²))，x 从 300 到 724 |
| 拱门笔画 | 宽 104，圆头 |
| 小球 | 圆心 (512, 204)，半径 34 |

精确数值以 `render_round2.py` 为准。

## 4. 文件清单

```
Antigravity/
├── README.md                          本文档
├── render.py                          第一轮绘制脚本（SVG / PNG / 对比图）
├── render_round2.py                   第二轮绘制脚本，也负责导出最终图标
└── icons/
    ├── Antigravity.icns               ✅ macOS 图标（16–1024，10 个尺寸）
    ├── Antigravity.ico                ✅ Windows 图标（16–256，7 个尺寸）
    ├── Antigravity.iconset/           icns 的各尺寸 PNG 源
    ├── antigravity-final.svg          ✅ 最终方案矢量源文件
    ├── round2/
    │   ├── antigravity-7-bell-light.png   ✅ 最终方案 1024px
    │   ├── antigravity-5…8-*.png          第二轮其他方案
    │   └── preview.png                    第二轮对比图
    ├── antigravity-1…4-*.svg          第一轮方案
    ├── png/                           第一轮方案的 1024px PNG
    └── preview.png                    第一轮对比图
```

所有 PNG、`.icns`、`.ico` 的圆角外面都是透明的。

## 5. 使用方法

### 替换 Antigravity 的图标

1. 在 Finder 中选中 Antigravity，按 `⌘I` 打开简介。
2. 把 `icons/Antigravity.icns` 拖到简介窗口左上角的小图标上。
3. 如果 Dock 没更新，退出 Antigravity 再打开，或在终端执行 `killall Dock`。

想改回默认图标：在简介里点中左上角的图标，按 Delete。

也可以用 OpenCode 那边的脚本设置（效果相同）：

```bash
swiftc ../OpenCode/scripts/seticon.swift -o /tmp/seticon && /tmp/seticon /Applications/Antigravity.app icons/Antigravity.icns
```

注意：

- 这是 Finder 的「自定义图标」，不会改动 App 里签过名的文件。不要直接覆盖 `Antigravity.app/Contents/Resources/icon.icns`，会破坏代码签名。
- Antigravity 会自动更新，更新后图标大概率会变回默认的，到时重新设置一次。

### 修改后重新导出

`render_round2.py` 先画出第二轮的全部方案和对比图，再把 `FINAL` 指定的方案导出成 `antigravity-final.svg`、`Antigravity.iconset`、`Antigravity.icns` 和 `Antigravity.ico`。改颜色或尺寸只需要改这个脚本，SVG 会一起重新生成。在 `Antigravity/` 目录下执行：

```bash
python3 render_round2.py
```

需要 Pillow 和 macOS 自带的 `sips`、`iconutil`。`render.py` 只重画第一轮的方案，不会动导出的图标。

不要用 `qlmanage` 把 SVG 转成 PNG，原因见 [OpenIdea v1.1](../OpenIdea/README.md#v11--修复外圈白底)。

## 6. 修改记录

| 日期 | 内容 |
|---|---|
| 2026-12-07 | 第一轮：设计方案 1–4，全部否决 |
| 2026-12-07 | 第二轮：换了四个新方向（方案 5–8），选定方案 7 |
| 2026-12-07 | 方案 7 改成白底定稿，导出 SVG、`.icns`、`.ico` |
