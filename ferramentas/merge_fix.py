"""Substitui entradas de um lote por versões corrigidas: merge_fix.py lote.tsv correcoes.tsv"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
lote, fix = sys.argv[1], sys.argv[2]
F = {}
for l in open(fix, encoding='utf-8'):
    l = l.rstrip('\r\n')
    if '\t' in l: F[l.split('\t', 1)[0]] = l
out, n = [], 0
for l in open(lote, encoding='utf-8'):
    l = l.rstrip('\r\n'); k = l.split('\t', 1)[0]
    if k in F: l = F.pop(k); n += 1
    out.append(l)
out += F.values()  # IDs novos vão para o fim
open(lote, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('substituídas', n, 'novas', len(F))
