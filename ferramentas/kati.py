import json,sys,re,collections
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
pref=collections.Counter(re.sub(r'_\d.*','',x['name']) for x in d); print(pref)
k=[(x['name'],o) for x in d for o in x['orig'] if re.search(r'\bKati\b',o)]
print('lines mentioning Kati:',len(k)); [print(' ',n,'|',o[:120].replace('\n',' ')) for n,o in k[:25]]
