"""Procura textos em todos os arquivos extraídos (UTF-16LE, UTF-8/ASCII, Shift-JIS). Uso: find_any.py dir "texto1" "texto2" ..."""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
d = sys.argv[1]
needles = sys.argv[2:]
for fn in sorted(os.listdir(d)):
    b = open(os.path.join(d, fn), 'rb').read()
    for n in needles:
        for enc in ('utf-16le', 'utf-8', 'shift_jis'):
            try: k = n.encode(enc)
            except Exception: continue
            c = b.count(k)
            if c:
                i = b.find(k)
                ctx = b[max(0, i - 24):i + len(k) + 24]
                print(f'{fn} size={len(b)} magic={b[:4].hex()} [{n}] {enc} x{c} ctx={ctx!r}')
