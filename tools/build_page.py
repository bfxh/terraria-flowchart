"""Rebuild terraria-rogue-build/index.html from the pristine base + local data.

Idempotent: tools/index_base.html is the untouched original; every run regenerates
index.html with real item sprites, per-mod origin badges, the full expansion-mod
rogue kit and per-stage recommendations for every enabled content mod.
"""
import json
import os
import re
import shutil
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, "terraria-rogue-build", "index.html")
BASE = os.path.join(HERE, "index_base.html")

if not os.path.exists(BASE):
    shutil.copyfile(PAGE, BASE)

s = open(BASE, encoding="utf-8").read()
item_map = json.load(open(os.path.join(HERE, "_item_map.json"), encoding="utf-8"))
missing = json.load(open(os.path.join(HERE, "_missing.json"), encoding="utf-8"))
fargo = json.load(open(os.path.join(HERE, "fargo_kit.json"), encoding="utf-8"))
exp = json.load(open(os.path.join(HERE, "expansion_kit.json"), encoding="utf-8"))
aux = json.load(open(os.path.join(HERE, "aux_bugs.json"), encoding="utf-8"))
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))

# ---------------------------------------------------------------- unify kit data
FARGO_GROUP = {
    "FargowiltasCrossmod": "法狗联动 · 附魔 / 精粹 / 之魂",
    "FargowiltasSouls": "法狗·魂 · 之魂与机动件",
    "CatalystMod": "灾劫 · 盗贼装备",
    "CalamityEntropyLegacy": "灾熵 · 其它",
}
kit_all, seen = [], set()
for e in exp["items"]:
    kit_all.append({
        "cn": e["cn"], "mod": e["mod"], "it": e["it"], "kind": e["kind"],
        "era": e["era"], "flow": e["flow"], "eff": e["eff"], "why": e["why"],
        "group": e["group"], "icon": e["icon"],
    })
    seen.add(e["cn"])
for k in fargo["kit"]:
    if k["cn"] in seen:
        continue
    kit_all.append({
        "cn": k["cn"], "mod": k["mod"], "it": k["it"], "kind": "饰品",
        "era": k["era"], "flow": k["flow"], "eff": k["eff"], "why": k["why"],
        "group": FARGO_GROUP.get(k["mod"], "其它扩展"),
        "icon": (item_map.get(k["cn"]) or [None])[0],
    })
    seen.add(k["cn"])

# merge sprite map (never overwrite an existing, hand-audited mapping)
merged = dict(item_map)
for e in exp["items"]:
    if e["icon"] and e["cn"] not in merged:
        merged[e["cn"]] = [e["icon"]]

# label -> mod id, derived from the sprite filename (Mod_Internal.png) or kit data
item_mods = {}
for label, files in merged.items():
    if files:
        mid = files[0].split("_", 1)[0]
        if mid in {m["id"] for m in exp["mods"]}:
            item_mods[label] = mid
for k in kit_all:
    item_mods.setdefault(k["cn"], k["mod"])

MOD_META = {m["id"]: m for m in exp["mods"]}
# Labels with no local sprite are a mix of vanilla items, outdated community
# translations and removed/renamed items -- never claim they are all "vanilla".
MOD_META["Terraria"] = {"id": "Terraria", "cn": "来源未定位（原版物品 / 旧译名 / 本版本已改名）",
                        "short": "未定位", "ver": "", "cat": "原版",
                        "role": "本机 34 个 .tmod 里找不到该物品贴图：可能是泰拉瑞亚原版物品（贴图在游戏本体 XNB 内）、旧攻略译名，或灾厄 2.2.4 已改名 / 移除的物品",
                        "color": "#9aa1b0", "gear": False, "icon": ""}
MOD_ORDER = ["FargowiltasCrossmod", "FargowiltasSouls", "CalamityEntropyLegacy",
             "CatalystMod", "CalValEX", "CalamityMod"]
