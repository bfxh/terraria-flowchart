"""Extract icon.png / workshop art from local tModLoader .tmod files."""
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from tmod_paths import local_mods_dir, locate  # noqa: E402

ENABLED = os.path.join(local_mods_dir(), "enabled.json")
OUT = os.path.join(ROOT, "terraria-rogue-build", "assets", "icons")
PATHS_CACHE = os.path.join(HERE, "_tmod_paths.json")


def read_string(buf, pos):
    n = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return buf[pos:pos + n].decode("utf-8", "replace"), pos + n
        shift += 7


def parse_tmod(path):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 300 or data[:4] != b"TMOD":
        return None
    pos = 4
    _, pos = read_string(data, pos)          # tModLoader version
    pos += 20 + 256                          # hash + signature
    _data_len = struct.unpack_from("<i", data, pos)[0]
    pos += 4
    name, pos = read_string(data, pos)       # internal mod name
    version, pos = read_string(data, pos)
    count = struct.unpack_from("<i", data, pos)[0]
    pos += 4
    entries = []
    for _ in range(count):
        fn, pos = read_string(data, pos)
        length, clen = struct.unpack_from("<ii", data, pos)
        pos += 8
        entries.append((fn, length, clen))
    off = pos
    blobs = {}
    wanted = {"icon.png", "icon_small.png", "icon_workshop.rawimg"}
    for fn, length, clen in entries:
        if fn in wanted:
            blob = data[off:off + clen]
            if length != clen:
                for wb in (-15, 15):
                    try:
                        blob = zlib.decompress(blob, wb)
                        break
                    except zlib.error:
                        continue
            blobs[fn] = blob
        off += clen
    return {"name": name, "version": version, "blobs": blobs, "file": path}


def main():
    enabled = json.load(open(ENABLED, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(PATHS_CACHE):
        tmods = json.load(open(PATHS_CACHE, encoding="utf-8"))
    else:
        tmods, _ = locate()
        json.dump(tmods, open(PATHS_CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    found = {}
    for internal, p in tmods.items():
        try:
            parsed = parse_tmod(p)
        except Exception as exc:
            print("PARSE FAIL", p, exc)
            continue
        if parsed:
            parsed["file"] = p
            found[internal] = parsed
    report = []
    for internal in enabled:
        p = found.get(internal)
        if not p or "icon.png" not in p["blobs"]:
            report.append((internal, "NO ICON", p["version"] if p else "-"))
            continue
        with open(os.path.join(OUT, internal + ".png"), "wb") as f:
            f.write(p["blobs"]["icon.png"])
        extra = ""
        raw = p["blobs"].get("icon_workshop.rawimg")
        if raw and len(raw) > 12:
            _ver, w, h = struct.unpack_from("<iii", raw, 0)
            if 0 < w < 4096 and 0 < h < 4096 and len(raw) >= 12 + w * h * 4:
                try:
                    from PIL import Image
                    img = Image.frombytes("RGBA", (w, h), raw[12:12 + w * h * 4])
                    # rawimg stores BGRA on some versions; swap if alpha looks broken
                    b, g, r, a = img.split()[0:4] if img.mode == "RGBA" else (None,) * 4
                    img = Image.merge("RGBA", (r, g, b, a))
                    img.save(os.path.join(OUT, internal + "_workshop.png"))
                    extra = " +workshop-art(%dx%d)" % (w, h)
                except Exception as exc:
                    extra = " (rawimg skipped: %s)" % type(exc).__name__
        report.append((internal, "OK", p["version"] + extra))
    for r in report:
        print("%-36s %-8s %s" % r)
    print("total", len(report), "ok", sum(1 for r in report if r[1] == "OK"))


if __name__ == "__main__":
    main()
