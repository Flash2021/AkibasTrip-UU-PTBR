"""Read/write helpers for the three text formats. Each writer must round-trip byte-identical."""
import struct

def _cstr16(b, o):
    e = o
    while b[e:e+2] != b'\0\0': e += 2
    return b[o:e].decode('utf-16le')

# ---- gametext: [u32 n][u32 8][n * u32 off(rel +8)][UTF-16 strings] ----
def read_gametext(b):
    n, x = struct.unpack_from('<II', b, 0)
    offs = struct.unpack_from(f'<{n}I', b, 8)
    return x, [_cstr16(b, o + 8) for o in offs], offs

def write_gametext(x, strings, orig_offs=None):
    """orig_offs: offsets of the original file; entries that shared an offset keep sharing it."""
    n = len(strings)
    head = 8 + n * 4
    pool = bytearray(); offs = []; seen = {}
    for i, s in enumerate(strings):
        key = orig_offs[i] if orig_offs else None
        if key is not None and key in seen: offs.append(seen[key]); continue
        o = head + len(pool) - 8
        if key is not None: seen[key] = o
        offs.append(o)
        pool += s.encode('utf-16le') + b'\0\0'
    return struct.pack('<II', n, x) + struct.pack(f'<{n}I', *offs) + bytes(pool)

# ---- task text: [u32 n][(n+1) * (off, len, flag)][UTF-16 data] ----
def read_task(b):
    n = struct.unpack_from('<I', b, 0)[0]
    ents = [struct.unpack_from('<III', b, 4 + i * 12) for i in range(n + 1)]
    out = []
    for off, ln, fl in ents:
        out.append(None if (off == 0 and ln == 0) else (b[off:off+ln].decode('utf-16le'), fl))
    return n, out

def write_task(n, items):
    head = 4 + (n + 1) * 12
    pool = bytearray(); ents = []
    for it in items:
        if it is None: ents.append((0, 0, 0)); continue
        s, fl = it
        raw = s.encode('utf-16le')
        ents.append((head + len(pool), len(raw), fl))
        pool += raw
    out = struct.pack('<I', n) + b''.join(struct.pack('<III', *e) for e in ents)
    return out + bytes(pool)

# ---- scenes: 16B header (n at +12), n * 0x50 records (u16 words), UTF-16 pool; text refs are pool byte offsets ----
def read_scene(b):
    n = struct.unpack_from('<I', b, 12)[0]
    pool = 16 + n * 0x50
    recs = [list(struct.unpack_from('<40H', b, 16 + i * 0x50)) for i in range(n)]
    return b[:16], recs, pool, b

def text_slots(w):
    if w[1] == 1: return [16]
    if w[1] == 2: return [16] + [i for i in range(20, 23) if w[i] or i == 20]
    return []

