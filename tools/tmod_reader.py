"""Minimal reader for tModLoader .tmod archives (2026.x format).

File layout:
  "TMOD" | 7-bit string tML version | 20-byte hash | 256-byte signature
  | int32 dataLength | 7-bit string modName | 7-bit string modVersion
  | int32 fileCount | [7-bit string path | int32 length | int32 compressedLength] * N
  | concatenated blobs (zlib when compressedLength != length)
"""
import struct
import zlib

MAGIC = b"TMOD"


def _read_string(buf, pos):
    n = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return buf[pos:pos + n].decode("utf-8", "replace"), pos + n
        shift += 7


def _inflate(blob):
    for wb in (-15, 15, 47):
        try:
            return zlib.decompress(blob, wb)
        except zlib.error:
            continue
    raise ValueError("cannot inflate blob")


class TMod:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.data = f.read()
        d = self.data
        if len(d) < 300 or d[:4] != MAGIC:
            raise ValueError("not a .tmod file: " + path)
        pos = 4
        self.tml_version, pos = _read_string(d, pos)
        pos += 20 + 256                       # hash + signature
        self.data_length = struct.unpack_from("<i", d, pos)[0]
        pos += 4
        self.name, pos = _read_string(d, pos)
        self.version, pos = _read_string(d, pos)
        count = struct.unpack_from("<i", d, pos)[0]
        pos += 4
        self.entries = {}
        order = []
        for _ in range(count):
            fn, pos = _read_string(d, pos)
            length, clen = struct.unpack_from("<ii", d, pos)
            pos += 8
            self.entries[fn] = (length, clen, 0)
            order.append(fn)
        off = pos
        for fn in order:
            length, clen, _ = self.entries[fn]
            self.entries[fn] = (length, clen, off)
            off += clen
        self.data_start = pos
        self.path = path

    def names(self):
        return self.entries.keys()

    def has(self, fn):
        return fn in self.entries

    def read(self, fn):
        length, clen, off = self.entries[fn]
        blob = self.data[off:off + clen]
        if length != clen:
            blob = _inflate(blob)
        if len(blob) != length:
            raise ValueError("size mismatch for %s (%d != %d)" % (fn, len(blob), length))
        return blob

    def read_text(self, fn, encoding="utf-8-sig"):
        return self.read(fn).decode(encoding, "replace")


def rawimg_to_png(blob):
    """Convert a tML .rawimg (int32 version, int32 w, int32 h, BGRA pixels) to PNG bytes."""
    from PIL import Image
    import io

    if len(blob) < 12:
        raise ValueError("rawimg too short")
    _ver, w, h = struct.unpack_from("<iii", blob, 0)
    need = 12 + w * h * 4
    if not (0 < w < 4096 and 0 < h < 4096) or len(blob) < need:
        raise ValueError("bad rawimg dims %dx%d len=%d" % (w, h, len(blob)))
    img = Image.frombytes("RGBA", (w, h), blob[12:need])
    b, g, r, a = img.split()
    img = Image.merge("RGBA", (r, g, b, a))
    out = io.BytesIO()
    img.save(out, format="PNG", optimize=True)
    return out.getvalue()
