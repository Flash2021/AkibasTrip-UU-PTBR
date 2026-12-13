"""Quebra automaticamente as linhas longas das traduções de cena (mesma caixa, máx. 3 linhas).
Uma linha visível > LIM é dividida no espaço mais próximo de LIM; se a fala passar de 3 linhas,
redistribui a fala inteira em linhas equilibradas. Uso: quebra_cenas.py traducao/cenas/pt [LIM=60]"""
import sys, os, glob, textwrap
sys.stdout.reconfigure(encoding='utf-8')

def vis(s):
    return len(s.replace('<player>', 'Nanashi').replace('<sister>', 'Nana'))

def equilibra(x, lim):
    """quebra x no menor nº de linhas possível, com a menor largura que mantém esse nº (linhas parelhas)"""
    k = len(textwrap.wrap(x, lim))
    for w in range(10, lim + 1):
        r = textwrap.wrap(x, w)
        if len(r) <= k:
            return r
    return textwrap.wrap(x, lim)

def viuva(linhas):
    # linha curta que sobrou de uma quebra no meio da frase (anterior sem pontuação no fim)
    return any(len(linhas[i]) < 16 and linhas[i - 1][-1:] not in '.!?…)~」' for i in range(1, len(linhas)))

def quebra(t, lim):
    linhas = t.split('\n')
    if all(vis(x) <= lim for x in linhas) and not viuva(linhas):
        return t
    if viuva(linhas):
        # junta os pedaços que foram quebrados no meio da frase
        bl = [linhas[0]]
        for x in linhas[1:]:
            if bl[-1][-1:] not in '.!?…)~」':
                bl[-1] += ' ' + x
            else:
                bl.append(x)
        linhas = bl
    out = []
    for x in linhas:
        out += equilibra(x, lim) if vis(x) > lim else [x]
    if len(out) <= 3:
        return '\n'.join(out)
    tudo = ' '.join(linhas)
    for w in range(lim - 12, 69):
        r = textwrap.wrap(tudo, w)
        if len(r) <= 3:
            return '\n'.join(equilibra(tudo, w))
    return None

def main(pt, lim=60):
    for f in sorted(glob.glob(os.path.join(pt, '*.tsv'))):
        out, mud = [], 0
        for l in open(f, encoding='utf-8'):
            l = l.rstrip('\n')
            if l and not l.startswith('#'):
                fn, idx, txt = l.split('\t', 2)
                t = txt.replace('\\n', '\n')
                q = quebra(t, lim)
                if q is None:
                    print('NÃO CABE', os.path.basename(f), fn, idx, txt)
                elif q != t:
                    mud += 1
                    l = f'{fn}\t{idx}\t' + q.replace('\n', '\\n')
            out.append(l)
        if mud:
            open(f, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
            print(os.path.basename(f), 'falas requebradas', mud)

if __name__ == '__main__':
    main(sys.argv[1], *(int(x) for x in sys.argv[2:3]))
