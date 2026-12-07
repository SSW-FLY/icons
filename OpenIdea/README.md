# OpenIdea 图标重设计

日期：2026-12-07
最终方案：**方案 1 · oi 字母标**（浅色版）

![最终图标](icons/png/openidea-1-oi.png)

---

## 1. 背景

OpenIdea 原来的图标不好看，需要重新设计一个更耐看、更有辨识度的 App 图标。

## 2. 设计过程

### 第一轮（已否决）

先从名字本身出发（Open = 开放，Idea = 灵感），做了三个方案：

| 方案 | 思路 | 配色 |
|---|---|---|
| A · 开口灯泡 | 灯泡外圈留缺口，一颗星从缺口飞出 | 深靛蓝底 + 琥珀黄 |
| B · O + 火花 | 字母 O 顶部张开，开口处一颗星 | 浅紫底 + 靛蓝 + 橙 |
| C · 代码灯泡 | 实心灯泡里刻 `</>` | 黑底 + 琥珀黄 |

结论：三个都不满意。灯泡、星星这些意象太常见，配色偏花哨，不够克制。

### 参考图

随后提供了参考图 [reference/reference-D_mono.png](reference/reference-D_mono.png)：

![参考图](reference/reference-D_mono.png)

从参考图里提炼的风格要点：

- **底板**：macOS 标准圆角方形，浅灰自上而下的轻微渐变，带柔和投影。
- **字形**：深藏青色、粗笔画、纯几何的小写字母（圆环 + 切口），没有任何装饰。
- **点缀**：唯一的彩色元素是一个橙色圆角小矩形，像终端里的光标块，起到「点睛」作用。
- **整体气质**：克制、现代、开发者工具感，靠留白和一处橙色制造记忆点。

### 第二轮

沿用参考图的配色和造型语言，重新做了四个方案：

![第二轮方案对比](icons/preview.png)

| 方案 | 思路 |
|---|---|
| **1 · oi 字母标** ✅ | OpenIdea 的首字母 o + i；i 的点换成橙色光标块，橙色块同时象征「想法被点亮」 |
| 2 · 开口 O | 粗 O 在右上角断开，橙色方块从缺口「飞出」，表达开放的想法 |
| 3 · 几何灯泡 | 圆环 + 两条底座横条组成灯泡，橙色块在中心当灯丝 |
| 4 · oi 深色版 | 方案 1 的深色底版本，适合深色 Dock |

### 最终选择：方案 1

选择理由：

- 和参考图的「字母 + 橙色光标块」语言最一致，风格统一。
- 首字母直接对应产品名，辨识度高。
- 橙色块一物两用：既是 i 的点，又是「灵感 / 光标」的隐喻。
- 结构最简单，缩小到 16px 仍可辨认。

## 3. 设计规格

画布 1024 × 1024，遵循 macOS 图标网格。

### 配色

| 用途 | 色值 |
|---|---|
| 底板渐变（上） | `#F9FAFB` |
| 底板渐变（下） | `#E2E5EB` |
| 字形（深藏青） | `#131A2A` |
| 点缀（橙） | `#FF6B35` |
| 投影 | `#0B1020`，不透明度 22%，向下 14px，模糊 18 |
| 底板描边 | `#0B1020`，不透明度 6% |

深色版：底板渐变 `#232C40` → `#121826`，字形改为 `#F3F4F6`，橙色不变。

### 几何

| 元素 | 参数 |
|---|---|
| 底板 | x/y 100，边长 824，圆角 185 |
| o | 圆心 (455, 560)，中线半径 83，笔画 70（外径 118 / 内径 48） |
| i 竖笔 | x 615，y 442，宽 72，高 236（与 o 等高） |
| i 的点（橙块） | x 609，y 346，宽 84，高 56，圆角 12 |

字形整体在底板中居中，笔画粗细与参考图一致。

## 4. 文件清单

```
OpenIdea-icon/
├── README.md                     本文档
├── reference/
│   └── reference-D_mono.png      参考图
└── icons/
    ├── OpenIdea.icns             macOS 图标（16–1024，10 个尺寸）
    ├── OpenIdea.ico              Windows 图标（16–256，7 个尺寸）
    ├── OpenIdea.iconset/         icns 的各尺寸 PNG 源
    ├── openidea-1-oi.svg         ✅ 最终方案矢量源文件
    ├── openidea-2-open-o.svg     备选
    ├── openidea-3-bulb.svg       备选
    ├── openidea-4-oi-dark.svg    深色版
    ├── png/                      四个方案的 1024px PNG
    └── preview.png               第二轮方案对比图
```

## 5. 使用方法

### 替换 Mac 上的应用图标

1. 在 Finder 中选中 OpenIdea，按 `⌘I` 打开简介。
2. 把 `icons/OpenIdea.icns` 拖到简介窗口左上角的小图标上。
3. 如果 Dock 没更新，在终端执行 `killall Dock`。

注意：应用升级后可能会恢复原图标，需要重新替换。

### 修改后重新导出

改 `icons/openidea-1-oi.svg` 后，在 `icons/` 目录下执行：

```bash
qlmanage -t -s 1024 -o png openidea-1-oi.svg && mv png/openidea-1-oi.svg.png png/openidea-1-oi.png
```

```bash
S=OpenIdea.iconset; for s in 16 32 128 256 512; do sips -z $s $s png/openidea-1-oi.png --out $S/icon_${s}x${s}.png; d=$((s*2)); sips -z $d $d png/openidea-1-oi.png --out $S/icon_${s}x${s}@2x.png; done; iconutil -c icns $S -o OpenIdea.icns
```
