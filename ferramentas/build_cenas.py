"""Reconstrói arquivos de cena (formato Acquire: 16B cabeçalho, registros de 0x50, pool UTF-16LE)
com o texto traduzido e grava em build/patch/HASH.bin (para vol_patch.py apply).

Traduções: traducao/cenas/pt/*.tsv  com linhas  ARQUIVO_US<TAB>idx<TAB>PT   (idx = ordem da fala no arquivo,
igual à de dados/cenas.json; '\\n' = quebra de linha). Linhas começando com # são ignoradas.
Uso: build_cenas.py extraido_dir traducao/cenas/pt build/patch
"""
import sys, os, struct, glob, collections
sys.path.insert(0, os.path.dirname(__file__))
from scenes import parse, text_refs, REC

def rebuild(b, trans):
    """trans: dict idx->texto (idx na ordem de text_refs, como em cenas.json)."""
    n, pool, recs, s_at = parse(b)
    head = bytearray(b[:pool])
    newpool = bytearray()
    cache = {}
    k = 0
    for r, w in enumerate(recs):
        for i in text_refs(w):
            if w[i] == 0xFFFF:
                continue
            txt = trans.get(k, s_at(w[i]))
            k += 1
            if txt not in cache:
                cache[txt] = len(newpool)
                newpool += txt.encode('utf-16le') + b'\0\0'
            off = cache[txt]
            if off > 0xFFFE:
                raise ValueError('pool > 64KB')
            struct.pack_into('<H', head, 16 + r * REC + i * 2, off)
    return bytes(head) + bytes(newpool), k

def load(pt_dir):
    t = collections.defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(pt_dir, '*.tsv'))):
        for ln, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l or l.startswith('#'):
                continue
            fn, idx, txt = l.split('\t', 2)
            t[fn][int(idx)] = txt.replace('\\n', '\n')
    return t

if __name__ == '__main__':
    ext, pt_dir, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    t = load(pt_dir)
    tot = 0
    for fn, tr in t.items():
        b = open(os.path.join(ext, fn), 'rb').read()
        nb, k = rebuild(b, tr)
        bad = [i for i in tr if i >= k]
        if bad:
            print('AVISO', fn, 'índices fora do arquivo', bad[:5])
        open(os.path.join(out, fn), 'wb').write(nb)
        tot += len(tr)
    print('cenas', len(t), 'falas', tot)
