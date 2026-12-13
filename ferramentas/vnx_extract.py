"""Extract entries from the BRFlag 'SETUP DATA BEGIN / VNX+' installer payload.
Derives XOR keystream from a known-plaintext pair, then decrypts all entries."""
import sys, os, struct, hashlib
inst, game, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inst, 'rb').read()
entries = [  # (name, name_offset) from vnx_walk
    ('AkibaUU.exe', 1110046), ('BRFlag.dll', 6233460), ('Cache.srl', 8940448),
    ('setup_banner.png', 12869480), ('setup_config.ini', 12905646), ('SRL.ini', 12905821),
    ('SRLx32.dll', 12908268)]
parsed = []
for name, off in entries:
    assert data[off:off+len(name)] == name.encode(), (name, data[off:off+len(name)+2])
    p = off + len(name) + 1
    size = struct.unpack_from('<I', data, p)[0]
    p += 12
    parsed.append((name, p, size))
    print(name, 'data@', p, 'size', size)

def ks_from(name):
    n, p, s = next(x for x in parsed if x[0] == name)
    plain = open(os.path.join(game, name), 'rb').read()
    assert len(plain) == s, (name, len(plain), s)
    return bytes(a ^ b for a, b in zip(data[p:p+s], plain))

ks = {n: ks_from(n) for n in ('BRFlag.dll', 'SRLx32.dll', 'Cache.srl', 'SRL.ini')}
for n, k in ks.items():
    # find period
    per = None
    for L in range(1, 4097):
        if k[:min(len(k), 65536)] == (k[:L] * (65536 // L + 2))[:min(len(k), 65536)]:
            per = L; break
    print(n, 'keystream head', k[:16].hex(), 'period', per)
    ks[n] = (k, per)

# pick shortest consistent key
k, per = ks['SRL.ini'] if ks['SRL.ini'][1] else ks['BRFlag.dll']
key = k[:per] if per else None
print('key len', per, key.hex() if key else None)
os.makedirs(out, exist_ok=True)
for name, p, s in parsed:
    enc = data[p:p+s]
    if key:
        dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(enc))
    else:
        dec = enc
    open(os.path.join(out, name), 'wb').write(dec)
    print(f'{name:20} {s:>9}  sha256={hashlib.sha256(dec).hexdigest()[:16]} head={dec[:8]}')
