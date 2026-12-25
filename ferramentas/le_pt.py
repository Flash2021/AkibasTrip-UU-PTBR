"""Gera leitura corrida SÓ EM PORTUGUÊS para revisão. Uso: le_pt.py <pasta de saída>
c_NN.txt = cenas na ordem do jogo (nn=cena, idx falante| texto; '>' = opção do protagonista; '~n' = n falas já lidas iguais)
g_NN.txt = gametext; t_NN.txt = tasktext; repetidas.txt = mesmo japonês, português diferente"""
import sys,os,json,glob,re,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=sys.argv[1]; os.makedirs(O,exist_ok=True)
T=R+'/traducao/'
def tsv(d,n):
    r={}
    for f in sorted(glob.glob(T+d+'/pt/*.tsv')):
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\r\n')
            if not l or l.startswith('#'): continue
            p=l.split('\t',n); r[tuple(p[:n]) if n>1 else int(p[0])]=p[n]
    return r
LIM=27000
def grava(pre,linhas):
    b=[];t=0;n=0
    for l in linhas+[None]:
        s=len(l.encode())+1 if l else 0
        if b and (l is None or t+s>LIM):
            open(f'{O}/{pre}_{n:02d}.txt','w',encoding='utf8',newline='\n').write('\n'.join(b)+'\n'); n+=1; b=[];t=0
        if l: b.append(l); t+=s
    print(pre,n)
lim=lambda s:s.replace('\\n',' / ').replace('\n',' / ').replace('\r','')
pc=tsv('cenas',2); slots={}
for g in json.load(open(R+'/dados/cenas.json',encoding='utf8')):
    for v in g['variants']:
        if v['lang']=='us':
            for i,x in enumerate(v['lines']): slots[v['file'],str(i)]=x
out=[];visto=set();rep=collections.defaultdict(lambda:collections.defaultdict(list)); lidos=set()
for f in sorted(glob.glob(T+'cenas/fila/*.tsv')):
    nn=os.path.basename(f)[:3]; arq=None; bl=[]; pul=0; ant=''
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\r\n')
        if l.startswith('#'): arq=l[2:].split()[0]; continue
        if not l: continue
        p=l.split('\t'); k=(arq,p[0]); lidos.add(k); pt=pc.get(k,'<<FALTA>>'); sl=slots.get(k,{}).get('slot',16)
        rep[p[3]][pt].append(nn+':'+p[0])
        ch=(ant,pt,sl>16); ant=pt
        if ch in visto: pul+=1; continue
        visto.add(ch)
        if pul: bl.append('~%d'%pul); pul=0
        q='>' if sl>16 else {'Protagonista(pensamento)':'EU('}.get(p[1],p[1][:8])
        bl.append(f'{p[0]} {q}| {lim(pt)}')
    if bl: out+=[f'== {nn}']+bl
grava('c',out)
fora=[k for k in pc if k not in lidos]; print('fora da fila',len(fora))
open(O+'/fora.txt','w',encoding='utf8').write('\n'.join(f'{a} {b}| {lim(pc[a,b])}' for a,b in fora))
for d,pre in(('gametext','g'),('tasktext','t')):
    fl=json.load(open(T+d+'/fila.json',encoding='utf8')); p=tsv(d,1)
    grava(pre,[f"{x['id']}| {lim(p.get(x['id'],'<<FALTA>>'))}" for x in fl])
    for x in fl: rep[x['jp'].replace('\r','').replace('\n','\\n')][p.get(x['id'],'')].append(f"{pre}{x['id']}")
n=lambda s:re.sub(r'\s+',' ',s.replace('\\n',' ')).strip()
with open(O+'/repetidas.txt','w',encoding='utf8') as h:
    q=0
    for j,d in rep.items():
        u=collections.defaultdict(list)
        for t,ids in d.items(): u[n(t)]+=ids
        if len(u)>1:
            q+=1; h.write(j+'\n'+''.join(f'   {t}  [{",".join(i[:3])}{"..." if len(i)>3 else ""}]\n' for t,i in u.items()))
print('repetidas',q)