kit_counts = Counter(k["mod"] for k in kit_all)
origin_counts = Counter(item_mods.values())
for m in exp["mods"]:
    origin_counts[m["id"]] += 0
sprite_count = len(set(f for v in merged.values() for f in v))

# -------------------------------------------------------------------------- CSS
CSS = r"""
/* --- item sprites, origin badges, expansion kit --- */
.item{display:inline-flex;align-items:center;gap:4px;vertical-align:middle;max-width:100%}
.iico{width:24px;height:24px;object-fit:contain;image-rendering:pixelated;flex:none;margin:-2px 0 -2px -2px}
.item.noicon::before{content:"";width:16px;height:16px;border:1px dashed #c6ccdb;border-radius:3px;background:#fafbff;flex:none}
.src{display:inline-flex;align-items:center;gap:2px;margin-left:1px;padding:0 3px;border:1px solid;border-radius:4px;background:#fbfcff;font-size:9.5px;line-height:1.45;white-space:nowrap;vertical-align:middle;font-weight:600}
.src img{width:11px;height:11px;object-fit:contain;image-rendering:pixelated}
.hide-src .src{display:none}
.stage-srcs{display:flex;gap:3px;flex-wrap:wrap;align-items:center;margin-left:6px}
.kit-era{font-size:15px;margin:22px 0 10px;display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.kit-era span{font-size:11px;color:var(--muted);font-weight:400;background:#fff;border:1px solid var(--line);border-radius:20px;padding:1px 9px}
.kit-era img{width:22px;height:22px;object-fit:contain;image-rendering:pixelated;background:#fff;border:1px solid var(--line);border-radius:6px;padding:2px}
.kit-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:10px}
.kit-card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:11px 13px;box-shadow:var(--shadow);border-left:3px solid var(--accent)}
.kit-head{display:flex;gap:9px;align-items:center;margin-bottom:7px}
.kit-head .iico{width:34px;height:34px;margin:0}
.kit-head b{font-size:13px;display:block}
.kit-mod{font-size:11px;color:var(--muted);display:flex;gap:4px;align-items:center;flex-wrap:wrap;margin-top:2px}
.kit-card p{margin:0 0 5px;font-size:12px;line-height:1.6;color:#3c465c}
.kit-card .kit-why{color:var(--muted);font-size:11.5px;border-top:1px dashed var(--line);padding-top:6px;margin:0}
.kit-tags{display:flex;gap:4px;flex-wrap:wrap;margin-top:6px}
.kit-tags i{font-style:normal;font-size:10px;background:#f3f5fa;border:1px solid var(--line);border-radius:4px;padding:0 5px;color:#5a647c}
.gaps{margin-top:18px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 15px;font-size:12.5px}
.gaps summary{cursor:pointer;font-weight:700;color:var(--accent)}
.gaps p{color:var(--muted);font-size:12px;margin:8px 0 0}
.gap-list{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px}
.gap-list span{background:#f6f7fb;border:1px solid var(--line);border-radius:5px;padding:1px 7px;font-size:11.5px;color:#4a5368}
.row .k{width:60px}
.legend{display:flex;gap:7px;flex-wrap:wrap;background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin-bottom:14px;font-size:12.5px;color:#4a5368;align-items:center}
.legend b{font-size:13px}
.origin-n{font-size:11px;color:var(--accent);margin-top:4px;font-weight:700}
.origin-role{font-size:11px;color:var(--muted);margin-top:4px;line-height:1.45}
.kbar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:8px}
.kbar .hint{margin-left:auto}
@media(max-width:700px){.kit-grid{grid-template-columns:1fr}.kbar .hint{margin-left:0}}
"""
s = s.replace("</style>", CSS + "</style>", 1)

