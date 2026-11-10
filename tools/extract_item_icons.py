"""Build a real item-icon atlas for the rogue build page.

Sources, all local:
  * every enabled .tmod  -> Items/**/*.rawimg  (tML texture format -> PNG)
  * zh-Hans / en-US .hjson inside those .tmod  -> DisplayName -> internal item name
  * tools/_item_labels.txt (all gear labels used by index.html)

Output:
  terraria-rogue-build/assets/items/*.png
  tools/_item_map.json     raw label -> [png filenames]
  tools/_missing.json      labels without a local sprite
  tools/_match_report.txt  diagnostics
"""
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from tmod_reader import TMod, rawimg_to_png  # noqa: E402

OUT = os.path.join(ROOT, "terraria-rogue-build", "assets", "items")
LABELS_FILE = os.path.join(HERE, "_item_labels.txt")
MAP_FILE = os.path.join(HERE, "_item_map.json")
MISSING_FILE = os.path.join(HERE, "_missing.json")
REPORT_FILE = os.path.join(HERE, "_match_report.txt")
CACHE = os.path.join(HERE, "_name_index.json")

# community names in the page that differ from the official zh-Hans localisation
ALIASES = {
    "雪境暴徒套": "雪境暴徒",
    "铂金套": "铂金",
    "胜潮套": "胜潮",
    "硫磺套": "硫磺",
    "天蓝套": "天蓝",
    "斯塔提斯套": "斯塔提斯",
    "泰坦之心套": "泰坦之心",
    "代达罗斯套": "代达罗斯",
    "掠夺者套": "掠夺者",
    "渊泉套": "渊泉",
    "沙漠巡游者套": "沙漠巡游者",
    "云母建筑师套": "云母建筑师",
    "魔影套": "魔影",
    "古圣金源套": "古圣金源",
    "龙蒿套": "龙蒿",
    "始源妖龙套": "始源妖龙",
    "虚空套": "虚空",
    "血炎套": "血炎",
    "弑神者套": "弑神者",
    "神惧者套": "神惧者",
    "幽花套": "普罗维登斯",
    "勇士盔甲": "勇士",
    "蛙鞋": "蛙腿",
    "赫尔墨斯靴": "赫尔墨斯之靴",
    "克苏鲁护盾": "克苏鲁之盾",
    "泰拉闪耀靴": "泰拉靴",
}

# Hand-verified same-item mappings (community alias -> exact .tmod internal name).
# Only entries where the official zh-Hans name is a spelling variant of the same item.
DIRECT = {
    "晶体飞刀": ("CalamityMod", "Crystalline"),
    "海泡石手雷": ("CalamityMod", "SeafoamBomb"),          # 海沫炸弹
    "暗神之剑鞘": ("CalamityMod", "DarkMatterSheath"),      # 暗物质剑鞘
    "化绵流香石": ("CalamityMod", "TheSponge"),             # 化绵留香石
    "斯塔提斯忍者腰带": ("CalamityMod", "StatisNinjaBelt"),  # 斯塔提斯的忍者腰带
    "南星十字蜗": ("CalamityMod", "GacruxianMollusk"),      # 南十字星蜗
    "狱卒死镰": ("CalamityMod", "GhoulishGouger"),          # 狱卒之镰
    "集束燃烧瓶": ("CalamityMod", "TotalityBreakers"),       # 集束燃爆瓶
    "吸血鬼徽章": ("CalamityMod", "VampiricTalisman"),       # 吸血鬼符咒
    "吸血鬼护符": ("CalamityMod", "VampiricTalisman"),
    "诅咒焰匕首": ("CalamityMod", "CursedDagger"),          # 咒焰匕首
    "烈火之心": ("CalamityMod", "BlazingStar"),             # 烈火之星
    "魔君的礼物": ("CalamityMod", "YharimsGift"),           # 寻神者之礼
    "地底太阳": ("CalamityEntropyLegacy", "BuriedSun"),     # 埋葬之阳
    "熵系卡组": ("CalamityEntropyLegacy", "OracleDeck"),
    "亡命之徒精粹": ("FargowiltasCrossmod", "OutlawsEssence"),
    "流浪者之魂": ("FargowiltasCrossmod", "VagabondsSoul"),
    "元素之力": ("FargowiltasCrossmod", "ElementsForce"),
    "疾风之力": ("FargowiltasCrossmod", "GaleForce"),
    "血炎套": ("CalamityMod", "BloodflareBodyArmor"),
    # "古圣金源头盔" in CalValEX is a *vanity* item; the real Auric Tesla rogue
    # helmet belongs to CalamityMod. Keep the origin badge truthful.
    "古圣金源套": ("CalamityMod", "AuricTeslaHeadRogue"),
    "古圣金源": ("CalamityMod", "AuricTeslaHeadRogue"),
}

