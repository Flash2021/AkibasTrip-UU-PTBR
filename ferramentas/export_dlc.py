"""Exporta as cenas que só existem em japonês (rota da Kati / DLC) para tradução.
Uso: export_dlc.py dados/cenas.json traducao/dlc
Gera um arquivo por cena: cena_NNN_HASH.tsv com colunas  idx<TAB>falante<TAB>voz<TAB>JP<TAB>PT(vazio)
e indice.tsv (ordem aproximada da história, pela menor ID de voz).
"""
import sys, os, json, collections

SPK = {1: 'Narrador', 2: 'Protagonista(pensamento)', 3: 'Shizuku', 15: 'Shizuku', 4: 'Rin', 27: 'Rin',
       5: 'Tohko', 6: 'Kati', 109: 'Kati', 7: 'Shion', 8: 'Irmã', 9: 'Soga', 10: 'Zenya', 11: 'Master',
       12: 'Kaito', 13: 'Yuto', 14: 'Sakaguchi', 105: 'Executivo Daishihon'}

def main(src, out):
    c = json.load(open(src, encoding='utf-8'))
    os.makedirs(out, exist_ok=True)
    scenes = [g['variants'][0] for g in c if set(v['lang'] for v in g['variants']) == {'jp'}]
    def key(v):
        vo = [l['voice'] for l in v['lines'] if l['voice'] not in (None, 65535)]
        return (min(vo) if vo else 99999, v['file'])
    scenes.sort(key=key)
    idx = []
    for n, v in enumerate(scenes):
        name = f"cena_{n:03d}_{v['file'][:-4]}.tsv"
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as o:
            o.write('# idx\tfalante\tvoz\tJP\tPT\n')
            for i, l in enumerate(v['lines']):
                sp = SPK.get(l['speaker'], f"#{l['speaker']}") if l['type'] == 1 else ('ESCOLHA' if l['type'] == 2 else f"tipo{l['type']}")
                jp = l['text'].replace('\n', '\\n')
                o.write(f"{i}\t{sp}\t{l['voice'] if l['voice'] is not None else ''}\t{jp}\t\n")
        idx.append(f"{name}\t{len(v['lines'])}\t{key(v)[0]}")
    with open(os.path.join(out, 'indice.tsv'), 'w', encoding='utf-8', newline='\n') as o:
        o.write('\n'.join(idx) + '\n')
    print('cenas', len(scenes), 'falas', sum(len(v['lines']) for v in scenes))
    print('falantes', collections.Counter(SPK.get(l['speaker'], l['speaker']) for v in scenes for l in v['lines']).most_common(30))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