# --------------------------------------------------------------- data injection
DATA = ('var ICON = "assets/icons/";\n'
        '/* ---------- 本机 .tmod 解出的真实物品图标与 Mod 出处 ---------- */\n'
        'var ITEM_ICONS = ' + dump(merged) + ';\n'
        'var MOD_META = ' + dump(MOD_META) + ';\n'
        'var ITEM_MODS = ' + dump(item_mods) + ';\n'
        'var MOD_ORDER = ' + dump(MOD_ORDER) + ';\n'
        'var KIT_ALL = ' + dump(kit_all) + ';\n'
        'var KIT_COUNTS = ' + dump(kit_counts) + ';\n'
        'var ORIGIN_COUNTS = ' + dump(origin_counts) + ';\n'
        'var STAGE_FARGO = ' + dump(fargo["stage"]) + ';\n'
        'var STAGE_EXPANSION = ' + dump(exp["stage"]) + ';\n'
        'var MISSING_ICONS = ' + dump(missing) + ';\n'
        'var AUX = ' + dump(aux) + ';\n')
s = s.replace('var ICON = "assets/icons/";', DATA, 1)

# ------------------------------------------------------- origin badge + items()
old_items = 'function items(arr,mainCount){return arr.map(function(x,i){return \'<span class="item\'+(i<(mainCount||1)?" main":"")+\'">\'+esc(x)+"</span>";}).join("");}'
new_helpers = r'''function modOf(label){
 if(ITEM_MODS[label])return ITEM_MODS[label];
 var f=ITEM_ICONS[label];
 if(f&&f.length){var m=f[0].split("_")[0];if(MOD_META[m])return m;}
 return "Terraria";
}
function srcBadge(id){
 var m=MOD_META[id]||MOD_META.Terraria;
 return '<span class="src" style="border-color:'+m.color+';color:'+m.color+'" title="来源 Mod：'+esc(m.cn)+(m.ver?" v"+esc(m.ver):"")+'（'+esc(id)+'）">'+(m.icon?'<img src="'+m.icon+'" alt="" loading="lazy" onerror="this.remove()">':"")+esc(m.short)+"</span>";
}
function itemIconHTML(label){
 var f=ITEM_ICONS[label]||[];
 return f.map(function(p){return '<img class="iico" src="assets/items/'+p+'" alt="" loading="lazy" onerror="this.remove()">';}).join("");
}
function items(arr,mainCount){return arr.map(function(x,i){var has=!!ITEM_ICONS[x];return '<span class="item'+(i<(mainCount||1)?" main":"")+(has?"":" noicon")+'"'+(has?"":' title="本地 tmod 未找到该物品贴图：原版物品 / 旧译名 / 本版本已改名"')+'>'+itemIconHTML(x)+esc(x)+srcBadge(modOf(x))+"</span>";}).join("");}'''
assert old_items in s, "items() not found"
s = s.replace(old_items, new_helpers, 1)

# ------------------------------------------------------- per-stage expansion rows
s = s.replace('function buildHTML(b,type){\n', 'function buildHTML(b,type,idx){\n', 1)
s = s.replace("h+=row(\"套装\",'<span class=\"item main\">'+esc(b.a)+\"</span>\");",
              'h+=row("套装",items([b.a],1));', 1)
s = s.replace(' h+=row("饰品",items(b.c,0));\n',
              ' h+=row("饰品",items(b.c,0));\n'
              ' h+=row("法狗饰品",items((STAGE_FARGO[idx]||{})[type]||[],0));\n'
              ' h+=row("扩展装备",items((STAGE_EXPANSION[idx]||{})[type]||[],0));\n', 1)
s = s.replace('"饰品："+b.c.join(" / "),',
              '"饰品："+b.c.join(" / "),'
              '"法狗/联动饰品："+((STAGE_FARGO[idx]||{}).spam||[]).join(" / "),'
              '"扩展装备："+((STAGE_EXPANSION[idx]||{}).spam||[]).join(" / "),', 1)
# stageText is called for a specific type: replace the spam-specific lines with the right type
s = s.replace('"法狗/联动饰品："+((STAGE_FARGO[idx]||{}).spam||[]).join(" / "),'
              '"扩展装备："+((STAGE_EXPANSION[idx]||{}).spam||[]).join(" / "),',
              '"法狗/联动饰品："+((STAGE_FARGO[idx]||{})[type]||[]).join(" / "),'
              '"扩展装备："+((STAGE_EXPANSION[idx]||{})[type]||[]).join(" / "),', 1)
