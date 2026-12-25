import numpy as np,cv2,pickle
z=np.load('camada.npz');c=np.clip(z['c'].astype(np.float32),0,236)/236;k=z['k'].astype(np.float32);n=z['n'];VV=float(z['v'])
G,R,EN=pickle.load(open('gl.pkl','rb'));B0=1522+45;AS,DE=60,20  # caixa: linha de base em AS
def base(a):return B0+80*round((a+45-B0)/80)
# recorte
g={}
for ch,L in G.items():
    L=[q for q in L if 420<q[2]<1500] or L;L=sorted(L,key=lambda q:-n[q[0]])[:12];b=base(L[0][0])
    def pega(q):
        b=base(q[0]);x0,x1=q[2]-4,q[3]+4;t=c[b-AS:b+DE,x0:x1].copy();t[t<.06]=0
        if ch=='"':t[:,:3]=0;t[:,-3:]=0
        return t
    P=[pega(q) for q in L];w=int(np.median([p.shape[1] for p in P]));P=[p for p in P if p.shape[1]==w] or [P[0]];med=np.median(np.stack(P),0) if len(P)>2 else P[0]
    g[ch]=min(P,key=lambda p:np.abs(p-med).sum());g[ch]=np.clip(g[ch]/np.percentile(g[ch][g[ch]>.7],80),0,1)
# espacos: gap(a,b)=ra[a]+lb[b] (+sp)
eq=[];ys=[];ch=sorted(G);ix={q:i for i,q in enumerate(ch)};N=len(ch);par={}
for (a,b),t in zip(R,EN):
    col=(c[a-2:b+2]>.45).any(0).astype(int);d=np.diff(np.r_[0,col,0]);S=[(x,y) for x,y in zip(np.where(d==1)[0],np.where(d==-1)[0]) if y-x>1]
    sq=[];esp=False
    for q in t:
        if q==' ':esp=True;continue
        for r in ('""' if q=='"' else q):sq.append((r,esp));esp=False
    if len(sq)!=len(S):continue
    dup=0
    for i in range(1,len(S)):
        A,Bq=sq[i-1][0],sq[i][0]
        if A=='"' and Bq=='"' and not sq[i][1] and dup==0:par.setdefault('asp',[]).append(S[i][0]-S[i-1][1]);dup=1;continue
        dup=0;r=np.zeros(2*N+1);r[ix[A]]=1;r[N+ix[Bq]]=1;r[-1]=sq[i][1];eq.append(r);ys.append(S[i][0]-S[i-1][1])
eq=np.array(eq);ys=np.array(ys,float);sol=np.linalg.solve(eq.T@eq+.05*np.eye(2*N+1),eq.T@ys);RB={q:sol[i] for q,i in ix.items()};LB={q:sol[N+i] for q,i in ix.items()};SP=sol[-1];ASP=float(np.median(par['asp']))
print('erro espaco',np.abs(eq@sol-ys).mean().round(2),'SP',SP.round(1),'aspas',ASP)
# acentos em 8x
def des(w,h,f):
    a=np.zeros((h*8,w*8),np.uint8);f(a);return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
P=lambda L:np.array([[int(x*8),int(y*8)] for x,y in L],np.int32)
agudo=des(16,14,lambda a:cv2.fillPoly(a,[P([(8,1.5),(14.2,1.5),(7.4,11),(3.2,11)])],255))
circ=des(24,14,lambda a:cv2.fillPoly(a,[P([(9.6,1.5),(14.4,1.5),(21,11),(16,11),(12,5.6),(8,11),(3,11)])],255))
def ft(a):
    X=np.linspace(2.8,21.2,80);Y=6.2-2.0*np.sin((X-2.8)/18.4*2*np.pi);cv2.polylines(a,[P(list(zip(X,Y)))],False,255,int(4.0*8),cv2.LINE_AA)
