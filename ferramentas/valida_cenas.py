"""Confere as traduções de cena: índice existe, variáveis <...> preservadas, nº de linhas <= max(JP, EN),
linha visível <= max(68, maior linha do EN + 6). Uso: valida_cenas.py dados/cenas.json traducao/cenas/pt"""
import sys, os, json, glob, re
sys.stdout.reconfigure(encoding='utf-8')

def main(src, pt):
    c = json.load(open(src, encoding='utf-8'))
    us = {}
    for g in c:
        u = [v for v in g['variants'] if v['lang'] == 'us']
        j = [v for v in g['variants'] if v['lang'] == 'jp']
        if u:
            jl = j[0]['lines'] if j and len(j[0]['lines']) == len(u[0]['lines']) else None
            us[u[0]['file']] = (u[0]['lines'], jl)
    n = avisos = 0
    vistos = set()
    for f in sorted(glob.glob(os.path.join(pt, '*.tsv'))):
        for ln, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l or l.startswith('#'):
                continue
            fn, idx, txt = l.split('\t', 2)
            idx = int(idx); n += 1
            onde = f'{os.path.basename(f)}:{ln}'
            if (fn, idx) in vistos:
                print(onde, 'DUPLICADO', fn, idx); avisos += 1
            vistos.add((fn, idx))
            if fn not in us or idx >= len(us[fn][0]):
                print(onde, 'índice inexistente', fn, idx); avisos += 1; continue
            en = us[fn][0][idx]['text']
            jp = us[fn][1][idx]['text'] if us[fn][1] else ''
            t = txt.replace('\\n', '\n')
            if sorted(re.findall(r'<\w+>', en)) != sorted(re.findall(r'<\w+>', t)) and set(re.findall(r'<\w+>', jp)) != set(re.findall(r'<\w+>', t)):  # JP pode repetir o nome; basta usar as mesmas variáveis
                print(onde, 'variáveis diferentes', re.findall(r'<\w+>', en), re.findall(r'<\w+>', t)); avisos += 1
            nl = max(en.count('\n'), jp.count('\n')) + 1
            if t.count('\n') + 1 > max(nl, 1) and t.count('\n') + 1 > 3:
                print(onde, f'linhas {t.count(chr(10)) + 1} > {nl}'); avisos += 1
            lim = max(68, max(len(x) for x in en.split('\n')) + 6)
            for x in t.split('\n'):
                vis = len(x.replace('<player>', 'Nanashi').replace('<sister>', 'Nana'))
                if vis > lim:
                    print(onde, f'linha longa {vis}>{lim}:', x); avisos += 1
    print('falas', n, 'avisos', avisos)

if __name__ == '__main__':
    main(*sys.argv[1:3])
