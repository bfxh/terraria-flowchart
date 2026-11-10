"""Generate the expansion-mod rogue kit from the user's own installed .tmod files.

Everything is extracted locally (no web guesses):
  * Chinese DisplayName / Tooltip -> zh-Hans .hjson inside each .tmod
  * item sprite                   -> Items/**/*.rawimg  (tML rawimg -> PNG)
  * mod version                  -> .tmod header

Output: tools/expansion_kit.json  + terraria-rogue-build/assets/items/*.png
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from tmod_reader import TMod, rawimg_to_png  # noqa: E402
from hjson_lite import parse  # noqa: E402

OUT = os.path.join(ROOT, "terraria-rogue-build", "assets", "items")
IDX = json.load(open(os.path.join(HERE, "_name_index.json"), encoding="utf-8"))
PATHS = json.load(open(os.path.join(HERE, "_tmod_paths.json"), encoding="utf-8"))
TEX = IDX["textures"]
ENABLED = json.load(open(r"C:\Users\lbx13\Documents\My Games\Terraria\tModLoader\Mods\enabled.json", encoding="utf-8"))

# ---------------------------------------------------------------- mod metadata
# cn / short / category / what it contributes to a rogue run / accent colour
MOD_INFO = {
    "CalamityMod": ("灾厄", "灾厄", "核心内容", "盗贼职业本体：全部套装、武器、饰品、潜行机制与 Boss 流程", "#c0392b", True),
    "CalamityModMusic": ("灾厄配乐", "配乐", "音画", "灾厄原声音乐盒，不提供装备", "#8e6bb5", False),
    "Fargowiltas": ("法狗本体", "法狗", "核心内容", "Boss 召唤物、突变体商店、永恒模式开关；不直接提供盗贼装备", "#d3832e", False),
    "FargowiltasSouls": ("法狗·魂", "魂", "核心内容", "之魂 / 附魔体系，多件之魂在联动下整合灾厄饰品", "#d35400", True),
    "FargowiltasCrossmod": ("法狗×灾厄 联动 DLC", "联动", "核心内容", "盗贼专属附魔、亡命之徒精粹、流浪者之魂等 36 件图鉴主体", "#b8342f", True),
    "CatalystMod": ("灾劫", "灾劫", "扩展内容", "末世星史莱姆（月总前限时）、异宇星凝盗贼套、辉恒星锭、凝旋星刃", "#3f8fbf", True),
    "CalamityEntropyLegacy": ("灾厄·熵（灾熵）", "灾熵", "扩展内容", "31 把盗贼武器、卡组 / 卡牌、潜行饰品、护甲词缀与独立进度线", "#7b52ab", True),
    "CalValEX": ("灾厄虚荣", "虚荣", "外观", "宠物 / 坐骑 / 时装 / 家具为主，几乎不提供战斗配装", "#4a9d8e", False),
    "BossesAsNPCs": ("Boss 变 NPC", "BossNPC", "辅助", "Boss 战后入住卖战利品，省重复刷材料时间", "#5a7d9a", False),
    "ColoredFargoRelics": ("彩色圣物", "圣物", "外观", "法狗圣物换色，纯外观", "#9b6bb5", False),
    "CalamityCN": ("灾厄汉化", "灾厄汉化", "汉化", "灾厄及附属的简体中文本地化，本页中文装备名以此为准", "#4c8d5a", False),
    "FargoChinese": ("法狗汉化", "法狗汉化", "汉化", "法狗系列简体中文；联动 DLC 暂无中文，按内部名对齐", "#4c8d5a", False),
    "Luminance": ("Luminance 库", "Luminance", "前置库", "灾厄/灾熵共用的渲染与工具库", "#6b7280", False),
    "InnoVault": ("InnoVault 库", "InnoVault", "前置库", "灾熵 UI / 物品框架依赖", "#6b7280", False),
    "SerousCommonLib": ("SerousCommonLib", "Serous", "前置库", "通用前置库", "#6b7280", False),
    "ParticleLibrary": ("ParticleLibrary", "粒子库", "前置库", "粒子效果前置库", "#6b7280", False),
    "SilkyUIFramework": ("SilkyUIFramework", "UI 库", "前置库", "灾熵界面框架前置", "#6b7280", False),
    "StructureHelper": ("StructureHelper", "结构库", "前置库", "模组结构生成前置", "#6b7280", False),
    "Census": ("Census", " Census", "辅助", "NPC 入住条件查询", "#7a8699", False),
    "AlchemistNPCLite": ("炼金术士 NPC", "炼金", "辅助", "药剂商店，省去刷药水材料", "#7a8699", False),
    "AutoReroll": ("自动重铸", "重铸", "辅助", "自动刷词缀，配「幸运 / 寂静」前缀时省时间", "#7a8699", False),
    "AutoTrash": ("自动丢弃", "丢弃", "辅助", "自动清理垃圾物品", "#7a8699", False),
    "BAM": ("BAM", "BAM", "辅助", "Boss / 增益辅助工具", "#7a8699", False),
    "BossChecklist": ("Boss 清单", "清单", "辅助", "Boss 进度与掉落查询，灾劫限时 Boss 靠它对齐", "#7a8699", False),
    "DPSExtreme": ("DPS 计", "DPS", "辅助", "普攻流 / 潜伏流实测 DPS 对比", "#7a8699", False),
    "ImproveGame": ("游戏优化", "优化", "辅助", "批量功能与体验优化", "#7a8699", False),
    "MagicStorage": ("魔法存储", "存储", "辅助", "集中仓库与合成台，跨 mod 材料管理", "#7a8699", False),
    "RecipeBrowser": ("配方浏览器", "配方", "辅助", "查合成链——本页所有「以游戏内配方为准」都靠它核对", "#7a8699", False),
    "SharedMap": ("共享地图", "地图", "辅助", "联机地图共享", "#7a8699", False),
    "ShorterRespawn": ("缩短复活", "复活", "辅助", "减少 Boss 练习等待", "#7a8699", False),
    "MaxStackExtra": ("最大堆叠", "堆叠", "辅助", "提高物品堆叠上限", "#7a8699", False),
    "LansUnlimitedBuffSlots": ("无限 Buff 栏", "Buff", "辅助", "解除 Buff 栏位限制，多 mod 药剂流必备", "#7a8699", False),
    "TeamSpectate": ("队伍观战", "观战", "辅助", "联机观战", "#7a8699", False),
    "miningcracks_take_on_luiafk": ("LuiAFK 附属", "LuiAFK", "辅助", "AFK / 农场类物品，与盗贼配装无关", "#7a8699", False),
}

# ------------------------------------------------------------- localisation
def load_items(mod, hjson_path, root_keys):
    t = TMod(PATHS[mod])
    d = parse(t.read_text(hjson_path))
    for k in root_keys:
        d = d.get(k, {})
    return t, d


def clean(text, limit=118):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"\[c/[0-9a-fA-F]+:([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[ceeffect/[^:\]]+:([^\]]*)\]", r"\1", text)
    text = re.sub(r"\{\$[^}]*\}", "", text)
    # numeric placeholders such as [A]% are runtime-substituted by the mod
    text = re.sub(r"\[([A-Za-z0-9_]{1,3})\]", r"N", text)
    text = re.sub(r"\s+", " ", text.replace("\n", " ").replace("\t", " ")).strip()
    text = re.sub(r'["“”][^"“”]{0,40}["“”]', "", text).strip()
    parts = [p.strip() for p in re.split(r"[。/]", text) if p.strip()]
    out = "；".join(parts[:3])[:limit]
    return out


VER = {}
for mid, p in PATHS.items():
    try:
        VER[mid] = TMod(p).version
    except Exception:
        VER[mid] = ""

T_ENT, ENT = load_items("CalamityEntropyLegacy",
                        "Localization/zh-Hans/Mods.CalamityEntropyLegacy.hjson", ["Items"])
T_CAT, CAT = load_items("CatalystMod", "Localization/zh-Hans/zh-Hans.hjson",
                        ["Mods", "CatalystMod", "Items"])
T_VAL, VAL = load_items("CalValEX", "Localization/zh-Hans/Mods.CalValEX.Items.hjson", [])

# ------------------------------------------------------------- item manifests
# (internal name, era, flow, extra note)  -- era is the Entropy/Catalyst *own* tier,
# deliberately NOT mapped onto vanilla boss order (see the section disclaimer).
ENT_WEAPONS = [
    ("AmethystFrisbee", "前期", "普攻", "飞盘类起手，肉前就能接入投掷循环"),
    ("ProphecyFlyingKnife", "前期", "普攻", "飞刀类高频投掷，普攻流攒连击"),
    ("CrystalSpike", "前期", "普攻", "早期投掷补伤"),
    ("EmberSpike", "前期", "普攻", "早期投掷补伤"),
    ("MewMewBomb", "前期", "普攻", "炸弹类，清小怪好用"),
    ("LunarPlank", "前期", "普攻", "石板类投掷"),
    ("TheDeadCut", "前期", "普攻", "切割类投掷"),
    ("ScorchingChakram", "中期", "潜伏", "旋刃类，潜伏攻击强化明显"),
    ("Aquashard", "中期", "双", "标枪系，潜伏攻击获得穿透"),
    ("SpearOfRadiance", "中期", "双", "标枪系，潜伏攻击首次命中迸发十字圣光"),
    ("AbyssalPiercer", "中期", "双", "标枪系，潜伏攻击生成深渊漩涡"),
    ("AzureOfFirmament", "中期", "双", "标枪系，潜伏攻击散射羽毛"),
    ("ArbitratorII", "中期", "双", "标枪系，潜伏攻击插在目标身上放电弧"),
    ("ShadewindLance", "中期", "潜伏", "标枪系，潜伏攻击无限穿透且伤害更高"),
    ("FlamingSwirlblade", "中期", "普攻", "轮刃升级链：炙炎"),
    ("GlacierSwirlblade", "中期", "普攻", "轮刃升级链：霜蓝"),
    ("RunicSwirlblade", "中期", "普攻", "轮刃升级链：符文"),
    ("BlazingSwirlblade", "中期", "普攻", "轮刃升级链：耀目"),
    ("BrillianceSwirlblade", "中期", "普攻", "轮刃升级链：光耀"),
    ("AzafureSwirlblade", "后期", "普攻", "轮刃升级链：阿萨福勒"),
    ("SawofMacrocosm", "后期", "普攻", "轮刃升级链：噬宙"),
    ("ExergySwirlblade", "后期", "普攻", "轮刃升级链：裂界"),
    ("TlipocasScythe", "后期", "双", "镰刀系，长场地战"),
    ("AzafureSurgeRod", "后期", "普攻", "阿萨福勒科技线投掷武器"),
    ("AzafureLightMachineGun", "后期", "普攻", "阿萨福勒科技线，高频投掷"),
    ("AzafureAirReaper", "后期", "普攻", "阿萨福勒科技线，压力统镰"),
    ("Voidseeker", "后期", "潜伏", "苍茫长镰，潜伏向"),
    ("TheBeginingAndTheEnd", "终局", "双", "灾熵盗贼终局档"),
    ("Silence", "终局", "潜伏", "潜伏攻击把飞盘固定在敌人身上展开漩涡"),
    ("Revelation", "终局", "潜伏", "潜伏攻击三镰合一并连续砸击，爆发极高"),
    ("Apeirokyklos", "终局", "双", "永渊环葬，灾熵盗贼毕业档"),
]

ENT_ACCESSORIES = [
    ("LurkersCharm", "饰品", "双", "潜行值回复加速且不降低盗贼伤害，两流派都能常驻"),
    ("ThiefsPocketwatchOfEclipse", "饰品", "潜伏", "潜伏值可额外充能一次，等于多一次潜伏爆发"),
    ("GaleWristblades", "饰品", "普攻", "命中叠风压，高频投掷武器收益最高"),
    ("ShadowPact", "饰品", "普攻", "禁用潜行条改暗影条：潜伏贼绝对不要带"),
    ("ShadowMantle", "饰品", "潜伏", "消耗全部潜行值冲刺斩击，躲大招兼爆发"),
    ("ShadeCloak", "饰品", "生存", "冲刺无敌帧，终灾 / 神吞躲弹幕"),
    ("HolyMantle", "饰品", "生存", "抵挡一次超过 100 点的伤害，防秒杀"),
    ("WingsOfHush", "饰品", "机动", "虚寂之翼，飞行位"),
    ("CosmicBlessing", "饰品", "生存", "背后射出死亡激光，附带弑神怒焰"),
    ("OracleDeck", "卡组", "双", "神谕卡组：整合全部神谕卡，一件顶多栏"),
    ("TaintedDeck", "卡组", "普攻", "盗贼弹幕获得追踪能力；代价是受伤 +50%，只给普攻流"),
    ("SoulDeck", "卡组", "潜伏", "大量冷却缩减与减伤，攒条期容错最好"),
    ("ArmorReforgStation", "系统", "系统", "本机 3.39 已废除：改用词条物品直接给护甲加词缀"),
    ("PrefixClearKnife", "系统", "系统", "清刻之刃：右键清除护甲词条并返还词条物品；刷词缀时配合自动重铸用"),
    ("VoidOre", "材料", "材料", "灾熵虚空线基础矿，进度材料"),
    ("VoidBar", "材料", "材料", "虚渺锭，灾熵装备合成材料"),
]

ENT_CARDS = [
    "WisdomCard", "TemperanceCard", "RadianceCard", "MetropolisCard", "InspirationCard",
    "EntityCard", "EnduranceCard", "BrillianceCard", "AuraCard", "RequiemCard",
    "GrudgeCard", "ObscureCard", "PurificationCard", "WisperCard", "MourningCard",
    "IndigoCard", "BitternessCard", "DevouringCard",
]

ENT_ARMOR = [
    ("VoidFaquirLurkerMask", "套装", "双", "虚影潜袭盔：+25% 盗贼伤害 / +25% 盗贼暴击，灾熵盗贼头"),
    ("VoidFaquirBodyArmor", "套装", "双", "虚空行者胸甲：+10% 伤害 / +5% 暴击 / +5 护甲穿透"),
    ("VoidEaterHelmet", "套装", "双", "噬虚者套装头：+12% 伤害与暴击"),
    ("VoidEaterBodyArmor", "套装", "双", "噬虚者套装身：+12% 伤害"),
    ("ChaoticHelmet", "套装", "双", "混沌套装头：+8% 伤害与 1 仆从栏，联机可与其他套装连接"),
    ("ChaoticBodyArmor", "套装", "生存", "混沌套装身：生命再生 / 减伤 / 仆从栏"),
    ("SmolderingHelmet", "套装", "潜伏", "灼烬套装：套装效果 +80 点潜行值，潜伏流可用"),
    ("MariviniumHelmet", "套装", "潜伏", "马里维尼姆套装：+135 点潜行值，潜伏攻击触发水爆炸"),
]

CAT_ITEMS = [
    ("WulfrumSatchelCharge", "武器", "前期", "潜伏", "灾劫唯一前期盗贼武器，潜伏攻击可炸开大量方块"),
    ("InterstellarVolution", "武器", "月总前", "潜伏", "凝旋星刃：潜伏攻击产生的史莱姆会发射激光，潜伏流优先"),
    ("IntergelacticHeadRogue", "套装", "月总前", "双", "异宇星凝头套：+22% 盗贼伤害 / +22% 盗贼暴击 / 12% 减伤"),
    ("IntergelacticBreastplate", "套装", "月总前", "双", "异宇星凝胸甲：免疫星辉瘟疫与部分降防减益"),
    ("IntergelacticGreaves", "套装", "月总前", "双", "异宇星凝护胫：+20% 移速与跳跃，跑道战好用"),
    ("InfluxCluster", "饰品", "月总前", "双", "凝涌星核：灾劫唯一的独立饰品位"),
    ("MetanovaOre", "材料", "月总前", "材料", "辉恒星矿：末世星史莱姆后地下生成"),
    ("MetanovaBar", "材料", "月总前", "材料", "辉恒星锭：越阶套装与武器的核心材料，月总后召唤物失效"),
    ("AstralCommunicator", "系统", "月总前", "系统", "末世星史莱姆召唤物，月总前限时"),
    ("ScytheoftheAbandonedGod", "武器", "月总前", "通用", "旧神星镰：本机本地化标为 Typeless（无职业），非盗贼专属，仅作收藏"),
]

VAL_ITEMS = [
    ("TheRogueExtractor", "外观", "全期", "外观", "盗贼主题装饰物，不提供任何战斗属性（本机汉化未收录，按内部名直译）"),
    ("DraedonHelmet", "外观", "全期", "外观", "外观随所持武器伤害类型变化，纯时装不进配装"),
    ("BelladonnaCloak", "外观", "全期", "外观", "时装斗篷，纯外观"),
    ("AeroWings", "外观", "全期", "外观", "虚荣羽翼，外观 / 飞行位，不提供盗贼属性"),
    ("AuricCarKey", "外观", "全期", "外观", "坐骑钥匙；注意 Boss 战会降低伤害与回复，别带着打 Boss"),
]

CN_OVERRIDE = {"TheRogueExtractor": "盗贼萃取器（虚荣装饰）"}


def make_entry(mod, it, cn, eff, kind, era, flow, why, icon, group):
    return {
        "cn": cn, "mod": mod, "it": it, "kind": kind, "era": era,
        "flow": flow, "eff": eff, "why": why, "icon": icon, "group": group,
    }


def ent_node(it):
    return ENT.get(it, {}) if isinstance(ENT.get(it), dict) else {}


def cat_node(it):
    return CAT.get(it, {}) if isinstance(CAT.get(it), dict) else {}


def val_node(it):
    return VAL.get(it, {}) if isinstance(VAL.get(it), dict) else {}


ITEMS = []
ICONS_NEEDED = []


def add(mod, it, table, kind, era, flow, why, group):
    node = table(it)
    cn = CN_OVERRIDE.get(it) or (node.get("DisplayName", "") if isinstance(node, dict) else "") or it
    eff = clean(node.get("Tooltip", "") if isinstance(node, dict) else "")
    if len(eff) < 7:
        eff = why + "（本机本地化未提供有效说明）" if eff else why
    has = it in TEX.get(mod, {})
    icon = "%s_%s.png" % (mod, it) if has else ""
    if has:
        ICONS_NEEDED.append((mod, it, icon))
    e = make_entry(mod, it, cn, eff, kind, era, flow, why, icon, group)
    ITEMS.append(e)
    return e


ENT_ROGUE_TOOLTIPS = ENT.get("Weapons", {}).get("Rogue", {}) if isinstance(ENT.get("Weapons"), dict) else {}


def add_ent_weapon(it, era, flow, why):
    node = ENT_ROGUE_TOOLTIPS.get(it, {})
    cn = node.get("DisplayName", "") if isinstance(node, dict) else it
    eff = clean(node.get("Tooltip", "") if isinstance(node, dict) else "") or why
    has = it in TEX["CalamityEntropyLegacy"]
    icon = "CalamityEntropyLegacy_%s.png" % it if has else ""
    if has:
        ICONS_NEEDED.append(("CalamityEntropyLegacy", it, icon))
    ITEMS.append(make_entry("CalamityEntropyLegacy", it, cn, eff, "盗贼武器", era, flow, why, icon, "灾熵 · 盗贼武器"))


for it, era, flow, why in ENT_WEAPONS:
    add_ent_weapon(it, era, flow, why)

for it, kind, flow, why in ENT_ACCESSORIES:
    add("CalamityEntropyLegacy", it, ent_node, kind, "全期", flow, why, "灾熵 · 饰品与系统")

for it in ENT_CARDS:
    node = ent_node(it)
    eff = clean(node.get("Tooltip", "")) if isinstance(node, dict) else ""
    cn = node.get("DisplayName", "") if isinstance(node, dict) else it
    if "最大潜行值" in eff:
        flow, era = "潜伏", "前中期"
    elif "暴击" in eff or "破甲" in eff or "伤害" in eff:
        flow, era = "双", "前中期"
    elif "减" in eff or "无敌" in eff or "护甲" in eff:
        flow, era = "生存", "中后期"
    else:
        flow, era = "通用", "前中期"
    if it.endswith("Card") and ("灵魂" in cn or "魂" in cn or "噬" in cn or "怨" in cn or "幽" in cn or "悲" in cn or "靛" in cn or "净" in cn or "低" in cn):
        era = "后期"
    why = "神谕卡 / 灵魂卡：凑齐后合成对应卡组，一件顶多栏；单卡过渡期按流派挑"
    add("CalamityEntropyLegacy", it, ent_node, "卡牌", era, flow, why, "灾熵 · 卡牌系统")

for it, kind, flow, why in ENT_ARMOR:
    add("CalamityEntropyLegacy", it, ent_node, kind, "后期", flow, why, "灾熵 · 套装")

for it, kind, era, flow, why in CAT_ITEMS:
    add("CatalystMod", it, cat_node, kind, era, flow, why, "灾劫 · 盗贼装备")

for it, kind, era, flow, why in VAL_ITEMS:
    add("CalValEX", it, val_node, kind, era, flow, why, "虚荣 · 外观件")

# ------------------------------------------------------------------- sprites
os.makedirs(OUT, exist_ok=True)
handles = {}
written = 0
for mod, it, icon in ICONS_NEEDED:
    if mod not in handles:
        handles[mod] = TMod(PATHS[mod])
    try:
        png = rawimg_to_png(handles[mod].read(TEX[mod][it]))
        open(os.path.join(OUT, icon), "wb").write(png)
        written += 1
    except Exception as exc:
        print("PNG FAIL", icon, type(exc).__name__, str(exc)[:70])
print("sprites written", written, "/", len(ICONS_NEEDED))

# ------------------------------------------------------- 18-stage suggestions
# Each stage lists the expansion-mod gear that is actually obtainable/relevant at
# that point of the *Calamity* main line. Entropy is a separate progression; the
# disclaimer in the page says to pick the matching Entropy tier with Recipe Browser.
STAGE = [
    # 0-5 肉前
    {"spam": ["紫晶飞盘", "钨钢炸药包", "疾风腕刺"], "stealth": ["钨钢炸药包", "幽影护符", "神谕卡片『都市』"]},
    {"spam": ["预言飞刀", "疾风腕刺"], "stealth": ["幽影护符", "神谕卡片『都市』"]},
    {"spam": ["魔晶刺", "余烬石锥"], "stealth": ["蚀之窃贼怀表", "暗影斗篷"]},
    {"spam": ["幻光石板", "虚妄切裂者", "暗影契约"], "stealth": ["蚀之窃贼怀表", "暗影斗篷"]},
    {"spam": ["喵喵炸弹", "焦灼旋刃"], "stealth": ["暗影斗篷", "神谕卡片『灵光』"]},
    {"spam": ["焦灼旋刃", "疾风腕刺"], "stealth": ["幽影护符", "神谕卡片『都市』"]},
    # 6-10 肉后 / 月总前
    {"spam": ["蓝晶破浪", "炙炎轮刃"], "stealth": ["圣辉之枪", "神谕卡片『都市』"]},
    {"spam": ["霜蓝轮刃", "符文轮刃"], "stealth": ["冥海穿刺", "神谕卡片『灵光』"]},
    {"spam": ["耀目轮刃", "光耀轮刃"], "stealth": ["天穹之澈", "神谕卡组"]},
    {"spam": ["阿萨福勒轮刃", "噬宙轮刃"], "stealth": ["苍穹坠影", "神谕卡组"]},
    {"spam": ["异宇星凝头套", "凝旋星刃", "辉恒星锭"], "stealth": ["异宇星凝头套", "凝旋星刃", "辉恒星锭"]},
    # 11-15 月后
    {"spam": ["裂界轮刃", "堕化卡组"], "stealth": ["沉默", "灵魂卡组"]},
    {"spam": ["阿萨福勒轻机枪", "堕化卡组"], "stealth": ["苍茫长镰", "灵魂卡组"]},
    {"spam": ["虚影潜袭盔", "疾风腕刺"], "stealth": ["虚影潜袭盔", "虚寂之翼"]},
    {"spam": ["始与末", "噬虚者头盔"], "stealth": ["启示录", "虚影潜袭盔"]},
    {"spam": ["永渊环葬", "堕化卡组"], "stealth": ["启示录", "灵魂卡组"]},
    # 16-17 终局
    {"spam": ["永渊环葬", "噬宙轮刃"], "stealth": ["启示录", "灵魂卡组"]},
    {"spam": ["永渊环葬", "阿萨福勒压力统镰"], "stealth": ["启示录", "永渊环葬"]},
]

# sanity: every stage label must resolve to a known sprite / display name
known = {e["cn"] for e in ITEMS}
fargo = {k["cn"] for k in json.load(open(os.path.join(HERE, "fargo_kit.json"), encoding="utf-8"))["kit"]}
base = set(json.load(open(os.path.join(HERE, "_item_map.json"), encoding="utf-8")))
unknown = sorted({x for s in STAGE for v in s.values() for x in v
                  if x not in known and x not in fargo and x not in base})
sprite_labels = {e["cn"] for e in ITEMS if e["icon"]} | set(base)
unsprited = sorted({x for s in STAGE for v in s.values() for x in v
                    if x not in sprite_labels})
print("stage labels unknown:", unknown)
print("stage labels WITHOUT a real sprite:", unsprited)

# ------------------------------------------------------------------ mod index
MODS = []
for mid in ENABLED:
    cn, short, cat, role, color, gear = MOD_INFO.get(
        mid, (mid, mid[:6], "辅助", "第三方辅助模组", "#7a8699", False))
    MODS.append({"id": mid, "cn": cn, "short": short.strip(), "ver": VER.get(mid, ""),
                 "cat": cat, "role": role, "color": color, "gear": gear,
                 "icon": "assets/icons/%s.png" % mid})

data = {"mods": MODS, "items": ITEMS, "stage": STAGE}
json.dump(data, open(os.path.join(HERE, "expansion_kit.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("items", len(ITEMS), "with icon", sum(1 for e in ITEMS if e["icon"]),
      "mods", len(MODS), "stages", len(STAGE))
from collections import Counter
print("by mod", Counter(e["mod"] for e in ITEMS))
print("by group", Counter(e["group"] for e in ITEMS))
