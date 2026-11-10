> **先为灾厄（Calamity）开发组哭一次。** 2026 年 8 月，这个做了整整十年、把《泰拉瑞亚》扩成另一款游戏、Steam 创意工坊订阅近千万的 Mod 宣布**终止全部开发**：剩下的成员精力耗尽陆续离开，美术与配乐作者申请撤回自己的原创素材，重制工作量已无人承担，仓库控制权与交接也卡住；官方同时说明「现有版本仍可正常下载游玩，但不允许第三方分流、复刻、二次上传衍生版本」。所以这个仓库里**没有灾厄本体、也不公开二次分发它的贴图**——它只是一份对照某个冻结版本写下来的流程图存档，外加一组让你从自己本机 `.tmod` 重新解出图标的脚本。十年青春落幕，唯一的好处大概是：攻略终于不用再追着版本跑了。

# 泰拉瑞亚流程图 · Terraria Flowchart

按阶段拆开《泰拉瑞亚》的**套装 / 武器 / 饰品 / 词缀 / 药水 / 打法**，做成可离线打开的流程图网页。内容**分「Mod 线」与「原版线」两条，互不混用**；每个条目都标来源 Mod 与精确版本，图标全部取自游戏内真实资源，不用网图、不拿相似物品硬凑。

| 项 | 值 |
| --- | --- |
| 游戏 | Terraria **1.4.4.9** |
| 平台 | tModLoader **2026.09.3.1**（stable，build 4f072c7a） |
| 职业 / 流派 | 盗贼 Rogue · **普攻贼 / 潜伏贼** |
| 已启用 Mod | **34 个**（全部带版本号，见下表） |
| 真实物品图标 | **247 张**（从本机 `.tmod` 的 `*.rawimg` 解包） |
| Mod 图标 / 工坊图 | 34 / 24 张 |
| 配装阶段 | **18**（肉前 6 / 肉后 5 / 月后 5 / 终局 2）× 2 流派 = 36 套 |
| 装备图鉴 | 121 件（法狗 36 + 扩展 88 − 3 重复），121/121 带真实贴图 |
| 网页 | 单文件、离线、无 CDN、无构建依赖 |
| 仓库可见性 | **私有**（原因见 [NOTICE.md](NOTICE.md)） |
| 快照日期 | **2026-11-10** |

---

## 一、两条线：Mod 线 / 原版线

| 线 | 范围 | 状态 | 入口 |
| --- | --- | --- | --- |
| **Mod 线** | 以灾厄 2.2.4 为基准，34 个已启用 Mod 全程参与；含法狗联动 DLC、灾劫、灾熵、虚荣的盗贼装备 | ✅ 已实现（本页全部内容） | [`terraria-rogue-build/index.html`](terraria-rogue-build/index.html) |
| **原版线** | 只按 Terraria 1.4.4.9 本体进度，不含任何 Mod 装备；沿用同一套阶段卡片布局 | 📋 规划中 | [`vanilla/README.md`](vanilla/README.md) |

**约定**：两条线各有自己的阶段表、图标来源与版本锁，不共用数据、不互相借用装备名。灾熵是独立进度线，它的「前期/中期/后期/终局」是灾熵自身档位，不挂靠灾厄 Boss 顺序。

网页目前包含 10 章：启用 Mod 与版本 → 属性加成对照 → 核心规则 → 18 阶段双流派配装 → 扩展装备图鉴 → **Mod 出处索引** → 联动怎么吃 → 词缀速查 → 数据来源 → **辅助 Mod 与高伤害 Bug**。

### 交互

按时期筛选、只看普攻 / 只看潜伏、搜任意装备名（含法狗饰品与扩展装备）、勾选阶段完成度、一键复制整套清单（含「法狗饰品」「扩展装备」两行）、来源徽章开关、图鉴按 Mod / 流派 / 关键词三重筛选。

---

## 二、快速开始

**直接用**：双击 [`terraria-rogue-build/index.html`](terraria-rogue-build/index.html)。所有图片在同级 `assets/`，`file://` 下可正常打开，不需要起服务器、不需要联网。

**改内容 / 换版本**：仓库里的脚本按下面顺序跑（需要本机装了对应 Mod 与 Python + Pillow）：