s = s.replace('html+=buildHTML(s.spam,"spam");', 'html+=buildHTML(s.spam,"spam",i);', 1)
s = s.replace('html+=buildHTML(s.stealth,"stealth");', 'html+=buildHTML(s.stealth,"stealth",i);', 1)
old_search = 'var text=(s.title+s.trigger+s.spam.a+s.spam.w.join("")+s.spam.c.join("")+s.stealth.a+s.stealth.w.join("")+s.stealth.c.join("")).toLowerCase();'
assert old_search in s, "stage search expression not found"
s = s.replace(old_search, old_search.replace(
    '+s.stealth.c.join("")',
    '+s.stealth.c.join("")'
    '+((STAGE_FARGO[i]||{}).spam||[]).join("")+((STAGE_FARGO[i]||{}).stealth||[]).join("")'
    '+((STAGE_EXPANSION[i]||{}).spam||[]).join("")+((STAGE_EXPANSION[i]||{}).stealth||[]).join("")'), 1)

# stage header: show which mods contribute to this stage
old_head = '<span class="stage-trigger">\'+esc(s.trigger)+\'</span>'
assert old_head in s, "stage trigger not found"
new_head = old_head + '<span class="stage-srcs">\'+stageMods(i).slice(0,6).map(srcBadge).join("")+\'</span>'
s = s.replace(old_head, new_head, 1)
stage_mods_js = r'''
function stageMods(i){
 var ids={CalamityMod:1};(STAGES[i].cross||[]).forEach(function(c){ids[c[0]]=1;});
 [].concat((STAGE_FARGO[i]||{}).spam||[],(STAGE_FARGO[i]||{}).stealth||[],
           (STAGE_EXPANSION[i]||{}).spam||[],(STAGE_EXPANSION[i]||{}).stealth||[]).forEach(function(x){
   var m=modOf(x);if(m!=="Terraria")ids[m]=1;});
 return MOD_ORDER.filter(function(m){return ids[m];}).concat(Object.keys(ids).filter(function(m){return MOD_ORDER.indexOf(m)<0&&m!=="Terraria";}));
}
'''
s = s.replace('function renderStages(){\n', stage_mods_js + 'function renderStages(){\n', 1)

# ------------------------------------------------------------------ new sections
FARGO_SECTION = ("""
<section id="kit">
 <h2><span class="no">00</span>扩展 Mod 装备图鉴 · 盗贼限定（全部内容 Mod）</h2>
 <p class="desc">不只法狗：把 <b>灾熵、灾劫、灾厄虚荣、法狗·魂、法狗联动 DLC</b> 里对盗贼真正有用的东西全部按同一套卡片列出来，共 %d 件、%d 张真实物品贴图。每张卡左上角就是它的<b>来源 Mod 图标</b>，标题下方带来源徽章、本机版本与物品内部名，分享给别人也能一眼看出出自哪个 Mod。纯射手箭袋、法师 / 召唤专属、外观件里明确标注「不进配装」的，都不会混进配装表。</p>
 <p class="desc"><b>关于灾熵的进度：</b>灾熵是一条独立进度线，不挂靠灾厄的原版 Boss 顺序。图鉴里的「前期 / 中期 / 后期 / 终局」指灾熵自己的档位，具体掉落与合成用 <b>RecipeBrowser</b> 查；流程表里的「扩展装备」行只给该阶段确实可获取 / 适用的扩展件（例如灾劫末世星史莱姆必须月总前打完）。<b>灾劫</b>只有 2 把真正的盗贼武器与 1 套盗贼头盔，其余全是射手 / 召唤 / 无职业物品，已如实排除或标注。</p>
 <div class="toolbar" id="kitToolbar"></div>
 <div class="kbar" id="kitSubBar"></div>
 <div id="kitGroups"></div>
 <details class="gaps">
  <summary>本地 tmod 里没找到贴图的 %d 个条目（点开核对）</summary>
  <p>分三类：① 原版泰拉瑞亚物品（贴图在游戏本体 XNB 内，不在 mod 包里）；② 旧攻略译名在灾厄 2.2.4 已改名；③ 该物品在新版本被移除或合并。这些条目在配装表里仍完整保留文字，只是显示虚线空图标位，不拿相似物品硬凑。</p>
  <div class="gap-list" id="gapList"></div>
 </details>
</section>

""" % (len(kit_all), sprite_count, len(missing)))

