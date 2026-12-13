"""Pareia falas JP/EN das cenas e gera amostras por ID de falante.
Saída: dados/falas_pareadas.json  e  analise/amostras_falantes.txt"""
import sys, os, json, collections, random
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sc = json.load(open(os.path.join(ROOT, 'dados', 'cenas.json'), encoding='utf-8'))
pairs = []
for g in sc:
    vs = g['variants']
    us = [v for v in vs if v['lang'] == 'us']
    jp = [v for v in vs if v['lang'] == 'jp' and any('぀' <= c <= 'ヿ' for l in v['lines'] for c in l['text'])]
    if not us or not jp: continue
    u, j = us[0], jp[0]
    jm = {(l['rec'], l['slot']): l['text'] for l in j['lines']}
    for l in u['lines']:
        pairs.append({'scene': u['file'], 'scene_jp': j['file'], 'rec': l['rec'], 'slot': l['slot'], 'type': l['type'],
                      'speaker': l['speaker'], 'face': l['face'], 'voice': l['voice'],
                      'en': l['text'], 'jp': jm.get((l['rec'], l['slot']), '')})
json.dump(pairs, open(os.path.join(ROOT, 'dados', 'falas_pareadas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
by = collections.defaultdict(list)
for p in pairs:
    if p['type'] == 1: by[p['speaker']].append(p)
random.seed(1)
out = open(os.path.join(ROOT, 'analise', 'amostras_falantes.txt'), 'w', encoding='utf-8')
for spk, L in sorted(by.items(), key=lambda kv: -len(kv[1])):
    out.write(f'\n######## SPEAKER {spk}  ({len(L)} falas)\n')
    longs = [p for p in L if len(p['jp']) > 12]
    for p in random.sample(longs, min(14, len(longs))):
        out.write(f"JP: {p['jp']}\nEN: {p['en']}\n".replace('\n\n', '\n'))
print('pares', len(pairs), 'falantes', len(by))
