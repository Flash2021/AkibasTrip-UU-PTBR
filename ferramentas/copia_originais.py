"""Prepara backup/ e extraido/ a partir do jogo da Steam (Akiba's Trip: Undead & Undressed), conferindo o SHA-1:
- backup/volume_indice_original.bak: índice ORIGINAL do volume.dat (de <jogo>/PTBR_Traducao/indice_original.bak, guardado
  pelo instalador, ou do próprio volume.dat se o jogo estiver sem a tradução); SHA-1 em ferramentas/indice_original.sha1;
- extraido/<HASH>.bin: os 4.790 arquivos originais (textos, cenas, texturas) que as ferramentas leem, tirados do volume.dat
  pelo índice original; lista e SHA-1 em ferramentas/extraido.sha1;
- analise/texturas_png: as texturas de interface originais em PNG (export_tex.py, lista em ferramentas/texturas_us.tsv).
Precisa de Pillow (rode com o mesmo Python do build_texturas.py).
Uso: python ferramentas/copia_originais.py "<pasta do jogo>"
     (ex.: "C:/Program Files (x86)/Steam/steamapps/common/Akiba's Trip Undead & Undressed")"""
import os, sys, struct, zlib, hashlib
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2: sys.exit(__doc__)
J = sys.argv[1]; vol = os.path.join(J, 'volume.dat')
sha = lambda b: hashlib.sha1(b).hexdigest()
esp_bak = open(os.path.join(P, 'ferramentas', 'indice_original.sha1')).read().split()[0]
bak = None
gb = os.path.join(J, 'PTBR_Traducao', 'indice_original.bak')
if os.path.exists(gb) and sha(open(gb, 'rb').read()) == esp_bak: bak = open(gb, 'rb').read()
else:
    with open(vol, 'rb') as f:
        magic, n, n2, base, total = struct.unpack('>5I', f.read(20)); f.seek(0); head = f.read(base)
    b = b'AKBK' + struct.pack('<QI', os.path.getsize(vol), len(head)) + head
    if sha(b) == esp_bak: bak = b
if bak is None: sys.exit('O volume.dat não é o original esperado e não há PTBR_Traducao/indice_original.bak válido. Verifique os arquivos na Steam.')
os.makedirs(os.path.join(P, 'backup'), exist_ok=True)
open(os.path.join(P, 'backup', 'volume_indice_original.bak'), 'wb').write(bak); print('ok índice original')
size, hl = struct.unpack_from('<QI', bak, 4); head = bak[16:16 + hl]
magic, n, n2, base, total = struct.unpack_from('>5I', head, 0)
ents = {}
for i in range(n):
    e = struct.unpack_from('>6I', head, 20 + i * 24); ents[e[0]] = e
E = os.path.join(P, 'extraido'); os.makedirs(E, exist_ok=True); ok = ruim = 0
with open(vol, 'rb') as v:
    for l in open(os.path.join(P, 'ferramentas', 'extraido.sha1'), encoding='utf-8'):
        h, nome = l.split(None, 1); nome = nome.strip(); e = ents.get(int(nome[:8], 16))
        if not e: print('não está no índice:', nome); ruim += 1; continue
        v.seek(base + e[1]); d = v.read(e[4] - e[1])
        if e[3] & 8: d = zlib.decompress(d)
        if sha(d) != h: print('DIFERENTE do original:', nome); ruim += 1; continue
        open(os.path.join(E, nome), 'wb').write(d); ok += 1
print('extraídos', ok, 'de', ok + ruim)
# texturas de interface originais em PNG (entrada do build_texturas.py): analise/texturas_png
import subprocess
T = os.path.join(P, 'analise', 'texturas_png'); X = os.path.join(P, 'ferramentas', 'export_tex.py'); L = os.path.join(P, 'ferramentas', 'texturas_us.tsv')
B = os.path.join(P, 'backup', 'volume_indice_original.bak')
subprocess.run([sys.executable, X, vol, L, T, '--indice', B], check=True)
sys.exit(1 if ruim else 0)
