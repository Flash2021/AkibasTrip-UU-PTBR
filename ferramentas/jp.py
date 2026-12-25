"""Mostra japonês | português. Uso: jp.py c002:5 c010:3-9 g123 t45-50"""
import sys,os,json,glob,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/traducao/'
def tsv(d,n):
    r={}
    for f in sorted(glob.glob(T+d+'/pt/*.tsv')):
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\r\n')
            if l and l[0]!='#':
                p=l.split('\t',n); r[tuple(p[:n]) if n>1 else int(p[0])]=p[n]
    return r
c={}
def faixa(s):
    for a in s.split(','):
        x,_,y=a.partition('-'); yield from range(int(x),int(y or x)+1)
for a in sys.argv[1:]:
    if a[0]=='c':
        nn,_,fx=a[1:].partition(':'); c.setdefault('c',tsv('cenas',2)); arq=''
        q=set(faixa(fx)) if fx else None
        for l in open(glob.glob(f'{T}cenas/fila/{nn}_*.tsv')[0],encoding='utf8'):
            l=l.rstrip('\r\n')
            if l.startswith('#'): arq=l[2:].split()[0]; continue
            p=l.split('\t')
            if q is None or int(p[0]) in q: print(nn,p[0],p[1][:8],'|',p[3].replace('\\n','/'),'|',c['c'].get((arq,p[0]),'?').replace('\\n',' / '))
    else:
        d={'g':'gametext','t':'tasktext'}[a[0]]
        if d not in c: c[d]=(tsv(d,1),{x['id']:x for x in json.load(open(T+d+'/fila.json',encoding='utf8'))})
        for i in faixa(a[1:]): print(a[0]+str(i),'|',c[d][1][i]['jp'].replace('\r','').replace('\n','/'),'|',c[d][0].get(i,'?').replace('\\n',' / '))
