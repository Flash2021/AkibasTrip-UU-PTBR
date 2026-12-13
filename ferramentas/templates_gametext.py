"""Gera traduções automáticas para textos-modelo repetitivos do gametext (lembretes de missão).
Usa traducao/glossario_missoes.tsv. Saída: traducao/gametext/pt/zz_auto_modelos.tsv
Textos já traduzidos à mão nos lotes NÃO são sobrescritos (o arquivo zz_ é lido por último, mas o build
dá prioridade ao primeiro que aparecer? -> não: este script só gera IDs que ainda não existem nos lotes).
"""
import sys, os, json, re, glob
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = {}
for line in open(os.path.join(ROOT, 'traducao', 'glossario_missoes.tsv'), encoding='utf-8'):
    if line.startswith('#') or '\t' not in line: continue
    a, b = line.rstrip('\r\n').split('\t')
    G[a.strip()] = b.strip()
def title(x):
    x = x.strip()
    m = re.match(r'^(.*?)\s*([２３４５0-9]+)$', x)
    if x in G: return G[x]
    if m and m.group(1).strip() in G:
        n = m.group(2).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
        return f'{G[m.group(1).strip()]} {n}'
    return None

PATS = [
    (re.compile(r'^依頼：「(.+)」についての確認$'), lambda t: f'Lembrete: [{t}]'),
    (re.compile(r'^お前が受けている依頼の「(.+)」について、\n依頼人から催促の連絡がきているぞ。'),
     lambda t: f'Sobre o pedido "{t}":\no cliente mandou um lembrete. Se você não\nterminar logo, ele vai cancelar.\n\nSei que tá corrido, mas é melhor resolver logo.\nCapricha, pela reputação dos Guardiões de Akiba!'),
    (re.compile(r'^にぃににお願いしている「(.+)」なんだけど、\nまだ終わらない？'),
     lambda t: f'Nii-nii, aquele pedido "{t}"...\nainda não terminou?\nNão dá pra esperar mais. Daqui a pouco eu cancelo.\n\nSe quiser subir a afinidade da irmãzinha,\ntermine o pedido com unhas e dentes!'),
]
fila = json.load(open(os.path.join(ROOT, 'traducao', 'gametext', 'fila.json'), encoding='utf-8'))
done = set()
for f in glob.glob(os.path.join(ROOT, 'traducao', 'gametext', 'pt', 'lote_*.tsv')):
    for line in open(f, encoding='utf-8'):
        if '\t' in line: done.add(int(line.split('\t')[0]))
out, missing = [], set()
for x in fila:
    if x['id'] in done: continue
    for rx, fn in PATS:
        m = rx.match(x['jp'])
        if m:
            t = title(m.group(1))
            if t is None: missing.add(m.group(1)); break
            out.append(f"{x['id']}\t" + fn(t).replace('\n', '\\n')); break
    else:
        t = title(x['jp']) if '\n' not in x['jp'] else None
        if t is not None:
            out.append(f"{x['id']}\t{t}")
open(os.path.join(ROOT, 'traducao', 'gametext', 'pt', 'zz_auto_modelos.tsv'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('gerados', len(out))
for m in sorted(missing): print('FALTA no glossário:', m)
