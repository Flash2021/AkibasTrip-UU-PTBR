import sys, struct, re
path, start = sys.argv[1], int(sys.argv[2])
data = open(path, 'rb').read()
p = start
print(data[p:p+18])
p += 18  # '\0SETUP DATA BEGIN\0'
print('hdr4', data[p:p+4].hex(), 'magic', data[p+4:p+8])
# scan for plausible filenames (ascii + NUL followed by u32 size) across payload
for m in re.finditer(rb'([A-Za-z0-9_\-\.\\/ ]{3,80}\.(?:exe|dll|ini|srl|txt|dat|pck|lst|ttf|otf|png|dds|bin|json|xml|cfg|lua|tbl|stm|mp4|srl|db))\x00', data[start:]):
    off = start + m.start()
    end = start + m.end()
    size = struct.unpack_from('<I', data, end)[0]
    print(f'{off:>10} {m.group(1).decode(errors="replace"):50} next_u32={size:>10} following={data[end+4:end+16].hex()}')