til=des(24,13,ft)
def fc(a):cv2.polylines(a,[P([(7,0),(6,4.2),(8.6,4.8),(10,6.8),(9.4,9.2),(7,10.6),(3.6,10.6)])],False,255,int(3.2*8),cv2.LINE_AA)
ced=des(14,14,fc)
def topo(m):return int(np.where((m>.4).any(1))[0][0])
def cola(m,ac,cx,y):  # y = linha de baixo do acento
    m=m.copy();h,w=ac.shape;x=int(round(cx-w/2))
    pe=max(0,-x);pd=max(0,x+w-m.shape[1]);m=np.pad(m,((0,0),(pe,pd)));x+=pe
    m[y-h:y,x:x+w]=np.maximum(m[y-h:y,x:x+w],ac);return m,pe,pd
def cx(m):
    q=np.where((m>.4).any(0))[0];return (q[0]+q[-1]+1)/2
ext={}
def novo(q,b,ac,dx=0,dot=False):
    m=g[b].copy();t=topo(m)
    if dot:
        l=(m>.3).any(1);ys_=np.where(l)[0];gap=[y for y in range(ys_[0],ys_[-1]) if not l[y]];m[:gap[-1]+1]=0;t=topo(m)
    r,pe,pd=cola(m,ac,cx(m)+dx,t-1);g[q]=r;ext[q]=(b,pe,pd)
xt=topo(g['o'])
for q,b in zip('áéóú','aeou'):novo(q,b,agudo,1.5)
novo('í','i',agudo,2.5,True)
for q,b in zip('âêô','aeo'):novo(q,b,circ)
for q,b in zip('ãõ','ao'):novo(q,b,til)
m=g['c'].copy();h=ced.shape[0];x=int(cx(m)-6);m[AS-1:AS-1+h,x:x+14]=np.maximum(m[AS-1:AS-1+h,x:x+14],ced);g['ç']=m;ext['ç']=('c',0,0)
g['q']=g['p'][:,::-1].copy();ext['q']=('q',0,0);LB['q']=LB['d'];RB['q']=RB['d']
for q,(b,pe,pd) in ext.items():
    if b!=q:LB[q]=LB[b];RB[q]=RB[b]
def linha(t):
    # devolve alfa (AS+DE, largura)
    x=0.;it=[];ant=None;esp=False;aspa=False
    for q in t:
        if q==' ':esp=True;continue
        for j,r in enumerate('""' if q=='"' else q):
            if j==1:x+=ASP
            elif ant is not None:x+=RB[ant]+LB[r]+(SP if esp else 0)
            m=g[r];pe=4+(ext[r][1] if r in ext else 0);pd=4+(ext[r][2] if r in ext else 0);it.append((m,x-pe));x+=m.shape[1]-pe-pd;ant=r;esp=False
    W=int(x)+24;o=np.zeros((AS+DE,W),np.float32)
    for m,p in it:
        i=int(round(p+12));o[:,i:i+m.shape[1]]=np.maximum(o[:,i:i+m.shape[1]],m)
    return o
# sombra: k=(1-a)(1-s*blur(desloc(a)))
def sombra(a,s,sg,dx,dy):return (1-a)*(1-np.clip(s*cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0])),(0,0),sg),0,1))
if __name__=='__main__':
    q=(slice(1600,2150),slice(450,1450));a=c[q];kk=k[q];best=min((float(np.abs(sombra(a,s,sg,dx,dy)-kk).mean()),s,sg,dx,dy) for s in(.8,1.1,1.4,1.8) for sg in(1.5,2,2.5,3,4) for dx in(0,1,2,3) for dy in(0,1,2,3));print('sombra',best)
    T=open('pt.txt',encoding='utf-8').read().split('\n');falta=set(''.join(T))-set(g)-{' '};print('falta',falta);print([(int(linha(t).shape[1]),t[:20]) for t in T if t and linha(t).shape[1]>1500])
    im=np.zeros((80*18,1500),np.float32)
    for i,t in enumerate(T[2:20]):
        if t:l=linha(t);im[80*i:80*i+80,20:20+l.shape[1]]=l[:,:1480]
    cv2.imwrite('pt.png',(im[:1000]*255).astype(np.uint8))
