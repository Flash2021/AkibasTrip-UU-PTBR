import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
tot=sum(len(x['orig']) for x in d); print('total pairs',tot)
for name in ('gametext','mm_c1_0020','TaskChangeText','minigame_sp_01'):
    x=next(y for y in d if y['name']==name)
    print('=====',name)
    for o,t in list(zip(x['orig'],x['trans']))[:8]:
        print(' EN:',o[:200]); print(' PT:',t[:200])
same=sum(1 for x in d for o,t in zip(x['orig'],x['trans']) if o==t)
print('identical pairs',same)