# Exact mappings for the Fargo / crossmod kit come from the page data file.
KIT_FILE = os.path.join(HERE, "fargo_kit.json")
if os.path.exists(KIT_FILE):
    for _k in json.load(open(KIT_FILE, encoding="utf-8"))["kit"]:
        DIRECT[_k["cn"]] = (_k["mod"], _k["it"])

# Generic / vanilla / removed items: never guess a similar-looking sprite.
BLOCK = {
    "翅膀", "任意翅膀", "雏翼", "气球束", "绿气球束", "绿马蹄气球", "蛙腿", "蛙鞋",
    "赫尔墨斯之靴", "克苏鲁之盾", "泰拉靴", "鲨牙项链", "活力凝胶", "腐化",
    "血腥手套", "霜花靴", "六翼天使之靴", "极乐之靴", "天神之靴", "Drew 之翼",
    "粘性尖钉球", "剧毒尖钉球", "天羽尖钉球", "逐影飞盘", "元素飞盘", "光辉飞剑",
    "天界星盘", "裂阳", "焦锅", "星辉秘术", "血神核心", "惧魂神物", "维魂神物",
    "变频器", "深渊护身符", "灵液投刀", "泰拉飞盘", "死神飞镰", "炽天使之匕",
    "天蓝系列飞刀", "流光飞刀", "天羽尖钉球",
}

SKIP_SUFFIX = ("_Wings", "_Glow", "_Flame", "_Balloon", "_Mask", "_HandsOn", "_Arm")
HEAD_PIECE = ("头盔", "面罩", "兜帽", "面具", "头饰", "帽", "盔", "Head", "Mask", "Helmet", "Hood")


def log(*a):
    print(*a)


def parse_hjson(text, prefix):
    """Return {dotted.key.DisplayName: value} for a tML .hjson file."""
    out = {}
    stack = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        while line.startswith("}"):
            if stack:
                stack.pop()
            line = line[1:].strip()
        if not line or line.startswith("//") or line.startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if val.startswith("{"):
            stack.append(key)
            if val.rstrip().endswith("}") and len(val) > 1:
                stack.pop()
            continue
        if val.startswith("'''"):
            buf = [val[3:]]
            if "'''" in val[3:]:
                buf = [val[3:].split("'''")[0]]
            else:
                while i < len(lines):
                    nxt = lines[i]
                    i += 1
                    if "'''" in nxt:
                        buf.append(nxt.split("'''")[0])
                        break
                    buf.append(nxt)
            value = "\n".join(buf).strip()
        else:
            value = re.sub(r"\s+//.*$", "", val).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
        if key != "DisplayName" or not value or "{$" in value or len(value) > 60:
            continue
        out[".".join(([prefix] if prefix else []) + stack + [key])] = value
    return out


def file_prefix(fn):
    stem = os.path.basename(fn)[:-6]
    k = stem.find("Mods.")
    return stem[k:] if k >= 0 else ""


def collect():
    paths = json.load(open(os.path.join(HERE, "_tmod_paths.json"), encoding="utf-8"))
    textures = defaultdict(dict)
    display = {"zh": defaultdict(list), "en": defaultdict(list)}
    for mod, path in paths.items():
        try:
            t = TMod(path)
        except Exception as exc:
            log("PARSE FAIL", mod, exc)
            continue
        ntex = nzh = 0
        for fn in t.names():
            low = fn.lower()
            if low.endswith(".rawimg"):
                parts = fn.split("/")
                if "Items" not in parts:
                    continue
                base = parts[-1][:-len(".rawimg")]
                if any(base.endswith(s) for s in SKIP_SUFFIX):
                    continue
                textures[mod].setdefault(base, fn)
                ntex += 1
            elif low.endswith(".hjson"):
                if "zh-hans" in low:
                    lang = "zh"
                elif "en-us" in low or low.endswith("en-us.hjson"):
                    lang = "en"
                else:
                    continue
                try:
                    parsed = parse_hjson(t.read_text(fn), file_prefix(fn))
                except Exception:
                    continue
                for full, value in parsed.items():
                    seg = full.split(".")
                    target = seg[1] if len(seg) > 2 and seg[0] == "Mods" else mod
                    display[lang][value].append((target, seg[-2]))
                    if lang == "zh":
                        nzh += 1
        log("%-34s textures=%-5d zhNames=%-5d" % (mod, ntex, nzh))
        del t
    return textures, display


def build_index(textures, display):
    def valid(pair):
        return pair[0] in textures and pair[1] in textures[pair[0]]

    zh = defaultdict(list)
    en = {}
    for name, pairs in display["zh"].items():
        for p in pairs:
            if valid(p) and p not in zh[name]:
                zh[name].append(p)
    for name, pairs in display["en"].items():
        for p in pairs:
            if valid(p):
                en[name] = p
                break
    return zh, en, textures


