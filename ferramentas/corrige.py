r"""Corrige traduções por chave. Uso: corrige.py lista.tsv [--grava]
Linha: cNNN:idx | gID | tID <TAB> texto novo (\n literal) ou =velho=>novo (troca um trecho).
Linha "R<TAB>regex<TAB>troca": em todos os textos (fora comentários)."""
import sys,glob,os,re
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/traducao/'
novo={}; regs=[]
for l in open(sys.argv[1],encoding='utf8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    p=l.split('\t')
    if p[0]=='R': regs.append((re.compile(p[1]),p[2])); continue
    k,v=l.split('\t',1)
    if k[0]=='c':
        nn,ix=k[1:].split(':')
        for q in open(glob.glob(f'{T}cenas/fila/{nn}_*.tsv')[0],encoding='utf8'):
            if q[0]=='#': arq=q[2:].split()[0]; break
        k='c'+arq+':'+ix
    novo.setdefault(k,[]).append(v)
n=0; achou=set(); erros=0
for d in ('cenas','gametext','tasktext'):
    for f in sorted(glob.glob(T+d+'/pt/*.tsv')):
        L=open(f,encoding='utf8',newline='').read().split('\n'); mud=False
        for i,l in enumerate(L):
            if not l or l[0]=='#' or '\t' not in l: continue
            cr='\r' if l.endswith('\r') else ''; p=l.rstrip('\r').split('\t',2 if d=='cenas' else 1)
            k='c'+p[0]+':'+p[1] if d=='cenas' else d[0]+p[0]; v=o=p[-1]
            for x in novo.get(k,[]):
                achou.add(k)
                if x[0]=='=':
                    a,b=x[1:].split('=>')
                    if a not in v: print('ERRO sem trecho',k,'|',a,'|',v); erros+=1; continue
                    v=v.replace(a,b)
                else: v=x
            for r,s in regs: v=r.sub(s,v)
            if v!=o: n+=1; mud=True; L[i]='\t'.join(p[:-1]+[v])+cr; print(k,'|',o,'=>',v) if '-v' in sys.argv else None
        if mud and '--grava' in sys.argv: open(f,'w',encoding='utf8',newline='').write('\n'.join(L))
print('mudadas',n,'erros',erros,'não achadas',[k for k in novo if k not in achou])
