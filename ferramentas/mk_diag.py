"""Diagnóstico: prefixa cada texto do gametext US com '#índice' para mapear o que aparece na tela."""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from formats import read_gametext, write_gametext

b = open(os.path.join(ROOT, 'extraido', '6565F7CC.bin'), 'rb').read()
x, s, offs = read_gametext(b)
for i, t in enumerate(s):
    if t.strip() and not t.startswith('<') :
        s[i] = f'#{i} {t}'
od = os.path.join(ROOT, 'teste_patch'); os.makedirs(od, exist_ok=True)
open(os.path.join(od, '6565F7CC.bin'), 'wb').write(write_gametext(x, s, None))
print('ok', len(s))
