import sys, struct, collections
path = sys.argv[1]
f = open(path, 'rb')
hdr = f.read(20)
magic, n1, n2, data_start, total = struct.unpack('>5I', hdr)
print(hex(magic), n1, n2, hex(data_start), hex(total))
raw = f.read(n1 * 24)
ents = [struct.unpack_from('>6I', raw, i * 24) for i in range(n1)]
for e in ents[:12]:
    print(' '.join(f'{x:08X}' for x in e))
# field stats
for k in range(6):
    vals = [e[k] for e in ents]
    print('field', k, 'min', hex(min(vals)), 'max', hex(max(vals)), 'distinct', len(set(vals)), collections.Counter(vals).most_common(3) if len(set(vals)) < 50 else '')
# test which field is offset: sorted & within file
import os
size = os.path.getsize(path)
for k in range(6):
    vals = [e[k] for e in ents]
    print('field', k, 'all<size', all(v < size for v in vals), 'sorted', vals == sorted(vals))
# peek data at a few offsets interpreted as field1 and field4
for e in ents[:6]:
    for k in (1, 4):
        f.seek(e[k]); b = f.read(16)
        print(k, f'{e[k]:08X}', b.hex(), b)