```bash
python tools/bootstrap.py              # 扫描本机，生成 _tmod_paths.json（含绝对路径，已 gitignore）
python tools/extract_mod_icons.py      # 34 个 Mod 图标 + 工坊横幅图
python tools/extract_item_icons.py     # 扫描全部 .tmod：物品贴图、中文名映射、名称索引
python tools/build_expansion.py        # 灾熵 / 灾劫 / 虚荣等扩展装备数据与阶段建议
python tools/refresh_docs.py           # 用本机版本刷新本文件的版本表与 Bug 文档
python tools/build_page.py             # 由 index_base.html + 数据重建 index.html
```

脚本不写死任何机器路径：Mods 目录从用户目录推导，Steam 创意工坊目录跨盘符探测。若你的库在别处，用环境变量 `TML_WORKSHOP`（指到 `steamapps/workshop/content/1281930`）或 `TML_MODS_DIR`（指到 `tModLoader/Mods`）覆盖。需要 Python 3 + Pillow。

`tools/index_base.html` 是未改动的基础模板，`index.html` 是生成物，改内容请改模板或数据后重建。带 `_` 前缀的 `tools/` 文件是本机缓存，除三个正式输入（`_item_labels.txt` / `_item_map.json` / `_missing.json`）外都不进版本库。

### 目录

```
terraria-flowchart/
├── README.md                      本文件
├── NOTICE.md                      素材版权与仓库可见性说明
├── terraria-rogue-build/          【Mod 线】离线网页成品
│   ├── index.html
│   └── assets/                    icons/ items/ 原截图
├── vanilla/                       【原版线】规划与约定（待实现）
├── tools/                         解包 / 数据 / 文档 / 建页脚本
│   ├── index_base.html            基础模板
│   ├── fargo_kit.json             法狗饰品与每阶段搭配
│   ├── expansion_kit.json         扩展 Mod 装备数据 + 34 Mod 版本元信息
│   ├── aux_bugs.json              辅助 Mod 分组 + 高伤害 Bug 登记（版本锁定）
│   ├── bootstrap.py               扫描本机生成 _tmod_paths.json
│   ├── tmod_paths.py              本机路径探测（跨盘符 / 环境变量）
│   ├── refresh_docs.py            用本机数据刷新 README 版本表与 Bug 文档
│   └── *.py
├── skills/terraria-flowchart/     后续 Skill 化草案（尚未安装）
│   └── SKILL.md
└── docs/
    └── aux-mods-and-bugs.md       辅助 Mod / Bug 完整登记表与复现规范
```

---

## 三、版本环境（全部版本号）

| 组件 | 版本 / 值 | 来源 |
| --- | --- | --- |
| Terraria | `1.4.4.9` | 本机客户端 |
| tModLoader | `2026.09.3.1` stable，`4f072c7a2aaad0c35ef7455f5195c526f2a9066a` | `tModLoader-Logs/client.log` |
| 启用清单 | `Documents/My Games/Terraria/tModLoader/Mods/enabled.json` | 34 项 |
| 汉化基准 | CalamityCN `4.0.3.8` / FargoChinese `335.1707.7` | 游戏内显示名以这两个为准 |
| 核心基准 | CalamityMod `2.2.4` + FargowiltasSouls `1.7.3.9` + FargowiltasCrossmod `1.2.0.28` | 所有配装的基准线 |
| 本快照 | `2026-11-10` | 与 `aux_bugs.json` 的 `env.generated` 一致 |

### 34 个已启用 Mod · 完整版本表

> 下表由 `tools/refresh_docs.py` 从 `expansion_kit.json`（读自本机 `.tmod` 文件头）自动生成，与网页 01 章、06 章出处索引同源。手工改这里会在下次刷新时被覆盖。

