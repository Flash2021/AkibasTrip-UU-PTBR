"""Parse Acquire scene script files (header 16B, count at +12, 0x50-byte records, UTF-16LE pool).
Groups language variants of the same scene by structural signature.
Usage: scenes.py extracted_dir out.json
"""
import sys, os, struct, json, hashlib, re, collections

REC = 0x50

def parse(b):
    if len(b) < 16 or b[:12] != b'\0' * 12: return None
    n = struct.unpack_from('<I', b, 12)[0]
    pool = 16 + n * REC
    if n == 0 or pool > len(b): return None
    recs = []
    for i in range(n):
        w = list(struct.unpack_from('<40H', b, 16 + i * REC))
        if w[0] != 0x63: return None
        recs.append(w)
    def s_at(off):
        o = pool + off
        e = o
        while e + 1 < len(b) and b[e:e+2] != b'\0\0': e += 2
        return b[o:e].decode('utf-16le', errors='replace')
    return n, pool, recs, s_at

def lang_of(text):
    if re.search(r'[぀-ヿ]', text): return 'jp'
    if re.search(r'[가-힯]', text): return 'kr'
    if re.search(r'[一-鿿]', text): return 'zh'
    return 'us'

def text_refs(w):
    """Return list of (word index) holding string offsets for this record type."""
    t = w[1]
    if t == 1: return [16]
    if t == 2:  # choice: question + options at 16, 20.. until 0
        idx = [16] + [i for i in range(20, 23) if w[i] or i == 20]
        return idx
    return []

if __name__ == '__main__':
    d, out = sys.argv[1], sys.argv[2]
    groups = collections.defaultdict(list)
    for fn in sorted(os.listdir(d)):
        b = open(os.path.join(d, fn), 'rb').read()
        p = parse(b)
        if not p: continue
        n, pool, recs, s_at = p
        sig_parts = []
        for w in recs:
            ww = list(w)
            for i in text_refs(w): ww[i] = 0
            sig_parts.append(tuple(ww))
        sig = hashlib.md5(repr(sig_parts).encode()).hexdigest()
        lines = []
        alltext = ''
        for k, w in enumerate(recs):
            for i in text_refs(w):
                if w[i] == 0xFFFF: continue
                s = s_at(w[i]); alltext += s
                lines.append({'rec': k, 'type': w[1], 'speaker': w[2], 'face': w[3], 'voice': w[17] if w[1] == 1 else None, 'slot': i, 'text': s})
        groups[sig].append({'file': fn, 'lang': lang_of(alltext), 'lines': lines})
    res = []
    for sig, vs in groups.items():
        res.append({'sig': sig, 'variants': vs})
    json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    langs = collections.Counter(tuple(sorted(v['lang'] for v in g['variants'])) for g in res)
    print('scene groups', len(res)); print(langs.most_common(15))
