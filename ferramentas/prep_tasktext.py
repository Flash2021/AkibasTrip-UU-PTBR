"""Prepara a fila do TaskChangeText (US 8966168F, JP 365F78FB).
Cada par único (JP, EN) vira uma entrada com os índices onde aparece.
Saída: traducao/tasktext/fila.json e traducao/tasktext/lotes/lote_NNN.txt ('ID<TAB>JP<TAB>EN', \\n escapado).
Uso: prep_tasktext.py [N_por_lote]
"""
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from tasktext import parse

N = int(sys.argv[1]) if len(sys.argv) > 1 else 250
E = os.path.join(ROOT, 'extraido')
us = parse(open(os.path.join(E, '8966168F.bin'), 'rb').read())
jp = parse(open(os.path.join(E, '365F78FB.bin'), 'rb').read())
assert len(us) == len(jp)

def skip(en):
    t = (en or '').strip()
    return not t or all(not c.isalpha() for c in t)

ent, order = {}, []
for i, (e, j) in enumerate(zip(us, jp)):
    if skip(e): continue
    k = (j or '', e)
    if k not in ent:
        ent[k] = []; order.append(k)
    ent[k].append(i)
fila = [{'id': n, 'jp': k[0], 'en': k[1], 'idx': ent[k]} for n, k in enumerate(order)]
D = os.path.join(ROOT, 'traducao', 'tasktext')
os.makedirs(os.path.join(D, 'lotes'), exist_ok=True)
os.makedirs(os.path.join(D, 'pt'), exist_ok=True)
json.dump(fila, open(os.path.join(D, 'fila.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
esc = lambda s: s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t')
for b in range(0, len(fila), N):
    with open(os.path.join(D, 'lotes', 'lote_%03d.txt' % (b // N)), 'w', encoding='utf-8') as f:
        for x in fila[b:b + N]:
            f.write('%d\t%s\t%s\n' % (x['id'], esc(x['jp']), esc(x['en'])))
print('strings', len(us), 'únicas', len(fila), 'lotes', (len(fila) + N - 1) // N)
