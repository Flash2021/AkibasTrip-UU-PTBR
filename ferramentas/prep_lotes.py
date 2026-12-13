"""Prepara lotes de tradução do gametext.
Cada texto único (par JP+EN) vira uma entrada com a lista de índices onde aparece.
Saída: traducao/gametext/fila.json  (lista ordenada por índice) e lotes de N entradas em traducao/gametext/lotes/lote_XXX.txt
Formato do lote (para leitura): 'ID<TAB>JP<TAB>EN' com quebras de linha escapadas como \\n.
"""
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from formats import read_gametext

N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
E = os.path.join(ROOT, 'extraido')
_, us, _ = read_gametext(open(os.path.join(E, '6565F7CC.bin'), 'rb').read())
_, jp, _ = read_gametext(open(os.path.join(E, 'B50CA498.bin'), 'rb').read())
assert len(us) == len(jp)

def skip(en):
    t = en.strip()
    if not t or t in ('-', '－', '?', '???'): return True
    if all(not c.isalpha() for c in t): return True          # só números/símbolos/variáveis
    if t in ('Unused', 'Undefined') or t.startswith('Reserved'): return True
    return False

entries = {}
order = []
for i, (e, j) in enumerate(zip(us, jp)):
    if skip(e): continue
    key = (j, e)
    if key not in entries:
        entries[key] = {'id': len(order), 'jp': j, 'en': e, 'idx': []}
        order.append(key)
    entries[key]['idx'].append(i)
fila = [entries[k] for k in order]
out = os.path.join(ROOT, 'traducao', 'gametext')
os.makedirs(os.path.join(out, 'lotes'), exist_ok=True)
json.dump(fila, open(os.path.join(out, 'fila.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
esc = lambda s: s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t')
nl = 0
for b in range(0, len(fila), N):
    with open(os.path.join(out, 'lotes', f'lote_{b // N:03d}.txt'), 'w', encoding='utf-8') as f:
        for x in fila[b:b + N]:
            f.write(f"{x['id']}\t{esc(x['jp'])}\t{esc(x['en'])}\n")
    nl += 1
print('textos únicos', len(fila), 'lotes', nl, 'índices cobertos', sum(len(x['idx']) for x in fila))
