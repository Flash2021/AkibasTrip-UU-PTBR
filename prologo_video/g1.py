import sys;from f9 import *;import f9,cam
from cam import V as VG,X0,X1,VEL
VEL.update(np.load('vv.npy',allow_pickle=True).item())
def difunde(x,b):
    # Laplace de verdade (grosso->fino): so as bordas do buraco mandam
    ys=np.where(b.any(1))[0]
    if not len(ys):return x.copy()
    a0,a1=max(ys[0]-24,0),min(ys[-1]+25,x.shape[0]);X=x[a0:a1].astype(np.float32);B=b[a0:a1];P=[(X,(~B).astype(np.float32))]
    for _ in range(5):
        p,w=P[-1];h,l=p.shape;sz=((l+1)//2,(h+1)//2)
        if min(sz)<8:break
        q=lambda z:cv2.resize(cv2.copyMakeBorder(z,0,h%2,0,l%2,cv2.BORDER_REPLICATE),sz,interpolation=cv2.INTER_AREA)
        n,d=q(p*w),q(w);P.append((n/np.maximum(d,1e-6),(d>1e-3).astype(np.float32)))
    a=None
    for i in range(len(P)-1,-1,-1):
        p,w=P[i];l=w<.5
        if a is None:
            g=cv2.GaussianBlur(p*w,(0,0),25)/np.maximum(cv2.GaussianBlur(w,(0,0),25),1e-6);a=np.where(l,g,p)
        else:a=np.where(l,cv2.resize(a,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_LINEAR),p)
        a=a.astype(np.float32)
        if l.any():
            for _ in range(60 if i>1 else 24 if i==1 else 14):a=np.where(l,cv2.blur(a,(3,3)),a)
    o=x.astype(np.float32).copy();o[a0:a1]=np.where(B,a,X);return o
def m0(k,t):
    f9.EXT=1;return mk(k,t)
def nb(x,v,s):
    v=v.astype(np.float32);return cv2.GaussianBlur(x*v,(0,0),s)/np.maximum(cv2.GaussianBlur(v,(0,0),s),1e-3)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
import os
PL=sp(np.load('placa.npy')) if os.path.exists('placa.npy') else None
PV=lambda k,t:int(round(3.3362*(t-D[k]-962)))
ALT=2700
def dist(m):return cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,3)
def mede(k):
    # escurecimento real em volta das letras: I_k / fundo limpo das outras
    cv2.setNumThreads(1);a=np.zeros((ALT,W),np.float32);b=np.zeros((ALT,W),np.float32)
    for t in range(1024 if k=='ch' else 1074,1364):
        x=sp(R(k+'.yuv')[t-D[k]-960])[0]-16;d=dist(m0(k,t));anel=(d>0)&(d<16)
        if t<1086:B=CP[0]-16;ok=anel
        else:
            nu=0;de=0
            for q in D:
                if q!=k:w=(dist(m0(q,t))>16).astype(np.float32);nu=nu+w*(sp(R(q+'.yuv')[t-D[q]-960])[0]-16);de=de+w
            B=nu/np.maximum(de,1);ok=anel&(de>0)
        i=PV(k,t);w=ok.astype(np.float32);a[i:i+H]+=w*x*B;b[i:i+H]+=w*B*B
    s=lambda q:cv2.GaussianBlur(q,(0,0),.7)
    r=(s(a)+20000)/(s(b)+20000);np.save(k+'_r.npy',r.clip(.6,1.15));return k,int((b>1e4).sum()),np.percentile(r[b>1e4],[1,10,50,90,99]).round(3).tolist()
def fonte(k,t):
    if k=='us':
        x=sp(R('us.yuv')[t]);f9.EXT=9;m=mk('us',t);return x,(~m).astype(np.float32),(~baixa(m)).astype(np.float32)
    x=sp(R(k+'.yuv')[t-D[k]-960]);m=m0(k,t);d=dist(m);i=PV(k,t);r=np.asarray(np.load(k+'_r.npy',mmap_mode='r')[i:i+H])
    x[0]=np.where((d>0)&(d<16),(x[0]-16)/r+16,x[0]);w=np.where(d<=2.5,0,.02+.98*np.clip(d/14,0,1)**2)
    return x,w.astype(np.float32),(~baixa(m)).astype(np.float32)