ORIGIN_SECTION = r"""
<section id="origin">
 <h2><span class="no">00</span>Mod 出处索引 · 每件装备来自哪一个 Mod</h2>
 <p class="desc">你当前启用的 <b>34 个 Mod</b> 全部列在下面，每个都带本机 .tmod 解出的图标、中文名、内部名、版本号与「对盗贼流程做了什么」。配装表里每个装备标签后面都跟着一枚同色小徽章，点开本页就能对上号；顶部流程表工具条可以一键隐藏 / 显示这些徽章。</p>
 <div class="legend"><b>徽章怎么读：</b> <span class="src" style="border-color:#c0392b;color:#c0392b"><img src="assets/icons/CalamityMod.png" alt="">灾厄</span> = 灾厄 Mod 本体 · <span class="src" style="border-color:#7b52ab;color:#7b52ab"><img src="assets/icons/CalamityEntropyLegacy.png" alt="">灾熵</span> = 灾厄·熵 · <span class="src" style="border-color:#3f8fbf;color:#3f8fbf"><img src="assets/icons/CatalystMod.png" alt="">灾劫</span> = 灾劫 · <span class="src" style="border-color:#9aa1b0;color:#9aa1b0">未定位</span> = 本机 tmod 里找不到贴图（原版物品 / 旧译名 / 已改名）。鼠标停在徽章上能看到完整 Mod 名与版本。</div>
 <div class="toolbar" id="originToolbar"></div>
 <div class="modgrid" id="originGrid"></div>
 <div class="note"><b>为什么有「未定位」条目：</b>泰拉瑞亚原版物品贴图打包在游戏本体 <code>Content/Images/Item_*.xnb</code> 里，不随创意工坊 .tmod 分发；另有少量旧攻略译名在灾厄 2.2.4 已改名或移除。本页只使用从本机 34 个 .tmod 内解出的真实贴图，不用网上找的相似图硬凑，所以这些条目保留文字 + 「未定位」徽章 + 虚线空位，完整清单在图鉴章节底部可展开核对。</div>
</section>

"""
s = s.replace('<section id="cross">', FARGO_SECTION + ORIGIN_SECTION + '<section id="cross">', 1)

# nav / hero / descriptions / source notes
s = s.replace('<a href="#flow">流程配装</a>',
              '<a href="#flow">流程配装</a><a href="#kit">装备图鉴</a><a href="#origin">Mod 出处</a>', 1)
s = s.replace('<div class="kpi"><b>4</b><span>大型内容 Mod</span></div>',
              '<div class="kpi"><b>4</b><span>大型内容 Mod</span></div>\n'
              '    <div class="kpi"><b>%d</b><span>本地物品图标</span></div>\n'
              '    <div class="kpi"><b>%d</b><span>图鉴装备条目</span></div>' % (sprite_count, len(kit_all)), 1)
s = s.replace('底部一栏是这套 Mod 组合在该阶段的联动要点。可切',
              '每套另加「法狗饰品」「扩展装备」两行（灾熵 / 灾劫 / 虚荣等都在这行），每个装备标签后面都标了来源 Mod；阶段标题右侧也列出本期涉及的 Mod。底部一栏是联动要点。可切', 1)
