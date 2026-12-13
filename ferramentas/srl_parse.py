"""Heuristic parser for StringReloads SRL7 cache. Dumps structure to JSON."""
import sys, struct, json

data = open(sys.argv[1], 'rb').read()
p = 0
def u32():
    global p
    v = struct.unpack_from('<I', data, p)[0]; p += 4; return v
def varint():
    global p
    r = s = 0
    while True:
        b = data[p]; p += 1
        r |= (b & 0x7F) << s; s += 7
        if not b & 0x80: return r
def wstr():
    global p
    n = varint(); s = data[p:p+n].decode('utf-16le'); p += n; return s

magic = data[:4]; p = 4
h = [u32() for _ in range(4)]
print('magic', magic, 'header', h, file=sys.stderr)
p = 4
hdr = [u32() for _ in range(4)]
print('hdr', hdr, file=sys.stderr)
dbs = []
while p < len(data):
    start = p
    try:
        cnt_or_len = None
        name = wstr()
        count = u32()
        print('db', repr(name), 'count', count, '@', start, file=sys.stderr)
        a = [wstr() for _ in range(count)]
        b_count = u32()
        print('  second list count', b_count, file=sys.stderr)
        b = [wstr() for _ in range(b_count)]
        dbs.append({'name': name, 'orig': a, 'trans': b})
    except Exception as e:
        print('stop at', start, p, e, data[start:start+64], file=sys.stderr)
        break
json.dump(dbs, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('remaining', len(data) - p, file=sys.stderr)

