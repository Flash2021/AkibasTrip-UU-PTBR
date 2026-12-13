"""Inspect a .NET assembly: types, methods, member refs, user strings, resources.
Optionally dumps Costura-embedded assemblies (deflate) to an output dir."""
import sys, os, zlib, dnfile

path = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
pe = dnfile.dnPE(path)
md = pe.net.mdtables
print("== FILE", path)
print("Assembly:", md.Assembly.rows[0].Name if md.Assembly else None)

print("\n== TypeRefs (imported types)")
for r in md.TypeRef or []:
    print(f"  {r.TypeNamespace}.{r.TypeName}")

print("\n== MemberRefs (called external members)")
seen = set()
for r in md.MemberRef or []:
    try:
        cls = r.Class.row
        owner = f"{getattr(cls,'TypeNamespace','')}.{getattr(cls,'TypeName','')}"
    except Exception:
        owner = "?"
    k = f"{owner}::{r.Name}"
    if k not in seen:
        seen.add(k); print("  ", k)

print("\n== ModuleRefs / P/Invoke")
for r in md.ModuleRef or []:
    print("  module", r.Name)
for r in md.ImplMap or []:
    print("  pinvoke", r.ImportName, "->", r.ImportScope.row.Name if r.ImportScope else "")

print("\n== TypeDefs and methods")
for t in md.TypeDef or []:
    print(f"  {t.TypeNamespace}.{t.TypeName}")
    for m in t.MethodList or []:
        print(f"      {m.row.Name}")

print("\n== User strings (#US)")
us = pe.net.user_strings
if us:
    off = 1
    data = us.__data__
    while off < len(data):
        try:
            s = us.get(off)
        except Exception:
            break
        # compute length prefix
        b = data[off]
        if b & 0x80 == 0: ln, hl = b, 1
        elif b & 0xC0 == 0x80: ln, hl = ((b & 0x3F) << 8) | data[off+1], 2
        else: ln, hl = ((b & 0x1F) << 24) | (data[off+1] << 16) | (data[off+2] << 8) | data[off+3], 4
        if s is not None:
            val = s.value if hasattr(s, 'value') else s
            if val:
                print("  ", repr(val))
        off += hl + ln
        if ln == 0: off += 0

print("\n== Manifest resources")
res = pe.net.resources or []
for r in res:
    data = r.data if isinstance(r.data, (bytes, bytearray)) else b""
    print(f"  {r.name}  {len(data)} bytes")
    if out and data:
        os.makedirs(out, exist_ok=True)
        name = str(r.name)
        if name.endswith(".compressed"):
            try:
                data = zlib.decompress(data, -15); name = name[:-11]
            except Exception as e:
                print("    deflate fail", e)
        with open(os.path.join(out, name), "wb") as f:
            f.write(data)