<!-- AUTO:VERSION_TABLE -->
| # | 内部名（内部 ID） | 中文名 | 版本 | 类别 | 对盗贼流程的作用 |
| --- | --- | --- | --- | --- | --- |
| 1 | `CalamityMod` | 灾厄 | **`2.2.4`** | 核心内容 | 盗贼职业本体：全部套装、武器、饰品、潜行机制与 Boss 流程 |
| 2 | `Fargowiltas` | 法狗本体 | **`3.3.6.7`** | 核心内容 | Boss 召唤物、突变体商店、永恒模式开关；不直接提供盗贼装备 |
| 3 | `FargowiltasCrossmod` | 法狗×灾厄 联动 DLC | **`1.2.0.28`** | 核心内容 | 盗贼专属附魔、亡命之徒精粹、流浪者之魂等 36 件图鉴主体 |
| 4 | `FargowiltasSouls` | 法狗·魂 | **`1.7.3.9`** | 核心内容 | 之魂 / 附魔体系，多件之魂在联动下整合灾厄饰品 |
| 5 | `CalamityEntropyLegacy` | 灾厄·熵（灾熵） | **`3.39`** | 扩展内容 | 31 把盗贼武器、卡组 / 卡牌、潜行饰品、护甲词缀与独立进度线 |
| 6 | `CatalystMod` | 灾劫 | **`1.1.8`** | 扩展内容 | 末世星史莱姆（月总前限时）、异宇星凝盗贼套、辉恒星锭、凝旋星刃 |
| 7 | `CalamityModMusic` | 灾厄配乐 | **`2.0.5`** | 音画 | 灾厄原声音乐盒，不提供装备 |
| 8 | `CalValEX` | 灾厄虚荣 | **`11.4.2`** | 外观 | 宠物 / 坐骑 / 时装 / 家具为主，几乎不提供战斗配装 |
| 9 | `ColoredFargoRelics` | 彩色圣物 | **`0.21`** | 外观 | 法狗圣物换色，纯外观 |
| 10 | `CalamityCN` | 灾厄汉化 | **`4.0.3.8`** | 汉化 | 灾厄及附属的简体中文本地化，本页中文装备名以此为准 |
| 11 | `FargoChinese` | 法狗汉化 | **`335.1707.7`** | 汉化 | 法狗系列简体中文；联动 DLC 暂无中文，按内部名对齐 |
| 12 | `InnoVault` | InnoVault 库 | **`1.9.102`** | 前置库 | 灾熵 UI / 物品框架依赖 |
| 13 | `Luminance` | Luminance 库 | **`1.0.14`** | 前置库 | 灾厄/灾熵共用的渲染与工具库 |
| 14 | `ParticleLibrary` | ParticleLibrary | **`1.1.5.2`** | 前置库 | 粒子效果前置库 |
| 15 | `SerousCommonLib` | SerousCommonLib | **`1.0.5.1`** | 前置库 | 通用前置库 |
| 16 | `SilkyUIFramework` | SilkyUIFramework | **`0.2.27.3091`** | 前置库 | 灾熵界面框架前置 |
| 17 | `StructureHelper` | StructureHelper | **`3.0.1`** | 前置库 | 模组结构生成前置 |
| 18 | `AlchemistNPCLite` | 炼金术士 NPC | **`1.9.8`** | 辅助 | 药剂商店，省去刷药水材料 |
| 19 | `AutoReroll` | 自动重铸 | **`2024.8.31`** | 辅助 | 自动刷词缀，配「幸运 / 寂静」前缀时省时间 |
| 20 | `AutoTrash` | 自动丢弃 | **`0.6.1.3`** | 辅助 | 自动清理垃圾物品 |
| 21 | `BAM` | BAM | **`1.3.1`** | 辅助 | Boss / 增益辅助工具 |
| 22 | `BossChecklist` | Boss 清单 | **`2.2.4`** | 辅助 | Boss 进度与掉落查询，灾劫限时 Boss 靠它对齐 |
| 23 | `BossesAsNPCs` | Boss 变 NPC | **`0.2.15`** | 辅助 | Boss 战后入住卖战利品，省重复刷材料时间 |
| 24 | `Census` | Census | **`0.5.2.6`** | 辅助 | NPC 入住条件查询 |
| 25 | `DPSExtreme` | DPS 计 | **`0.5`** | 辅助 | 普攻流 / 潜伏流实测 DPS 对比 |
| 26 | `ImproveGame` | 游戏优化 | **`1.8.2`** | 辅助 | 批量功能与体验优化 |
| 27 | `LansUnlimitedBuffSlots` | 无限 Buff 栏 | **`2023.8.1.1`** | 辅助 | 解除 Buff 栏位限制，多 mod 药剂流必备 |
| 28 | `MagicStorage` | 魔法存储 | **`0.7.0.11`** | 辅助 | 集中仓库与合成台，跨 mod 材料管理 |
| 29 | `MaxStackExtra` | 最大堆叠 | **`1.4.0.3`** | 辅助 | 提高物品堆叠上限 |
| 30 | `miningcracks_take_on_luiafk` | LuiAFK 附属 | **`1.2.5`** | 辅助 | AFK / 农场类物品，与盗贼配装无关 |
| 31 | `RecipeBrowser` | 配方浏览器 | **`0.9.9`** | 辅助 | 查合成链——本页所有「以游戏内配方为准」都靠它核对 |
| 32 | `SharedMap` | 共享地图 | **`0.1.4.3`** | 辅助 | 联机地图共享 |
| 33 | `ShorterRespawn` | 缩短复活 | **`1.0.1`** | 辅助 | 减少 Boss 练习等待 |
| 34 | `TeamSpectate` | 队伍观战 | **`4.0`** | 辅助 | 联机观战 |

