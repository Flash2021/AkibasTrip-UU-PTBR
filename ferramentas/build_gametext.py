"""Valida as traduções do gametext e gera o arquivo traduzido.
Uso: build_gametext.py [--saida DIR]
- Lê traducao/gametext/fila.json e traducao/gametext/pt/*.tsv ('ID<TAB>PT', \\n escapado)
- Valida: variáveis (<...>, %s/%d/%x), códigos de cor (~c........), ícones ①-⑳ □△○✕, contagem de quebras
- Gera DIR/6565F7CC.bin (padrão: build/patch) com textos não traduzidos mantidos em inglês.
"""
import sys, os, json, re, glob
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from formats import read_gametext, write_gametext

TOK = re.compile(r'<[a-zA-Z_]+>|%[sdx]|~c[0-9a-fA-F]{8}|[①-⑳□△○✕]')  # ★☆ são decorativos (fonte tem o glifo), não exigem correspondência
unesc = lambda s: s.replace('\\n', '\n').replace('\\t', '\t').replace('\\\\', '\\')

def load_pt():
    pt = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'traducao', 'gametext', 'pt', '*.tsv'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            line = line.rstrip('\r\n')
            if not line or line.startswith('#'): continue
            i, _, t = line.partition('\t')
            pt[int(i)] = (unesc(t), os.path.basename(f), ln)
    return pt

def main():
    out = os.path.join(ROOT, 'build', 'patch')
    if '--saida' in sys.argv: out = sys.argv[sys.argv.index('--saida') + 1]
    fila = json.load(open(os.path.join(ROOT, 'traducao', 'gametext', 'fila.json'), encoding='utf-8'))
    pt = load_pt()
    errs = warns = 0
    for x in fila:
        if x['id'] not in pt: continue
        t, f, ln = pt[x['id']]
        a, b = sorted(TOK.findall(x['en'])), sorted(TOK.findall(t))
        j = sorted(TOK.findall(x['jp']))
        if a != b and j != b:
            errs += 1; print(f'ERRO {f}:{ln} id {x["id"]}: tokens {a} -> {b}')
        vis = lambda s: len(re.sub(r'~c[0-9a-fA-F]{8}', '', s))
        lim = max([68] + [vis(l) + 6 for l in x['en'].split('\n')])  # usuario autorizou passar do EN se reorganizar as linhas
        for line in t.split('\n'):
            if vis(line) > lim:
                warns += 1; print(f'aviso {f}:{ln} id {x["id"]}: linha com {len(line)} chars: {line[:50]}...')
        nl_max = max(x['en'].count('\n'), x['jp'].count('\n'))
        if t.count('\n') > nl_max:
            warns += 1; print(f'aviso {f}:{ln} id {x["id"]}: {t.count(chr(10))+1} linhas (EN/JP max {nl_max+1})')
        if x['en'].startswith(' ') != t.startswith(' '):
            warns += 1; print(f'aviso {f}:{ln} id {x["id"]}: espaço inicial diferente')
    E = os.path.join(ROOT, 'extraido', '6565F7CC.bin')
    xx, strings, offs = read_gametext(open(E, 'rb').read())
    done = 0
    for x in fila:
        if x['id'] in pt:
            for i in x['idx']: strings[i] = pt[x['id']][0]
            done += 1
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, '6565F7CC.bin'), 'wb').write(write_gametext(xx, strings, offs))
    print(f'traduzidos {done}/{len(fila)} ({done*100/len(fila):.1f}%)  erros {errs}  avisos {warns}')
    return errs

if __name__ == '__main__':
    sys.exit(1 if main() else 0)


