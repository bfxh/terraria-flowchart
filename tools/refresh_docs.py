"""Refresh README.md's auto-generated Mod version table from local data.

The version numbers come from expansion_kit.json, which build_expansion.py fills
by reading each installed .tmod header. Run after any Mod update:

    python tools/build_expansion.py
    python tools/refresh_docs.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
README = os.path.join(ROOT, "README.md")
KIT = os.path.join(HERE, "expansion_kit.json")
AUX = os.path.join(HERE, "aux_bugs.json")

ORDER = ["核心内容", "扩展内容", "联动 DLC", "音画", "外观", "汉化", "前置库", "辅助"]
START = "<!-- AUTO:VERSION_TABLE -->"
END = "<!-- /AUTO:VERSION_TABLE -->"


def esc(text):
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def aux_section(aux):
    """Render the auto-generated part of docs/aux-mods-and-bugs.md."""
    groups = aux["auxGroups"]
    bugs = aux["bugs"]
    count = sum(len(g["items"]) for g in groups)
    out = ["### 辅助 Mod 分组（%d 组 / %d 件，全部带版本）" % (len(groups), count), ""]
    for i, g in enumerate(groups, 1):
        out += [
            "#### %d. %s（%d 件）" % (i, g["title"], len(g["items"])), "",
            "> " + g["desc"], "",
            "| 内部名 | 中文名 | 版本 | 为什么会影响伤害 |",
            "| --- | --- | --- | --- |",
        ]
        for it in g["items"]:
            out.append("| `%s` | %s | **`%s`** | %s |" % (
                esc(it["id"]), esc(it["cn"]), esc(it["v"]), esc(it.get("why") or "—")))
        out.append("")
    out += ["### 高伤害 / 机制利用登记表（%d 条）" % len(bugs), ""]
    for b in bugs:
        out += [
            "#### %s · %s" % (b["id"], b["name"]), "",
            "- **锁定版本**：`%s`" % b["version"],
            "- **涉及 Mod**：%s" % " · ".join("`%s`" % m for m in b["mods"]),
            "- **状态**：%s ｜ **可信度**：%s" % (b["status"], b["confidence"]),
            "- **适用流派 / 影响级别**：%s / %s" % (b["flow"], b["level"]),
            "- **触发条件**：%s" % b["trigger"],
            "- **效果**：%s" % b["effect"],
            "- **出处**：%s" % b["source"],
            "- **本机（灾厄 2.2.4）**：%s" % b["local"], "",
        ]
    out += ["### 验证步骤", ""]
    out += ["%d. %s" % (i, v) for i, v in enumerate(aux["verify"], 1)]
    return "\n".join(out)


def main():
    mods = json.load(open(KIT, encoding="utf-8"))["mods"]
    env = json.load(open(AUX, encoding="utf-8"))["env"]
    missing_ver = [m["id"] for m in mods if not m.get("ver")]
    if missing_ver:
        raise SystemExit("Mods without a version: " + ", ".join(missing_ver))

    rank = {c: i for i, c in enumerate(ORDER)}
    mods = sorted(mods, key=lambda m: (rank.get(m["cat"], 99), m["id"].lower()))

    lines = [
        "| # | 内部名（内部 ID） | 中文名 | 版本 | 类别 | 对盗贼流程的作用 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for i, m in enumerate(mods, 1):
        lines.append("| %d | `%s` | %s | **`%s`** | %s | %s |" % (
            i, esc(m["id"]), esc(m["cn"]), esc(m["ver"]),
            esc(m["cat"]), esc(m.get("role", ""))))
    table = "\n".join(lines)
    table += "\n\n> 合计 **%d** 个 Mod · 游戏 **%s** · 平台 **%s** · 快照 **%s**。" % (
        len(mods), env["game"], env["platform"].split(" ")[0] + " " + env["platform"].split(" ")[1],
        env["generated"])

    doc = open(README, encoding="utf-8").read()
    if START not in doc or END not in doc:
        raise SystemExit("README markers missing; refusing to rewrite")
    doc = re.sub(re.escape(START) + r".*?" + re.escape(END),
                 START + "\n" + table + "\n" + END, doc, count=1, flags=re.S)
    open(README, "w", encoding="utf-8", newline="\n").write(doc)

    # same source of truth for the long-form bug register
    aux = json.load(open(AUX, encoding="utf-8"))
    bad = [b["id"] for b in aux["bugs"] if not b.get("version") or not b.get("mods")]
    if bad:
        raise SystemExit("Bug entries without a version/mod: " + ", ".join(bad))
    doc_path = os.path.join(ROOT, "docs", "aux-mods-and-bugs.md")
    auxdoc = open(doc_path, encoding="utf-8").read()
    a_start, a_end = "<!-- AUTO:AUX_DOC -->", "<!-- /AUTO:AUX_DOC -->"
    if a_start not in auxdoc or a_end not in auxdoc:
        raise SystemExit("aux doc markers missing; refusing to rewrite")
    body = aux_section(aux)
    auxdoc = re.sub(re.escape(a_start) + r".*?" + re.escape(a_end),
                    a_start + "\n" + body + "\n" + a_end, auxdoc, count=1, flags=re.S)
    open(doc_path, "w", encoding="utf-8", newline="\n").write(auxdoc)

    print("README version table refreshed: %d mods, 0 missing versions" % len(mods))
    print("aux doc refreshed: %d mod groups, %d bugs, all versioned" %
          (len(aux["auxGroups"]), len(aux["bugs"])))


if __name__ == "__main__":
    main()
