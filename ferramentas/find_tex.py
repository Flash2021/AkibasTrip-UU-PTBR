"""Varre as entradas Phyre (RYHPT) do volume.dat procurando nomes de textura com palavras-chave.
Uso: find_tex.py volume.dat saida.tsv palavra1 palavra2 ...
Grava hash, tamanho e as strings ASCII encontradas que contêm as palavras."""
import sys, os, re, zlib
sys.path.insert(0, os.path.dirname(__file__))
from vol_tool import read_index

vol, out = sys.argv[1], sys.argv[2]
kws = [k.lower().encode() for k in sys.argv[3:]]
f, base, ents = read_index(vol)
o = open(out, 'w', encoding='utf-8')
n = 0
for e in ents:
    h, off, usz, flg, end, nlen = e
    f.seek(base + off)
    raw = f.read(min(end - off, 4 << 20))
    try:
        b = zlib.decompressobj().decompress(raw, 1 << 20) if flg & 8 else raw[:1 << 20]
    except Exception:
        continue
    if b[:5] != b'RYHPT':
        continue
    low = b.lower()
    if any(k in low for k in kws):
        strs = set(m.group().decode() for m in re.finditer(rb'[\x20-\x7e]{5,}', b) if any(k in m.group().lower() for k in kws))
        o.write(f'{h:08X}\t{usz}\t' + ' | '.join(sorted(strs))[:400] + '\n')
        n += 1
print('achados', n)
