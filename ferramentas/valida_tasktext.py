"""Valida traducao/tasktext/pt/*.tsv ('ID<TAB>PT') contra traducao/tasktext/fila.json.
Confere: ID existe, sem duplicata, variáveis <...> iguais ao EN, caracteres fora do Latin-1/pontuação comum.
Uso: valida_tasktext.py"""
import sys, os, json, re, glob, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'traducao', 'tasktext')
fila = {x['id']: x for x in json.load(open(os.path.join(D, 'fila.json'), encoding='utf-8'))}
VAR = re.compile(r'<[a-zA-Z_]+>')
OK = re.compile(r'[^\u0000-ÿ…‘’“”—–☆★♪～~]')
seen, avisos = {}, 0
for f in sorted(glob.glob(os.path.join(D, 'pt', '*.tsv'))):
    for ln, l in enumerate(open(f, encoding='utf-8'), 1):
        l = l.rstrip('\r\n')
        if not l or l.startswith('#'): continue
        i, _, t = l.partition('\t')
        loc = '%s:%d' % (os.path.basename(f), ln)
        try: i = int(i)
        except ValueError: print(loc, 'ID inválido'); avisos += 1; continue
        if i not in fila: print(loc, 'ID fora da fila', i); avisos += 1; continue
        if i in seen: print(loc, 'DUPLICADO', i, 'já em', seen[i]); avisos += 1
        seen[i] = loc
        if collections.Counter(VAR.findall(t)) != collections.Counter(VAR.findall(fila[i]['en'])):
            print(loc, 'variáveis', VAR.findall(fila[i]['en']), '->', VAR.findall(t)); avisos += 1
        bad = [c for c in OK.findall(t) if c not in fila[i]['en']]  # símbolos que o próprio EN usa (⑭, kaomoji) são glifos do jogo
        if bad: print(loc, 'caracteres suspeitos', ''.join(sorted(set(bad)))); avisos += 1
print('traduzidas %d/%d únicas (%d strings), avisos %d' % (len(seen), len(fila),
      sum(len(fila[i]['idx']) for i in seen), avisos))
