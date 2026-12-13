"""Monta o pacote do instalador: instalador/payload/payload.bin
Formato (little-endian): 'AKPT' u32 versão=1, u32 qtd; por arquivo: u32 hash, u32 tamanho, u32 tam_zlib,
20 bytes SHA-1 dos bytes ORIGINAIS armazenados no volume.dat (para conferir a versão do jogo), dados zlib.
As impressões digitais vêm do índice original (backup/volume_indice_original.bak) + volume.dat do jogo
(os dados originais continuam no arquivo, o patch só acrescenta no fim).
Uso: build_instalador.py "<caminho do volume.dat>"
"""
import sys, os, struct, zlib, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vol = sys.argv[1]
b = open(os.path.join(ROOT, 'backup', 'volume_indice_original.bak'), 'rb').read()
assert b[:4] == b'AKBK'
size, hl = struct.unpack_from('<QI', b, 4)
head = b[16:16 + hl]
magic, n, n2, base, total = struct.unpack_from('>5I', head, 0)
assert magic == 0xFADEBABE
ents = {}
for i in range(n):
    e = struct.unpack_from('>6I', head, 20 + i * 24); ents[e[0]] = e
pdir = os.path.join(ROOT, 'build', 'patch')
arqs = sorted(f for f in os.listdir(pdir) if f.endswith('.bin'))
out_dir = os.path.join(ROOT, 'instalador', 'payload'); os.makedirs(out_dir, exist_ok=True)
with open(vol, 'rb') as v, open(os.path.join(out_dir, 'payload.bin'), 'wb') as o:
    o.write(b'AKPT' + struct.pack('<II', 1, len(arqs)))
    for fn in arqs:
        h = int(fn[:8], 16); e = ents[h]
        v.seek(base + e[1]); orig = v.read(e[4] - e[1])
        assert len(orig) == e[4] - e[1] and base + e[4] <= size
        data = open(os.path.join(pdir, fn), 'rb').read()
        comp = zlib.compress(data, 9)
        o.write(struct.pack('<III', h, len(data), len(comp)) + hashlib.sha1(orig).digest() + comp)
print('arquivos', len(arqs), 'payload', os.path.getsize(os.path.join(out_dir, 'payload.bin')), 'bytes')
