"""TaskChangeText-style table: [u32 n] then 12-byte entries (offset, bytelen, flag) starting at +4; UTF-16LE.
Scans all extracted files for this layout. Usage: tasktext.py extracted_dir out.json"""
import sys, os, struct, json
sys.path.insert(0, os.path.dirname(__file__))
from scenes import lang_of

def parse(b):
    if len(b) < 32: return None
    n = struct.unpack_from('<I', b, 0)[0]
    if not (1 <= n <= 100000) or 4 + (n + 1) * 12 > len(b): return None
    ents = [struct.unpack_from('<III', b, 4 + i * 12) for i in range(n + 1)]
    data_start = 4 + (n + 1) * 12
    out = []
    for off, ln, fl in ents:
        if off == 0 and ln == 0: out.append(None); continue
        if off < data_start - 12 or off + ln > len(b) or ln % 2: return None
        out.append(b[off:off+ln].decode('utf-16le', errors='strict').rstrip('\0'))
    if sum(1 for s in out if s) < n * 0.5: return None
    return out

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d, o = sys.argv[1], sys.argv[2]
    res = []
    for fn in sorted(os.listdir(d)):
        b = open(os.path.join(d, fn), 'rb').read()
        try: r = parse(b)
        except Exception: r = None
        if r:
            res.append({'file': fn, 'count': len(r), 'lang': lang_of(''.join(s for s in r[:500] if s)), 'strings': r})
            print(fn, len(r), res[-1]['lang'], [s[:40] for s in r[1:4] if s])
    json.dump(res, open(o, 'w', encoding='utf-8'), ensure_ascii=False)

