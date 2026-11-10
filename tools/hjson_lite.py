"""Tiny indentation-based HJSON reader for tModLoader localization files.

Handles: nested `Key: { ... }`, `Key: value`, `Key: "quoted"`,
triple-quoted multiline strings, // and # comments, and {$...} references
(left as-is). Good enough for extracting DisplayName / Tooltip trees.
"""
import re


def parse(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    root = {}
    stack = [(-1, root)]
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        i += 1
        if not stripped or stripped.startswith("//") or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip("\t "))
        # triple-quoted value possibly on the following line(s)
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*:\s*(.*)$", stripped)
        if not m:
            continue
        key, rest = m.group(1), m.group(2).strip()
        # `Tooltip:` with the triple-quoted block starting on the next line
        if not rest:
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith(("'''", '"""')):
                rest = lines[j].strip()
                i = j + 1
        if rest.startswith("'''") or rest.startswith('"""'):
            quote = rest[:3]
            buf = []
            if rest.count(quote) >= 2:
                buf.append(rest[3:rest.rfind(quote)])
            else:
                buf.append(rest[3:])
                while i < len(lines):
                    ln = lines[i]
                    i += 1
                    if quote in ln:
                        buf.append(ln[:ln.index(quote)])
                        break
                    buf.append(ln.strip("\r"))
            val = "\n".join(buf).strip("\n")
        elif rest.startswith("{"):
            val = {}
        elif rest.startswith("[") and rest.endswith("]"):
            val = rest
        else:
            val = rest.strip('"').strip()
            val = re.sub(r"\s+//.*$", "", val).strip()
            val = re.sub(r"\s+#.*$", "", val).strip()
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        parent[key] = val
        if isinstance(val, dict):
            stack.append((indent, val))
    return root


def flatten(node, prefix=""):
    out = {}
    for k, v in node.items():
        p = prefix + "." + k if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, p))
        else:
            out[p] = v
    return out
