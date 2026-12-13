"""Ordena as cenas da história (US) pela ordem aproximada do jogo e exporta fichas de trabalho.
As IDs de voz são numeradas por personagem, na ordem do roteiro; a posição de cada fala dentro da
faixa do seu personagem (0..1) dá a posição da cena. Cenas sem voz herdam a posição pela menor ID.
Uso: ordem_cenas.py dados/cenas.json traducao/cenas
Gera ordem.tsv e fila/NNN_HASHUS.tsv (idx, falante, voz, JP, EN).
"""
import sys, os, json, collections, statistics
sys.stdout.reconfigure(encoding='utf-8')

SPK = {1: 'Narrador', 2: 'Protagonista(pensamento)', 3: 'Shizuku', 15: 'Shizuku', 4: 'Rin', 27: 'Rin',
       5: 'Tohko', 6: 'Kati', 109: 'Kati', 7: 'Shion', 8: 'Irmã', 9: 'Soga', 10: 'Zenya', 11: 'Master',
       12: 'Kaito', 13: 'Yuto', 14: 'Sakaguchi', 105: 'Executivo Daishihon', 22: 'Cientista'}

def main(src, out):
    c = json.load(open(src, encoding='utf-8'))
    rng = collections.defaultdict(list)
    scenes = []
    for g in c:
        us = [v for v in g['variants'] if v['lang'] == 'us']
        jp = [v for v in g['variants'] if v['lang'] == 'jp']
        if not us:
            continue
        scenes.append((us[0], jp[0] if jp else None))
        for l in us[0]['lines']:
            if l['voice'] not in (None, 65535):
                rng[l['speaker']].append(l['voice'])
    # linha do tempo = IDs de voz da Shizuku (3), que seguem o roteiro; os outros personagens são
    # encaixados por interpolação usando as cenas em que aparecem junto com alguém já posicionado.
    import numpy as np
    lim_ok = {k for k, v in rng.items() if len(v) >= 3 and k not in (1, 2)}
    def vozes(us):
        v = collections.defaultdict(list)
        for l in us['lines']:
            if l['voice'] not in (None, 65535):
                v[l['speaker']].append(l['voice'])
        return v
    V = [vozes(us) for us, jp in scenes]
    T = [float(min(v[3])) if v.get(3) else None for v in V]
    for _ in range(4):
        mapa = {}
        pares = collections.defaultdict(list)
        for v, t in zip(V, T):
            if t is None: continue
            for s, vs in v.items():
                if s in (3, 15) or s not in lim_ok: continue
                pares[s].append((statistics.median(vs), t))
        for s, p in pares.items():
            p.sort()
            mapa[s] = (np.array([a for a, b in p]), np.array([b for a, b in p]))
        for i, v in enumerate(V):
            if T[i] is not None: continue
            cand = [(len(vs), float(np.interp(statistics.median(vs), *mapa[s]))) for s, vs in v.items() if s in mapa]
            if cand:
                T[i] = max(cand)[1]
    rows = [((t if t is not None else 99999), us, jp) for t, (us, jp) in zip(T, scenes)]
    # prólogo no laboratório (sem voz da Shizuku na linha do tempo): vai na frente, nesta ordem
    PROLOGO = ['CB3E3B5D', 'CB40386E', 'CB42357F', 'CB443290', 'CB5C0F5C', 'CB6600B1', 'CB81D79F']
    rows = [((-100 + PROLOGO.index(us['file'][:8])) if us['file'][:8] in PROLOGO else t, us, jp) for t, us, jp in rows]
    rows.sort(key=lambda r: (r[0], r[1]['file']))
    os.makedirs(os.path.join(out, 'fila'), exist_ok=True)
    for f in os.listdir(os.path.join(out, 'fila')):
        os.remove(os.path.join(out, 'fila', f))
    with open(os.path.join(out, 'ordem.tsv'), 'w', encoding='utf-8') as o:
        o.write('# n\tarquivo_US\tarquivo_JP\tposição\tfalas\tprimeira fala JP\n')
        for n, (p, us, jp) in enumerate(rows):
            jl = jp['lines'] if jp and len(jp['lines']) == len(us['lines']) else None
            first = (jl or us['lines'])[0]['text'].replace('\n', ' ') if us['lines'] else ''
            o.write(f"{n:03d}\t{us['file']}\t{jp['file'] if jp else '-'}\t{p:.3f}\t{len(us['lines'])}\t{first[:40]}\n")
            with open(os.path.join(out, 'fila', f"{n:03d}_{us['file'][:8]}.tsv"), 'w', encoding='utf-8') as f:
                f.write(f"# {us['file']} JP {jp['file'] if jp else '-'}" + ('' if jl else '  (JP com nº de falas diferente/ausente)') + '\n')
                for i, l in enumerate(us['lines']):
                    nm = SPK.get(l['speaker'], f"#{l['speaker']}")
                    j = jl[i]['text'] if jl else ''
                    e = lambda s: s.replace('\n', '\\n')
                    f.write(f"{i}\t{nm}\t{l['voice']}\t{e(j)}\t{e(l['text'])}\n")
    print('cenas', len(rows), 'falas', sum(len(r[1]['lines']) for r in rows),
          'sem JP alinhado', sum(1 for r in rows if not (r[2] and len(r[2]['lines']) == len(r[1]['lines']))))

if __name__ == '__main__':
    main(*sys.argv[1:3])
