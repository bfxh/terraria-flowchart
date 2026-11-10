"""One-off: cache the name/texture index and suggest fixes for unmatched page labels."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from extract_item_icons import collect, build_index, strip_label, ALIASES, lookup  # noqa: E402

CACHE = os.path.join(HERE, "_name_index.json")

textures, display = collect()
zh, en = build_index(textures, display)
json.dump({
    "textures": textures,
    "zh": {k: v for k, v in zh.items()},
    "en": {k: v for k, v in en.items()},
}, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)

labels = [l for l in open(os.path.join(HERE, "_item_labels.txt"), encoding="utf-8").read().splitlines() if l.strip()]
unmatched = [l for l in labels if not any(lookup(c, zh, en) for c in strip_label(l))]

names = list(zh)


def score(a, b):
    """shared Chinese bigram count, normalised."""
    ga = {a[i:i + 2] for i in range(len(a) - 1)} if len(a) > 1 else {a}
    gb = {b[i:i + 2] for i in range(len(b) - 1)} if len(b) > 1 else {b}
    if not ga or not gb:
        return 0
    return len(ga & gb) / min(len(ga), len(gb))


out = []
for label in unmatched:
    for cand in strip_label(label):
        cand = ALIASES.get(cand, cand)
        scored = sorted(((score(cand, n), n) for n in names), key=lambda x: -x[0])[:3]
        scored = [(s, n) for s, n in scored if s > 0]
        if not scored:
            out.append("%-32s -> (no similar name)" % cand)
        else:
            out.append("%-32s -> %s" % (cand, " | ".join(
                "%s[%s]" % (n, zh[n][0][1]) for _, n in scored)))
print("\n".join(out))
print("\nCACHE SAVED", CACHE, "zh", len(zh), "textures", sum(len(v) for v in textures.values()))
