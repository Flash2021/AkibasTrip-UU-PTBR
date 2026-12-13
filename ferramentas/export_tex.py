"""Exporta texturas de UI (versão US) do volume.dat para PNG desvirado (como aparecem no jogo).
Uso: export_tex.py volume.dat analise/texturas_us.tsv saida_dir [eventos]   (com "eventos": só as 13_event)"""
import sys, os, io, re
sys.path.insert(0, os.path.dirname(__file__))
from vol_tool import read_index, read_entry
from phyre_tex import dims, dds_header
from PIL import Image, ImageOps

vol, lst, out = sys.argv[1:4]
so_eventos = len(sys.argv) > 4 and sys.argv[4] == 'eventos'   # só as 13_event
so_eventos = len(sys.argv) > 4 and sys.argv[4] == 'eventos'
os.makedirs(out, exist_ok=True)
want = {}
for l in open(lst, encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    m = re.search(r'UIEditor_US/([^|]+?)\.dds', p[2])
    if m and m.group(1).startswith('13_event') == so_eventos:
        want[int(p[0], 16)] = m.group(1).split('/')[0] + '__' + m.group(1).split('/')[-1]
f, base, ents = read_index(vol)
idx = open(os.path.join(out, 'indice.tsv'), 'w', encoding='utf-8')
for e in ents:
    if e[0] not in want: continue
    b = read_entry(f, base, e)
    open(os.path.join(out, f'{e[0]:08X}.phyre'), 'wb').write(b)
    try:
        w, h, hdr = dims(b)
        im = ImageOps.flip(Image.open(io.BytesIO(dds_header(w, h) + b[hdr:])).convert('RGBA'))
        name = f'{e[0]:08X}_{want[e[0]]}.png'
        im.save(os.path.join(out, name))
        idx.write(f'{e[0]:08X}\t{w}x{h}\t{name}\n')
    except Exception as ex:
        idx.write(f'{e[0]:08X}\tERRO {ex}\t{want[e[0]]}\n')
print('ok', len(want))
