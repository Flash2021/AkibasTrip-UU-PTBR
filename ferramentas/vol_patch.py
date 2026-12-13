"""Patch entries of Akiba's Trip U&U volume.dat in place (append + reindex).
- Backup: first `data_base` bytes (header+index) + original file length -> .bak file.
- Patch: each replaced file is zlib-compressed, appended at the end (0x800 aligned) and its index entry updated.
- Restore: write back header/index and truncate to original length.
Library + CLI:
  vol_patch.py backup  volume.dat backup.bin
  vol_patch.py restore volume.dat backup.bin
  vol_patch.py apply   volume.dat dir_with_HASH.bin_files
"""
import sys, os, struct, zlib

ALIGN = 0x800

def _index(f):
    f.seek(0)
    magic, n, n2, base, total = struct.unpack('>5I', f.read(20))
    assert magic == 0xFADEBABE, 'volume.dat invalido'
    ents = [list(struct.unpack('>6I', f.read(24))) for _ in range(n)]
    return n, n2, base, total, ents

def backup(vol, out):
    with open(vol, 'rb') as f:
        n, n2, base, total, ents = _index(f)
        f.seek(0); head = f.read(base)
        size = os.path.getsize(vol)
    with open(out, 'wb') as o:
        o.write(b'AKBK' + struct.pack('<QI', size, len(head)) + head)

def restore(vol, bak):
    b = open(bak, 'rb').read()
    assert b[:4] == b'AKBK'
    size, hl = struct.unpack_from('<QI', b, 4)
    head = b[16:16 + hl]
    with open(vol, 'r+b') as f:
        f.seek(0); f.write(head); f.truncate(size)

def apply(vol, replacements):
    """replacements: {hash(int): bytes}"""
    with open(vol, 'r+b') as f:
        n, n2, base, total, ents = _index(f)
        byhash = {e[0]: e for e in ents}
        f.seek(0, 2); end = f.tell()
        for h, data in replacements.items():
            e = byhash[h]
            comp = zlib.compress(data, 9)
            pos = (end + ALIGN - 1) // ALIGN * ALIGN
            f.seek(pos); f.write(comp)
            end = pos + len(comp)
            rel = pos - base
            e[1], e[2], e[3], e[4] = rel, len(data), 8, rel + len(comp)
        total = (end - base + ALIGN - 1) // ALIGN * ALIGN
        pad = base + total - end
        f.seek(end); f.write(b'\0' * pad)
        f.seek(0)
        f.write(struct.pack('>5I', 0xFADEBABE, n, n2, base, total))
        for e in ents: f.write(struct.pack('>6I', *e))

if __name__ == '__main__':
    cmd, vol = sys.argv[1], sys.argv[2]
    if cmd == 'backup': backup(vol, sys.argv[3])
    elif cmd == 'restore': restore(vol, sys.argv[3])
    elif cmd == 'apply':
        d = sys.argv[3]
        rep = {int(fn[:8], 16): open(os.path.join(d, fn), 'rb').read() for fn in os.listdir(d) if fn.endswith('.bin')}
        apply(vol, rep); print('aplicados', len(rep))
