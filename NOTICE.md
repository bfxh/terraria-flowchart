# 素材版权与仓库可见性

## 为什么这个仓库默认是私有的

2026 年 8 月，灾厄（Calamity）开发组宣布终止全部开发，同时说明**现有版本仍可下载游玩，但不允许第三方分流、复刻、二次上传衍生版本**；部分美术与配乐作者还申请撤回自己的原创素材。

本仓库 `terraria-rogue-build/assets/` 下的图标与横幅图，是**从本机 Steam 创意工坊订阅的 `.tmod` 包里解出来的游戏素材**（`icon.png`、`icon_workshop.rawimg`、`Items/**.rawimg`）。把这类素材推到一个公开仓库，有被认定为二次分发的风险。因此：

- 仓库创建为 **private**；
- 仓库**不含任何 Mod 本体、源码、音乐、可执行文件**，只含个人攻略快照与从本机资源解出的贴图；
- 本仓库与 Calamity 开发组、Fargo's Mods、Re-Logic 均无关联，也未获任何授权。

## 素材归属

| 素材 | 来源 | 权利归属 |
| --- | --- | --- |
| `assets/icons/*.png` | 34 个 `.tmod` 内嵌 `icon.png` / `icon_workshop.rawimg` | 各 Mod 作者 |
| `assets/items/*.png` | 各 `.tmod` 内嵌 `Items/**.rawimg` | 各 Mod 作者 |
| `assets/rogue-stat-table.jpg` | 用户提供的截图 | 用户提供，仅存档 |
| 原版物品贴图 | **未包含** | Re-Logic；贴图在 `Terraria/Content/Images/Item_*.xnb`，不在 `.tmod` 里 |

解包脚本（`tools/tmod_reader.py`、`extract_mod_icons.py`、`extract_item_icons.py`）与网页模板、结构化数据是本项目自己编写的内容，用于个人攻略存档；不对上述游戏素材主张任何权利，也不授予第三方再分发这些素材的许可。

## 如果要公开这个仓库

`gh repo edit <owner>/<repo> --visibility public` 之前**必须**：

1. 从版本库移除 `terraria-rogue-build/assets/icons/`、`assets/items/` 与 `assets/rogue-stat-table.jpg`，并加进 `.gitignore`；
2. 保留 `tools/` 下的脚本，让别人从**自己订阅的** `.tmod` 本地重建图标；
3. 说明公开版网页无图标是设计如此，不要用网图补齐（见 `skills/terraria-flowchart/SKILL.md` 的硬性规范）。

仓库里的 `index.html` 已把图标数据内联，移除图片目录后仍能打开，只是物品位置显示虚线空位 + 「未定位」徽章。

## 免责

本仓库是个人游戏笔记，不提供游戏内 DPS 实测保证，不构成对任何 Mod 版本、配方或平衡性的官方说明。所有 Mod 名称、版本号、物品译名以游戏内实际显示为准。
