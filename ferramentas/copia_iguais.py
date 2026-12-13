r"""Reaproveita traduções em cenas variantes (mesmo texto JP + mesmo falante).

Uso: copia_iguais.py <dir_cenas> <min_fracao> [saida.tsv]
  <dir_cenas> = traducao\cenas (com fila\ e pt\)
Para cada cena ainda não traduzida em que >= min_fracao das falas têm JP
idêntico a uma fala já traduzida, grava as falas casadas em saida.tsv e
lista as que faltam (para tradução manual).
"""
import glob, os, sys
sys.stdout.reconfigure(encoding='utf-8')
base, frac = sys.argv[1], float(sys.argv[2])
saida = sys.argv[3] if len(sys.argv) > 3 else os.path.join(base, 'pt', '900_variantes_auto.tsv')

import re
def norm(s):
    s = s.replace('夜咬', 'ヤガミ').replace('\\n', '')
    return re.sub(r'[\s　、]+$', '', re.sub(r'\s+', '', s))

fila = {}  # arquivo US -> {idx: (falante, jp)}
for f in glob.glob(os.path.join(base, 'fila', '*.tsv')):
    cena, linhas = None, {}
    for l in open(f, encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('# '):
            cena = l.split()[1]
            continue
        c = l.split('\t')
        if len(c) >= 4:
            linhas[int(c[0])] = (c[1], norm(c[3]))
    if cena:
        fila[cena] = linhas

feito = {}
for f in glob.glob(os.path.join(base, 'pt', '*.tsv')):
    for l in open(f, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('#'):
            continue
        c = l.split('\t', 2)
        feito[(c[0], int(c[1]))] = c[2]

por_jp = {}
for (arq, i), pt in feito.items():
    if arq in fila and i in fila[arq]:
        por_jp.setdefault(fila[arq][i], pt)

out = []
for arq, linhas in sorted(fila.items()):
    ja = {i for i in linhas if (arq, i) in feito}
    pend = {i: v for i, v in linhas.items() if i not in ja}
    if not pend:
        continue
    casa = {i: por_jp[v] for i, v in pend.items() if v in por_jp}
    if not casa or (len(casa) + len(ja)) / len(linhas) < frac:
        continue
    out.append(f'# {arq}: {len(casa)}/{len(linhas)} reaproveitadas')
    out += [f'{arq}\t{i}\t{t}' for i, t in sorted(casa.items())]
    for i in sorted(set(pend) - set(casa)):
        print(f'FALTA {arq}\t{i}\t{linhas[i][0]}\t{linhas[i][1]}')
open(saida, 'a', encoding='utf-8').write('\n'.join(out) + ('\n' if out else ''))
print('cenas:', sum(1 for l in out if l.startswith('#')), 'falas:', sum(1 for l in out if not l.startswith('#')))