> 合计 **34** 个 Mod · 游戏 **Terraria 1.4.4.9** · 平台 **tModLoader 2026.09.3.1** · 快照 **2026-11-10**。
<!-- /AUTO:VERSION_TABLE -->

版本号必须锁死的原因：联动 DLC 的饰品效果、灾熵卡牌、前置库接口都随版本变；「伤害突然不对」时第一步就是核对版本，第二步才是核对装备。

---

## 四、辅助 Mod 与「伤害特别高」的 Bug（每条都锁版本）

辅助 Mod **不等于**「不影响数值」：改词缀、改使用时间、解除 buff 栏上限的几件会直接抬高伤害基线，再叠上本体或联动的旧 bug，输出能离谱到不像同一个职业。网页第 10 章与 [`docs/aux-mods-and-bugs.md`](docs/aux-mods-and-bugs.md) 有完整表格，这里只放摘要。

| 编号 | 现象 | 锁定版本 | 状态 | 本机 2.2.4 |
| --- | --- | --- | --- | --- |
| B-01 | 无限潜伏（每击都是潜伏攻击） | 灾厄 **1.5.003** | 已修复 | 不适用 |
| B-02 | 副手右键无限潜伏（**辅助 Mod 引入**） | 灾厄 1.5.x + 双持武器 Mod | 旧版 | 未装该 Mod，不可复现 |
| B-03 | 二联潜伏（usetime 17 倍数 + 攻速 -15%） | 灾厄 **2.0.2.001** 起；本机 AutoReroll `2024.8.31` / ImproveGame `1.8.2` / 法狗 DLC `1.2.0.28` | 现存，未实测 | 组件齐备，待 DPSExtreme `0.5` 实测 |
| B-04 | 永恒模式地牢守卫破不了防（**反向**伤害变 0） | 灾厄 1.4/1.5 时代 + 法狗旧版（2022-06） | 旧版负向冲突 | 无复现报告 |
| B-05 | 魂石后期流数值溢出 / Boss 锁血 | **未标版本**（社区文章，无可复现步骤） | 未验证 · 可信度低 | 明确不采信，不进配装 |
| B-06 | 无限 Buff 栏 + 药剂师全增益常驻 | LansUnlimitedBuffSlots `2023.8.1.1` / AlchemistNPCLite `1.9.8` / MaxStackExtra `1.4.0.3` | 现存 · 机制叠加非 bug | 生效 |

会改数值的辅助 Mod：`AutoReroll 2024.8.31`、`ImproveGame 1.8.2`、`LansUnlimitedBuffSlots 2023.8.1.1`、`AlchemistNPCLite 1.9.8`、`MaxStackExtra 1.4.0.3`、`LUIAFK 1.2.5`。只观测不改数值：`DPSExtreme 0.5`、`BossChecklist 2.2.4`、`RecipeBrowser 0.9.9`、`BAM 1.3.1`、`Census 0.5.2.6`。

**登记任何新 bug 必须写**：触发步骤、涉及 Mod 精确版本、状态（现存 / 已修复 / 未验证）、可信度、本机是否复现。没标版本号的一律不进任何阶段配装。

---

## 五、后续：Skill 化（可搭配其它 Skill 做视频 / 网页）

计划把这套流程沉淀成一个 Skill：`terraria-flowchart`。给定「游戏 + 版本 + 职业 + 已启用 Mod 清单」，产出分阶段流程图 / 配装网页，并可与其它 Skill 串成一条内容生产线。草案见 [`skills/terraria-flowchart/SKILL.md`](skills/terraria-flowchart/SKILL.md)（**当前是草案，尚未安装**）。

### 硬性规范（用户明确要求，写进 Skill 的不可协商项）

