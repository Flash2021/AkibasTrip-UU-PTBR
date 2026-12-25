# camada (k,c) de cada idioma na multidao, por fase de 1/3 px; I = k*B + c*V
import numpy as np,cv2,sys
from concurrent.futures import ProcessPoolExecutor as P
H,W=1080,1920;S=H*W*3//2;X0,X1=240,1680;R=lambda n:np.memmap(n,np.uint8,'r').reshape(-1,S)
D=dict(jp=111,kr=111,sc=111,ch=61);VEL={k:3.332 for k in D};N0=962;F0,F1=1088,1364
V=(np.load('V.npy')[:,X0:X1]*235-16)/219
def veloc(k):
    v=R(k+'.yuv');f=lambda n:np.clip(v[n-960][:H*W].reshape(H,W)[:,600:1320].astype(np.float32)-cv2.blur(v[n-960][:H*W].reshape(H,W)[:,600:1320].astype(np.float32),(45,45))-45,0,None).mean(1);o=[]
    for n in range(965,1100,15):
        m=120;p,q=f(n),f(n+m);p=p-p.mean();q=q-q.mean();c=400;r=[(p[60+z:1020]*q[60:1020-z]).sum()/(np.linalg.norm(p[60+z:1020])*np.linalg.norm(q[60:1020-z])+1e-6) for z in range(c-5,c+6)];i=int(np.argmax(r))
        if 0<i<10 and r[i]>.6:a,b,d=r[i-1:i+2];o.append((c-5+i+.5*(a-d)/(a-2*b+d))/m)
    return o
def mk(k,n):
    m=np.load(k+'_m.npy',mmap_mode='r');i=int(round(3.332*(n-962)));o=np.zeros((H,X1-X0),bool);q=np.asarray(m[max(i,0):i+H,X0:X1]);o[:len(q)]=q>0;return o
def pos(k,n):
    q=int(round(3*VEL[k]*(n-N0)));return q//3,q%3
def ajusta(a):
    k,fonte,VV=a;VEL.update(VV);cv2.setNumThreads(1);src=R(k+'.yuv');bg=R(fonte);alt=int(3.34*(F1-min(D[k],111)-N0+60))+H+4;w=X1-X0
    A=np.zeros((3,5,alt,w),np.float32);prim=fonte=='mult.yuv'
    for t in range(F0,F1):
        n=t-D[k];I=src[n-960][:H*W].reshape(H,W)[:,X0:X1].astype(np.float32);B=bg[t-1088][:H*W].reshape(H,W)[:,X0:X1].astype(np.float32)
        ok=np.ones((H,w),np.float32)
        b=np.ones((H,w),bool)
        for j in D:
            if j!=k:b&=mk(j,t-D[j])
        ok[b]=0
        i,f=pos(k,n);s=slice(i,i+H);z=A[f]
        z[0,s]+=ok*B*B;z[1,s]+=ok*B*V;z[2,s]+=ok*V*V;z[3,s]+=ok*B*I;z[4,s]+=ok*V*I
    # junta fases vizinhas so onde falta amostra
    bb,bv,vv,bi,vi=[A[:,j] for j in range(5)];lam=60.;bb=bb+lam*900/30;bi=bi+lam*900/30  # puxa k para 1
    vv=vv+1e-3;det=bb*vv-bv*bv;K=(bi*vv-vi*bv)/det;C=(bb*vi-bv*bi)/det
    pouco=vv<8;K[pouco]=1;C[pouco]=0
    # so perto de letras
    m=np.load(k+'_m.npy')[:, X0:X1];M=np.zeros((alt,w),np.uint8);q=m[:alt];M[:len(q)]=q>0;M=cv2.dilate(M,np.ones((21,21),np.uint8))>0
    K[:,~M]=1;C[:,~M]=0;np.save(k+'_K.npy',K.clip(0,1).astype(np.float32));np.save(k+'_C.npy',C.clip(0,240).astype(np.float32));return k,round(float((K[1]<.9).mean()),4)
