# OpenCode 图标重设计

日期：2026-12-02
最终方案：**D · Mono（oc 字母标）**

![最终图标](icons/png/D_mono.png)

---

## 1. 背景

用的是 OpenCode 桌面端（先是开发者预览版 OpenCode (Rune)，后来换成了 Homebrew 装的普通版）。它的默认图标是 macOS 图标设计模板的网格线加一个方框，看起来像没做完的占位图，所以重新设计一个。

## 2. 设计过程

### 第一轮：四个方向

![第一轮方案对比](preview/preview.png)

上排是浅色背景，下排是深色背景，最下面一行是缩到 Dock 大小的效果。

| 方案 | 思路 | 配色 |
|---|---|---|
| A · Prompt | 命令行提示符 `>_`，带柔和光晕 | 深石板蓝渐变底 + 薄荷绿 |
| B · Rune | 古日耳曼符文 ᚱ（Raido，对应字母 R），呼应 Rune 这个名字 | 紫色渐变底 + 白色 |
| C · Open | 开口的方框 + 右上角一个光标块，表达「Open」 | 品牌橙渐变底 + 白色 |
| **D · Mono** ✅ | 小写 `oc` 字母标，右下角一个橙色光标块 | 浅灰底 + 深藏青 + 橙 |

四个图标都是用 Python 脚本从零画的，没有用素材或 AI 生图。A 的 `>_` 是终端类 App 的通用符号，辨识度最低；B 的 ᚱ 是公共领域字符；C 和 D 是自己组合的几何形状。

### 第二轮：A 的配色 + B 的造型

觉得 A 的配色好看、B 的符文造型好看，于是把两者组合，做了三个变体：

![第二轮方案对比](preview/preview_e.png)

| 方案 | 区别 |
|---|---|
| E1 · Mint glow | 纯薄荷绿符文，带光晕，最醒目 |
| E2 · Gradient | 符文从薄荷绿渐变到青蓝，更有层次 |
| E3 · Flat | 没有光晕，最干净，但在深色背景上稍显平 |

当时的推荐是 E2：深底加薄荷绿更像开发者工具，在 Dock 里和终端、编辑器放在一起也协调，符文 R 比 `>_` 有辨识度。

### 最终选择：D

看完 E 系列后，还是选了 D。

D 的特点：
- 浅色底板，在 Dock 里和其他深色开发工具区分明显。
- `oc` 直接对应 OpenCode，粗几何字形，没有多余装饰。
- 唯一的彩色元素是右下角的橙色光标块，像终端里闪烁的光标，是整个图标的记忆点。

> 后来设计 [OpenIdea 图标](../OpenIdea/README.md) 时，D 就是参考图，那边沿用了同样的配色和「字母 + 橙色光标块」的造型语言。

## 3. 设计规格（D · Mono）

画布 1024 × 1024，遵循 macOS 图标网格。

### 配色

| 用途 | 色值 |
|---|---|
| 底板渐变（上） | `#FFFFFF` |
| 底板渐变（下） | `#DCE0E7` |
| 字形（深藏青） | `#111827` |
| 光标块（橙） | `#FF6A34` |
| 投影 | 黑色，不透明度 38%，向下 10px，模糊 14 |
| 顶部高光 | 白色，从顶部往下 420px 渐隐 |
| 底板内描边 | 白色，3px |

### 几何

| 元素 | 参数 |
|---|---|
| 底板 | x/y 100，边长 824，圆角 186 |
| o | 圆心 (402, 512)，外半径 118，笔画 70 |
| c | 圆心 (650, 512)，外半径 118，笔画 70，从 48° 画到 312°（右侧开口） |
| 光标块 | x 746–806，y 600–640，圆角 10 |

## 4. 文件清单

```
OpenCode/
├── README.md                    本文档
├── icons/
│   ├── D_mono.icns              ✅ macOS 图标（16–1024，10 个尺寸）
│   ├── D.iconset/               icns 的各尺寸 PNG 源
│   └── png/
│       ├── D_mono.png           ✅ 最终方案 1024px
│       ├── A_prompt.png         第一轮备选
│       ├── B_rune.png
│       ├── C_open.png
│       ├── E1_rune_mint.png     第二轮备选
│       ├── E2_rune_gradient.png
│       └── E3_rune_flat.png
├── preview/
│   ├── preview.png              第一轮对比图（A–D）
│   └── preview_e.png            第二轮对比图（E1–E3）
└── scripts/
    ├── make_icons.py            绘制所有方案的脚本
    └── seticon.swift            用脚本给 App 设置自定义图标
```

所有 PNG 和 icns 的圆角外面都是透明的。

## 5. 使用方法

### 替换 OpenCode 的图标

1. 在 Finder 中选中 OpenCode，按 `⌘I` 打开简介。
2. 把 `icons/D_mono.icns`（或 `icons/png/D_mono.png`）拖到简介窗口左上角的小图标上。
3. 如果 Dock 没更新，退出 OpenCode 再打开。

想改回默认图标：在简介里点中左上角的图标，按 Delete。

用脚本设置（效果相同）：

```bash
swiftc scripts/seticon.swift -o /tmp/seticon && /tmp/seticon /Applications/OpenCode.app icons/D_mono.icns
```

不传图标路径就是还原默认图标。

### 注意事项

- 这种方式是 Finder 的「自定义图标」，不改动 App 里签过名的文件，代码签名仍然有效。
- **App 更新后图标大概率会变回默认的**，因为更新通常会替换整个 `.app`。普通版 OpenCode 会自动更新，到时重新拖一次就行。
- 不要直接覆盖 `OpenCode.app/Contents/Resources/icon.icns`，会破坏代码签名。
- 自己另外装的 App 可能受 macOS「App 管理」保护，脚本改不了，这时只能在简介窗口里手动拖或粘贴。

### 重新生成

`make_icons.py` 会把图片输出到脚本所在的目录（`scripts/`）。需要 Pillow。

```bash
python3 scripts/make_icons.py
```

生成 A–D 四个方案和 `preview.png`。

```bash
python3 scripts/make_icons.py e
```

生成 E1–E3 三个方案和 `preview_e.png`。

## 6. 修改记录

| 日期 | 内容 |
|---|---|
| 2026-12-02 | 设计 A–D 四个方案，再组合出 E1–E3，最终选定 D，导出 `.icns` |
| 2026-12-02 | OpenCode (Rune) 受 macOS「App 管理」保护，脚本无法设置图标，改为在简介窗口里手动粘贴 `D_mono.png` |
| 2026-12-02 | 卸载 Rune，用 Homebrew 装普通版 OpenCode，用 `seticon.swift` 直接设置成 D 图标，设置后代码签名仍有效 |
| 2026-12-07 | 把设计思路和全部产物整理进本仓库 |