1. **游戏内内容必须有游戏内的图标 / 图片**：套装、武器、饰品、材料、Boss 每个条目都要有真实贴图，来源只能是本机资源（tModLoader `.tmod` 里的 `*.rawimg` / `icon.png`、Terraria 的 `Content/Images/Item_*.xnb`、本地化 `.hjson`）。
2. **禁止网图、禁止拿相似物品硬凑**：解不出来的条目显示虚线空位 + 灰色「未定位」徽章，并在页面列出缺口清单，不许伪装成有图。
3. **每个条目必须标来源 Mod + 版本**：小图标徽章 + 悬停显示全名 / 版本 / 物品内部名。
4. **版本号写进产物**：游戏本体版本、平台版本、每个 Mod 版本、生成日期、Bug 影响版本，一个都不能少。
5. **Mod 线 / 原版线分开**：数据、阶段划分、图标来源各管各的，不混用。
6. **Bug / 机制利用必须带版本、状态、可信度**，未实测的要明说。

### 可组合的 Skill（做视频、做网页、做其它载体）

| 组合对象 | 怎么用 | 产出 |
| --- | --- | --- |
| 网页生成 / 本项目 `build_page.py` | 直接复用单页 HTML 模板与卡片布局 | 离线可打开的流程图网页（**当前已实现**） |
| 视频生成（VideoGen / 图生视频） | 每阶段一张配装卡 + 真实物品图标做转场素材，Boss 名做字幕 | 18 阶段流程解说视频、职业对比短片 |
| 图表 / 可视化（show_widget、Chart.js） | 阶段时间轴、双流派 DPS 对比、属性权重图 | 内联图、可交互对比图 |
| 文档（Word / 腾讯文档） | 把 36 套清单导出成册 | 可打印配装手册、分享版文档 |
| 表格（Excel / SheetAgent） | 版本矩阵、装备清单、bug 登记表 | 可筛选的版本对照表 |
| 资料库 / 知识库 | 沉淀多版本快照 | 按版本可检索的攻略库 |

Skill 之间的接口约定：统一输出 `flowchart.json`（阶段 + 条目 + 图标路径 + 来源 Mod + 版本），网页 / 视频 / 图表 / 文档都从这一份数据渲染，避免同一件装备在不同载体里名字和版本对不上。

---

## 六、Roadmap

- [x] Mod 线：34 Mod 版本表、18 阶段双流派、121 件扩展装备图鉴、247 张真实贴图、来源徽章
- [x] 辅助 Mod 分组与版本锁定的高伤害 Bug 登记表
- [x] 版本环境写入网页与 README，文档可自动刷新
- [ ] **原版线**：Terraria 1.4.4.9 本体阶段表（`vanilla/`）
- [ ] `terraria-flowchart` Skill 正式化并对外安装
- [ ] 视频 / 图表 / 文档三条渲染通道（共用 `flowchart.json`）
- [ ] 游戏内 DPS 实测回填 B-03 等条目（DPSExtreme `0.5`）

---

## 七、诚实标注

- 流程骨架来自社区攻略（泰拉酒馆、B 站肉前/月后、逗游全流程、灾厄中文维基、Fargo's Mods Wiki），中文名以本机 CalamityCN `4.0.3.8` / FargoChinese `335.1707.7` 为准。
- **未做游戏内 DPS 实测**，未逐一核对 2.2.4 全部合成配方；配方请用游戏内 RecipeBrowser `0.9.9`，Boss 顺序用 BossChecklist `2.2.4`。
- 数值校准例子：本机联动 DLC `1.2.0.28` 的本地化文件写的是流浪者之魂 `22% / 20% / 10%`，旧 Wiki 的 `30% / 15% / 15%` 已按本机文件为准。
- 灾熵 3.39 的「盔甲锻造站」已废除，改用词条物品给护甲加词缀；灾劫里只有 2 把真 Rogue 武器，其余标 Typeless 不进配装。
- B-05 这类没给版本号的社区文章一律标「未验证 / 低可信」，不作为配装依据。

---

## 八、版权与可见性

见 [NOTICE.md](NOTICE.md)。简要说：仓库默认**私有**；`assets/` 下的图标是从本机订阅的 Mod 包解出的游戏素材，版权归各 Mod 作者 / Re-Logic；本仓库不分发 Mod 本体，也不授权把这些素材公开再分发。若要公开仓库，请先移除 `assets/`，改用 `tools/` 脚本让每个人从自己的 `.tmod` 本地重建。
