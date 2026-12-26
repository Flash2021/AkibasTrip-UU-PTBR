"""Exporta texturas de UI (versão US) do volume.dat para PNG desvirado (como aparecem no jogo).
Uso: export_tex.py volume.dat analise/texturas_us.tsv saida_dir [eventos] [--indice backup/volume_indice_original.bak]   (com "eventos": só as 13_event)"""
import sys, os, io, re
sys.path.insert(0, os.path.dirname(__file__))
from vol_tool import read_index, read_entry
from phyre_tex import dims, dds_header
from PIL import Image, ImageOps

vol, lst, out = sys.argv[1:4]
so_eventos = 'eventos' in sys.argv[4:]   # só as 13_event
os.makedirs(out, exist_ok=True)
want = {}
for l in open(lst, encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    m = re.search(r'UIEditor_US/([^|]+?)\.dds', p[2])
    if m and m.group(1).startswith('13_event') == so_eventos:
        want[int(p[0], 16)] = m.group(1).split('/')[0] + '__' + m.group(1).split('/')[-1]
if '--indice' in sys.argv:   # índice original guardado (AKBK): lê os originais mesmo com o jogo já traduzido
    import struct
    bk = open(sys.argv[sys.argv.index('--indice') + 1], 'rb').read(); assert bk[:4] == b'AKBK'
    hl = struct.unpack_from('<QI', bk, 4)[1]; head = bk[16:16 + hl]
    _, n, _, base, _ = struct.unpack_from('>5I', head, 0)
    ents = [struct.unpack_from('>6I', head, 20 + i * 24) for i in range(n)]; f = open(vol, 'rb')
else:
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