s = s.replace('<button class="btn" id="expandAll">收起打法说明</button>',
              '<button class="btn on" id="srcToggle">来源标注：开</button>\n  <button class="btn" id="expandAll">收起打法说明</button>', 1)
s = s.replace('<li>启用清单与全部图标、版本号：',
              '<li><b>全部装备图标与中文名：</b>从本机 34 个 .tmod 的 Items/**/*.rawimg 解出（本地 PNG，%d 张），中文名映射取 CalamityCN / FargoChinese / 各 mod 自带 zh-Hans 与 en-US 本地化文件；法狗联动 DLC 无中文，按内部名精确对齐。</li>\n'
              '   <li><b>灾熵 / 灾劫 / 虚荣图鉴：</b>灾厄·熵 3.39 的 <code>Mods.CalamityEntropyLegacy.hjson</code>（Items.Weapons.Rogue 共 31 把盗贼武器 + 卡牌 / 饰品 / 套装）、灾劫 1.1.8 的 <code>zh-Hans.hjson</code>、灾厄虚荣 11.4.2 的 <code>Mods.CalValEX.Items.hjson</code>，效果文案直接从本机本地化 Tooltip 提取，不靠 Wiki 转述。</li>\n'
              '   <li><b>法狗 / 联动饰品效果：</b>本机 FargowiltasCrossmod 1.2.0.28 的 <code>Localization/en-US/Mods.FargowiltasCrossmod.Items.hjson</code>，以及 Fargo\'s Souls DLC 的 AddedEffects 段。</li>\n'
              '   <li>启用清单与全部图标、版本号：' % sprite_count, 1)

# ------------------------------------------- version calibration (local > wiki)
CALIB = [
    ("+30% 盗贼伤害 / +15% 弹速 / +15% 暴击，并附带纳米技术、日蚀魔镜等效果",
     "+22% 盗贼伤害 / +20% 弹速 / +10% 暴击，并附带纳米技术与日蚀魔镜效果（本机 DLC 1.2.0.28 已校准）"),
    ("直接 +30% 盗贼伤害 / +15% 弹速 / +15% 暴击。",
     "直接 +22% 盗贼伤害 / +20% 弹速 / +10% 暴击（本机 DLC 1.2.0.28 数值）。"),
    ("所有数值型效果（如 Outlaw's Essence 18% / Vagabond's Soul 30%）来自官方 Wiki 当前版本描述。",
     "所有数值型效果以本机 FargowiltasCrossmod 1.2.0.28 的本地化文件为准：Outlaw's Essence 18%/5%/5%、Vagabond's Soul 22%/20%/10%；旧 Wiki 的 30%/15%/15% 已按本机版本校准。灾熵 / 灾劫的效果全部来自本机 zh-Hans Tooltip，动态数值以 N 占位（游戏内按等级代入）。"),
]
for old, new in CALIB:
    assert old in s, "calibration target missing: " + old[:30]
    s = s.replace(old, new, 1)