def g(t):
    cv2.setNumThreads(1);nu=[0,0,0];de=[0,0]
    for k in D:
        x,w,w2=fonte(k,t);nu[0]=nu[0]+x[0]*w;nu[1]=nu[1]+x[1]*w2;nu[2]=nu[2]+x[2]*w2;de[0]=de[0]+w;de[1]=de[1]+w2
    M=[nu[0]/np.maximum(de[0],1e-6),nu[1]/np.maximum(de[1],1e-6),nu[2]/np.maximum(de[1],1e-6)]
    f,f2=de[0]<2e-4,de[1]<.5;tot=f.mean()*100
    if MAT(t) and f.any():
        us,w,w2=fonte('us',t);u,u2=w<2e-4,w2<.5
        for j,ff,uu,s in((0,f,u,2.5),(1,f2,u2,1.5),(2,f2,u2,1.5)):
            ok=~(ff|uu);dd=difunde(nb(M[j]-us[j],ok,s),~ok);M[j]=np.where(ff&~uu,us[j]+dd,M[j])
        f&=u;f2&=u2
    p=0.
    if t<1175:h=lambda q:(q-cv2.GaussianBlur(q,(0,0),4))[~f];a,v=h(M[0]),h(CP[0]);p=float(np.clip((a@v)/(v@v),0,1))
    for j,ll in((0,f),(1,f2),(2,f2)):
        if ll.any():
            q=M[j]-p*CP[j];z=difunde(nb(q,~ll,1.5) if j==0 else q,ll)
            if PL is not None and t>=1165:
                dd=difunde(nb(M[j]-PL[j],~ll,2),ll);kk=31 if j==0 else 15;dv=np.abs(difunde(nb(M[j]-PL[j],~ll,3),ll));e=cv2.GaussianBlur(cv2.erode(np.exp(-(dv/11)**2),np.ones((kk,kk))),(0,0),kk/5);z=e*(PL[j]+dd-p*CP[j])+(1-e)*z
            if j==0:
                gr=q-nb(q,~ll,2);sg=difunde(nb(np.abs(gr),~ll,5),ll)+.2;gr=gr/sg;e=cv2.dilate(ll.astype(np.uint8),el(9))>0;n=np.zeros_like(gr);r=ll.copy()
                for dy in(97,-97,61,-61,151,-151):s=np.roll(gr,dy,0);l=r&~np.roll(e,dy,0);n[l]=s[l];r&=~l
                z=z+np.clip(n*sg,-14,14)
            M[j]=np.where(ll,z+p*CP[j],M[j])
    return t,float(tot),float(f.mean()*100),np.concatenate([q.clip(0,255).round().astype(np.uint8).ravel() for q in M])
if __name__=='__main__':
    if sys.argv[1]=='m':
        with P(4) as x:print(list(x.map(mede,list(D))))
    elif sys.argv[1]=='v':
        T=[1120,1146,1162,1170,1178,1186,1194,1210]
        with P(4) as x:r=list(x.map(g,T))
        im=lambda q:cv2.cvtColor(np.asarray(q).reshape(H*3//2,W),cv2.COLOR_YUV2BGR_I420)[430:930,310:1610]
        old=R('m3a.yuv');print([(q[0],round(q[1],2),round(q[2],2)) for q in r])
        for a,n in((0,'v.jpg'),(4,'v2.jpg')):cv2.imwrite(n,np.vstack([np.hstack([im(old[q[0]-A]),im(q[3])]) for q in r[a:a+4]]))
    else:
        o=np.memmap('mult3.yuv',np.uint8,'w+',shape=(Z-A,S));L=[]
        with P(5) as x:
            for t,a,b,q in x.map(g,range(A,Z),chunksize=4):o[t-A]=q;L.append((round(a,2),round(b,2)))
        print(L[::25],max(L))
        if PL is None:np.save('placa.npy',np.median(np.asarray(o[1176-A:1360-A:7]),0).astype(np.uint8))