def load_cached():
    c = json.load(open(CACHE, encoding="utf-8"))
    return c["textures"], defaultdict(list, {k: [tuple(p) for p in v] for k, v in c["zh"].items()}), \
        {k: tuple(v) for k, v in c["en"].items()}


def strip_label(label):
    s = re.sub(r"[（(][^）)]*[）)]", "", label)
    s = re.sub(r"[【\[][^】\]]*[】\]]", "", s)
    s = s.replace("\u3000", " ")
    parts = re.split(r"\s*[/／、；;，,]\s*|\s*或\s*|\s+与\s*|\s*→\s*|\s*->\s*", s)
    out = []
    for p in parts:
        p = p.strip(" ·:：\"'")
        p = re.sub(r"^(备用|任意|可选|一套|带上|换上|主|副)", "", p)
        p = re.sub(r"(套装|(?<!手)套|盔甲|护甲| armour| armor)$", "", p).strip()
        if 1 < len(p) <= 30:
            out.append(p)
    return out or [s.strip()]


def lookup(cand, zh, en, textures):
    """Return ((mod, internal), how) or (None, reason)."""
    raw = cand
    cand = ALIASES.get(cand, cand)
    if raw in BLOCK or cand in BLOCK:
        return None, "blocked"
    for key in (raw, cand):
        if key in DIRECT:
            pair = DIRECT[key]
            if pair[0] in textures and pair[1] in textures[pair[0]]:
                return pair, "direct"
    hits = zh.get(cand)
    if hits:
        return tuple(hits[0]), "exact"
    norm = lambda x: re.sub(r"[\s·・\-—_'\"“”‘’]", "", x)
    for name, pairs in zh.items():
        if norm(name) == norm(cand):
            return tuple(pairs[0]), "exact-norm"
    if len(cand) < 2:
        return None, "too-short"
    pref = [n for n in zh if n.startswith(cand) and len(n) <= len(cand) + 8]
    if pref:
        def rank(n):
            if any(k in n for k in HEAD_PIECE):
                return 0
            if any(k in n for k in ("甲", "胄", "铠", "衣")):
                return 1
            return 2
        pref.sort(key=lambda n: (rank(n), len(n)))
        return tuple(zh[pref[0]][0]), "prefix:" + pref[0]
    if cand in en:
        return tuple(en[cand]), "english"
    return None, "no-match"


def main():
    os.makedirs(OUT, exist_ok=True)
    if "--cached" in sys.argv and os.path.exists(CACHE):
        textures, zh, en = load_cached()
        log("loaded cached index")
    else:
        textures, display = collect()
        zh, en, textures = build_index(textures, display)
    log("INDEX zhNames=%d enNames=%d modsWithTextures=%d" % (len(zh), len(en), len(textures)))

    labels = [l for l in open(LABELS_FILE, encoding="utf-8").read().splitlines() if l.strip()]
    if os.path.exists(KIT_FILE):
        labels += [k["cn"] for k in json.load(open(KIT_FILE, encoding="utf-8"))["kit"]]
    labels = list(dict.fromkeys(labels))
    item_map, used, missing, audit = {}, {}, [], []
    for label in labels:
        files = []
        for cand in strip_label(label):
            hit, how = lookup(cand, zh, en, textures)
            if not hit:
                continue
            if how.startswith("prefix:") or how == "english":
                audit.append("%-34s | %-28s | %s" % (label[:32], cand, how))
            key = tuple(hit)
            if key not in used:
                used[key] = "%s_%s.png" % key
            if used[key] not in files:
                files.append(used[key])
        if files:
            item_map[label] = files[:2]
        else:
            missing.append(label)
    log("LABELS %d  matched %d (%.1f%%)  icons %d  missing %d" %
        (len(labels), len(item_map), 100.0 * len(item_map) / max(1, len(labels)), len(used), len(missing)))

    by_mod = defaultdict(list)
    for (mod, internal), name in used.items():
        by_mod[mod].append((internal, name))
    paths = json.load(open(os.path.join(HERE, "_tmod_paths.json"), encoding="utf-8"))
    written = 0
    for mod, pairs in by_mod.items():
        t = TMod(paths[mod])
        for internal, name in pairs:
            try:
                open(os.path.join(OUT, name), "wb").write(rawimg_to_png(t.read(textures[mod][internal])))
                written += 1
            except Exception as exc:
                log("PNG FAIL", name, type(exc).__name__, str(exc)[:80])
        del t
    log("PNG written", written)

    json.dump(item_map, open(MAP_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(missing, open(MISSING_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("matched %d / %d, icons %d\n\nPREFIX / ENGLISH FALLBACK (audit):\n" %
                (len(item_map), len(labels), len(used)))
        f.write("\n".join(audit))
        f.write("\n\nNO LOCAL SPRITE (%d):\n" % len(missing))
        f.write("\n".join(missing))
    log("report ->", REPORT_FILE)


if __name__ == "__main__":
    main()