# ---------------------------------------------------------------- kit + origin JS
KIT_JS = r"""
/* ---------- 扩展 Mod 装备图鉴 + Mod 出处索引 ---------- */
var KIT_MOD="all",KIT_FLOW="all",KIT_Q="",KIT_Q_RAW="";
var KIT_FLOWS=[["all","全流派"],["普攻","普攻"],["潜伏","潜伏"],["双","双核心"],["生存","生存"],["通用","通用"],["外观","外观"]];
function kitClass(flow){return flow.indexOf("普攻")>=0?"spam":(flow.indexOf("潜伏")>=0?"stealth":"");}
function kitMatch(k){
 if(KIT_MOD!=="all"&&k.mod!==KIT_MOD)return false;
 if(KIT_Q&&(k.cn+k.it+k.eff+k.why+k.group).toLowerCase().indexOf(KIT_Q)<0)return false;
 if(KIT_FLOW==="all")return true;
 if(KIT_FLOW==="生存")return k.flow.indexOf("生存")>=0||k.eff.indexOf("减伤")>=0||k.eff.indexOf("无敌")>=0;
 return k.flow.indexOf(KIT_FLOW)>=0;
}
function kitCard(k){
 var m=MOD_META[k.mod]||MOD_META.Terraria;
 var spr=k.icon?'<img class="iico" src="assets/items/'+k.icon+'" alt="" loading="lazy" onerror="this.remove()">':itemIconHTML(k.cn);
 return '<div class="kit-card '+kitClass(k.flow)+'" style="border-left-color:'+m.color+'"><div class="kit-head">'+spr+
  '<div><b>'+esc(k.cn)+'</b><span class="kit-mod">'+srcBadge(k.mod)+' '+esc(k.it)+'</span></div></div>'+
  '<p>'+esc(k.eff)+'</p><p class="kit-why"><b>怎么用：</b>'+esc(k.why)+'</p>'+
  '<div class="kit-tags"><i>'+esc(k.kind)+'</i><i>'+esc(k.era)+'</i><i>'+esc(k.flow)+'</i></div></div>';
}
function renderKitBar(){
 var bar=document.getElementById("kitToolbar");
 var mods=[["all","全部 "+KIT_ALL.length+" 件"]].concat(MOD_ORDER.filter(function(m){return KIT_COUNTS[m];}).map(function(m){
   return [m,(MOD_META[m]||{}).short+" "+KIT_COUNTS[m]];}));
 bar.innerHTML=mods.map(function(f){return '<button class="btn'+(KIT_MOD===f[0]?" on":"")+'" data-km="'+f[0]+'">'+esc(f[1])+"</button>";}).join("")+
  '<span class="sep"></span><input type="search" id="kitSearch" placeholder="搜装备名 / 内部名 / 效果…" style="width:220px" value="'+esc(KIT_Q_RAW)+'">';
 Array.prototype.forEach.call(bar.querySelectorAll("button"),function(b){b.onclick=function(){KIT_MOD=b.dataset.km;renderKit();};});
 document.getElementById("kitSearch").oninput=function(){KIT_Q_RAW=this.value;KIT_Q=KIT_Q_RAW.trim().toLowerCase();renderKitGroups();};
 var sub=document.getElementById("kitSubBar");
 sub.innerHTML=KIT_FLOWS.map(function(f){return '<button class="btn'+(KIT_FLOW===f[0]?" on":"")+'" data-kf="'+f[0]+'">'+esc(f[1])+"</button>";}).join("")+
  '<span class="hint">卡片左边框颜色 = 来源 Mod；鼠标停在徽章上看全名与版本</span>';
 Array.prototype.forEach.call(sub.querySelectorAll("button"),function(b){b.onclick=function(){KIT_FLOW=b.dataset.kf;renderKit();};});
}
function renderKitGroups(){
 var out="",total=0;
 MOD_ORDER.concat(Object.keys(KIT_COUNTS).filter(function(m){return MOD_ORDER.indexOf(m)<0;})).forEach(function(mod){
  if(KIT_MOD!=="all"&&KIT_MOD!==mod)return;
  var list=KIT_ALL.filter(function(k){return k.mod===mod&&kitMatch(k);});
  if(!list.length)return;
  var m=MOD_META[mod]||{};
  var groups={},order=[];
  list.forEach(function(k){if(!groups[k.group]){groups[k.group]=[];order.push(k.group);}groups[k.group].push(k);});
  out+='<h3 class="kit-era">'+(m.icon?'<img src="'+m.icon+'" alt="" loading="lazy">':"")+esc(m.cn||mod)+
       '<span>'+esc(mod)+(m.ver?" v"+esc(m.ver):"")+'</span><span>'+list.length+' 件</span></h3>';
  total+=list.length;
  order.forEach(function(g){
   out+='<h4 class="kit-era" style="font-size:13px;margin:12px 0 8px">'+esc(g)+'<span>'+groups[g].length+' 件</span></h4>';
   out+='<div class="kit-grid">'+groups[g].map(kitCard).join("")+'</div>';
  });
 });
 document.getElementById("kitGroups").innerHTML=out||'<div class="hint">这个筛选下没有条目，清空搜索或切回「全部」。</div>';
}
function renderKit(){renderKitBar();renderKitGroups();}
renderKit();
document.getElementById("gapList").innerHTML=MISSING_ICONS.map(function(x){return "<span>"+esc(x)+"</span>";}).join("");

/* ---------- Mod 出处索引 ---------- */
var ORIGIN_FILTER="all";
var ORIGIN_CATS=[["all","全部 34"],["核心内容","核心内容"],["扩展内容","扩展内容"],["外观","外观"],["音画","音画"],["汉化","汉化"],["辅助","辅助"],["前置库","前置库"]];
function renderOrigin(){
 var bar=document.getElementById("originToolbar");
 bar.innerHTML=ORIGIN_CATS.map(function(c){return '<button class="btn'+(ORIGIN_FILTER===c[0]?" on":"")+'" data-of="'+c[0]+'">'+esc(c[1])+"</button>";}).join("")+
   '<span class="hint">「本页引用」= 配装表 / 图鉴里实际出现的该 Mod 物品数</span>';
 Array.prototype.forEach.call(bar.querySelectorAll("button"),function(b){b.onclick=function(){ORIGIN_FILTER=b.dataset.of;renderOrigin();};});
 var list=MOD_META;
 var ids=Object.keys(list).filter(function(id){return id!=="Terraria";});
 if(ORIGIN_FILTER!=="all")ids=ids.filter(function(id){return list[id].cat===ORIGIN_FILTER;});
 ids.sort(function(a,b){return (ORIGIN_COUNTS[b]||0)-(ORIGIN_COUNTS[a]||0)||a.localeCompare(b);});
 document.getElementById("originGrid").innerHTML=ids.map(function(id){
  var m=list[id],n=ORIGIN_COUNTS[id]||0;
  return '<div class="mod" style="border-left:3px solid '+m.color+'">'+(m.icon?'<img src="'+m.icon+'" alt="" loading="lazy" onerror="this.remove()">':"")+
   '<div><div class="n">'+esc(m.cn)+srcBadge(id)+'</div><div class="id">'+esc(id)+'</div><div class="v">v'+esc(m.ver)+' · '+esc(m.cat)+'</div>'+
   '<div class="origin-n">'+(n?(m.gear?"本页引用 "+n+" 件盗贼装备":"本页出现 "+n+" 件（外观 / 装饰，不进配装）"):"不提供盗贼装备")+'</div>'+
   '<div class="origin-role">'+esc(m.role)+'</div></div></div>';
 }).join("")||'<div class="hint">没有匹配的 Mod</div>';
}
renderOrigin();

/* ---------- 来源徽章开关 ---------- */
var showSrc=true;
document.getElementById("srcToggle").onclick=function(){
 showSrc=!showSrc;document.body.classList.toggle("hide-src",!showSrc);
 this.textContent=showSrc?"来源标注：开":"来源标注：关";this.classList.toggle("on",showSrc);
};
"""
anchor = 'document.getElementById("expandAll").onclick=function(){hideTips=!hideTips;this.textContent=hideTips?"展开打法说明":"收起打法说明";this.classList.toggle("on",hideTips);document.body.classList.toggle("hide-tips",hideTips);};'
assert anchor in s, "expandAll anchor not found"
s = s.replace(anchor, anchor + "\n" + KIT_JS, 1)

# ---------------------------------------------------------- renumber headings
counter = [0]
def renumber(m):
    counter[0] += 1
    return '<h2><span class="no">%02d</span>' % counter[0]
s = re.sub(r'<h2><span class="no">\d+</span>', renumber, s)

open(PAGE, "w", encoding="utf-8").write(s)
print("wrote", PAGE, len(s), "chars")
print("sections", counter[0], "kit", len(kit_all), "sprites", sprite_count,
      "mods", len(exp["mods"]), "stages", len(exp["stage"]), "missing", len(missing))
