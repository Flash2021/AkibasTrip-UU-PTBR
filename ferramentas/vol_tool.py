"""Akiba's Trip U&U (PC) volume.dat tool.
Format: BE header [magic FADEBABE][count][count][data_base][total]
        then count * 24-byte entries: [path_hash][offset rel. data_base][size][flags 8=zlib][end offset][path_len]
Usage:
  vol_tool.py classify volume.dat out.tsv
  vol_tool.py extract  volume.dat outdir [hash1 hash2 ...]   (no hashes = all non-phyre)
"""
import sys, struct, zlib, os, collections

def read_index(path):
    f = open(path, 'rb')
    magic, n, n2, base, total = struct.unpack('>5I', f.read(20))
    assert magic == 0xFADEBABE
    ents = [struct.unpack('>6I', f.read(24)) for _ in range(n)]
    return f, base, ents

def read_entry(f, base, e):
    h, off, usz, flg, end, nlen = e
    f.seek(base + off)
    b = f.read(end - off)
    if flg & 8:
        b = zlib.decompress(b)
    return b

def kind(b):
    if b[:5] == b'RYHPT': return 'phyre'
    if b[:4] == b'PEPD': return 'pepd'
    if b[:4] == b'OggS': return 'ogg'
    if b[:4] == b'RIFF': return 'riff'
    if b[:2] == b'//' : return 'csv_sjis'
    if b[12:16] and b[16:18] == b'c\x00': return 'table_c'
    try:
        b[:4096].decode('utf-8');
        if sum(32 <= c < 127 or c in (9, 10, 13) for c in b[:256]) > 200: return 'text'
    except Exception: pass
    return 'bin:' + b[:4].hex()

if __name__ == '__main__':
    cmd, vol = sys.argv[1], sys.argv[2]
    f, base, ents = read_index(vol)
    if cmd == 'classify':
        out = open(sys.argv[3], 'w', encoding='utf-8')
        cnt = collections.Counter()
        for e in ents:
            b = read_entry(f, base, e)
            k = kind(b)
            cnt[k if not k.startswith('bin') else 'bin'] += 1
            out.write(f'{e[0]:08X}\t{e[2]}\t{e[5]}\t{k}\n')
        print(cnt.most_common(40))
    elif cmd == 'extract':
        od = sys.argv[3]; os.makedirs(od, exist_ok=True)
        want = set(int(x, 16) for x in sys.argv[4:])
        for e in ents:
            if want and e[0] not in want: continue
            b = read_entry(f, base, e)
            if not want and kind(b) in ('phyre', 'pepd', 'ogg', 'riff'): continue
            open(os.path.join(od, f'{e[0]:08X}.bin'), 'wb').write(b)