def difunde(x,b):
    # preenche b suavemente (piramide empurra-puxa) e devolve float
    w=(~b).astype(np.float32);P=[(x*w,w)]
    while min(P[-1][0].shape)>4:P.append((cv2.pyrDown(P[-1][0]),cv2.pyrDown(P[-1][1])))
    a=P[-1][0]/np.maximum(P[-1][1],1e-6)
    for p,q in P[-2::-1]:
        a=cv2.pyrUp(a,dstsize=(p.shape[1],p.shape[0]));k=np.clip(q,0,1);a=np.where(q>1e-4,(p/np.maximum(q,1e-4))*k+a*(1-k),a)
    return np.where(b,a,x)
def funde(a):
    t,VV=a;VEL.update(VV);cv2.setNumThreads(1);nu=0;de=0;cu=0;cd=0
    C0=np.load('C.npy',mmap_mode='r');CY=np.asarray(C0[:H*W]).reshape(H,W).astype(np.float32);CC=np.asarray(C0[H*W:]).reshape(2,H//2,W//2).astype(np.float32)
    ys=[]
    for k in D:
        n=t-D[k];o=R(k+'.yuv')[n-960];I=o[:H*W].reshape(H,W).astype(np.float32)-16;uv=o[H*W:].reshape(2,H//2,W//2).astype(np.float32)
        kk=np.ones((H,W),np.float32);cc=np.zeros((H,W),np.float32)
        if n<1310:
            i,f=pos(k,n);q=np.load(k+'_K.npy',mmap_mode='r')[f,i:i+H];kk[:len(q),X0:X1]=q;q=np.load(k+'_C.npy',mmap_mode='r')[f,i:i+H];cc[:len(q),X0:X1]=q*V[:len(q)]
        kk=np.minimum(kk,cv2.erode(kk,np.ones((3,3))));p=np.clip((kk-.86)/.1,0,1)**2
        nu=nu+p*(I-cc)/np.maximum(kk,.05);de=de+p
        k2=cv2.resize(cv2.erode(kk,np.ones((3,3))),(W//2,H//2),interpolation=cv2.INTER_AREA);p2=np.clip((k2-.8)/.15,0,1)**2
        cu=cu+p2*(128+(uv-128)/np.maximum(k2,.1));cd=cd+p2
    y=nu/np.maximum(de,1e-6)+16;b=de<.02;c=cu/np.maximum(cd,1e-6);bc=cd<.05
    p=0.
    if t<1175:
        h=lambda q:(q-cv2.GaussianBlur(q,(0,0),4))[~b];u,v=h(y),h(CY);p=float(np.clip((u@v)/(v@v),0,1));p=0. if p<.03 else p
    if b.any():
        base=y-p*CY;z=difunde(base,b);gr=base-cv2.GaussianBlur(base,(0,0),2);gb=cv2.dilate(b.astype(np.uint8),np.ones((13,13)))>0
        rg=np.random.default_rng(t);g=np.zeros_like(gr);falta=b.copy()
        for _ in range(12):
            dy,dx=int(rg.integers(-150,150)),int(rg.integers(-150,150));q=np.roll(gr,(dy,dx),(0,1));l=~np.roll(gb,(dy,dx),(0,1))&falta;g[l]=q[l];falta&=~l
        y=np.where(b,z+p*CY+np.clip(g,-14,14),y)
    if bc.any():c=np.stack([np.where(bc,difunde(q-p*r,bc)+p*r,q) for q,r in zip(c,CC)])
    return t,round(float(b.mean()*100),3),np.concatenate([y.clip(0,255).round().astype(np.uint8).ravel(),c.clip(0,255).round().astype(np.uint8).ravel()])
if __name__=='__main__':
    with P(4) as x:
        vs=dict(zip(D,x.map(veloc,D)));VV={k:float(np.median(v)) for k,v in vs.items()};print(VV,{k:np.round(v,4).tolist()[:5] for k,v in vs.items()})
        np.save('vv.npy',VV,allow_pickle=True)
        print(list(x.map(ajusta,[(k,'mult.yuv',VV) for k in D])))
        o=np.memmap('mult2.yuv',np.uint8,'w+',shape=(1470-1088,S));L=[]
        for t,b,q in x.map(funde,[(t,VV) for t in range(1088,1470)],chunksize=6):o[t-1088]=q;L.append(b)
        print('buraco',L[::25],max(L))
