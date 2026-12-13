"""Detect string tables: [u32 count][u32 x][count * u32 offsets (relative to +8) -> UTF-16LE NUL-terminated strings].
Groups language variants (same count) and writes JSON.
Usage: tables.py extracted_dir out.json
"""
import sys, os, struct, json, re, collections
sys.path.insert(0, os.path.dirname(__file__))
from scenes import lang_of

def parse_table(b):
    if len(b) < 16: return None
    n, x = struct.unpack_from('<II', b, 0)
    if n == 0 or n > 200000 or 8 + n * 4 > len(b): return None
    offs = [o + 8 for o in struct.unpack_from(f'<{n}I', b, 8)]
    hdr_end = 8 + n * 4
    if not all(hdr_end <= o < len(b) for o in offs): return None
    out = []
    for o in offs:
        e = o
        while e + 1 < len(b) and b[e:e+2] != b'\0\0': e += 2
        try: out.append(b[o:e].decode('utf-16le'))
        except UnicodeDecodeError: return None
    return x, out

if __name__ == '__main__':
    d, outp = sys.argv[1], sys.argv[2]
    found = []
    for fn in sorted(os.listdir(d)):
        b = open(os.path.join(d, fn), 'rb').read()
        r = parse_table(b)
        if not r: continue
        x, strs = r
        txt = ''.join(strs[:3000])
        found.append({'file': fn, 'x': x, 'count': len(strs), 'lang': lang_of(txt), 'strings': strs})
    groups = collections.defaultdict(list)
    for t in found: groups[(t['count'], t['x'])].append(t)
    res = [{'count': k[0], 'x': k[1], 'variants': v} for k, v in groups.items()]
    json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False)
    for g in sorted(res, key=lambda g: -g['count']):
        us = [v for v in g['variants'] if v['lang'] == 'us']
        sample = (us[0] if us else g['variants'][0])['strings'][:3]
        print(g['count'], g['x'], [(v['file'], v['lang']) for v in g['variants']], [s[:40] for s in sample])

