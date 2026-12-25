import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor as P
H,W=1080,1920;S=H*W*3//2;off=dict(us=0,jp=960,ch=960,kr=960,sc=960);A,Z=1088,1470
R=lambda n:np.memmap(n,np.uint8,'r').reshape(-1,S)
VEL=dict(us=4.2075,jp=3.332,ch=3.332,kr=3.332,sc=3.332);INI=dict(us=1000,jp=962,ch=962,kr=962,sc=962)
def faixa(k):
    cv2.setNumThreads(1);V=R(k+'.yuv');v=VEL[k];a=INI[k];b=1330 if k!='us' else 1450;alt=int(v*(b-a))+H+4
    s=np.zeros((alt,W),np.float32);c=np.zeros((alt,1),np.float32)
    for n in range(a,b,2):
        f=v*(n-a);i=int(round(f));y=V[n-off[k]][:H*W].reshape(H,W).astype(np.float32);q=(y-cv2.blur(y,(45,45))>14).astype(np.float32)
        s[i:i+H]+=q;c[i:i+H]+=1
    m=((s/np.maximum(c,1)>.8)&(c>4)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(m);ok=st[:,4]>=10;ok[0]=0;m=ok[l].astype(np.uint8)
    np.save(k+'_m.npy',cv2.dilate(cv2.warpAffine(m,np.float32([[1,0,1],[0,1,1]]),(W,alt)),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))));return k,m.mean()
al=np.load('alin.npy')
def masc(k,n):
    m=np.load(k+'_m.npy',mmap_mode='r');i=int(round(VEL[k]*(n-INI[k])));o=np.zeros((H,W),bool);q=np.asarray(m[max(i,0):i+H]);o[:len(q)]=q>0;return o
def difunde(x,b):
    # preenche b suavemente (piramide empurra-puxa) e devolve float
    w=(~b).astype(np.float32);P=[(x*w,w)]
    while min(P[-1][0].shape)>4:P.append((cv2.pyrDown(P[-1][0]),cv2.pyrDown(P[-1][1])))
    a=P[-1][0]/np.maximum(P[-1][1],1e-6)
    for p,q in P[-2::-1]:
        a=cv2.pyrUp(a,dstsize=(p.shape[1],p.shape[0]));k=np.clip(q,0,1);a=np.where(q>1e-4,(p/np.maximum(q,1e-4))*k+a*(1-k),a)
    return np.where(b,a,x)
CID=np.load('C.npy');CY=CID[:H*W].reshape(H,W).astype(np.float32);CC=CID[H*W:].reshape(2,H//2,W//2).astype(np.float32)
def f(t):
    cv2.setNumThreads(1);Ys=[];Cs=[];Ms=[]
    for k,d in(('jp',111),('kr',111),('sc',111),('ch',61),('us',0)):
        if k=='us':
            r=al[t-1072]
            if t>=1360 or r[1]!=0 or r[2]>.022:continue
        n=t-d;o=R(k+'.yuv')[n-off[k]];Ys.append(o[:H*W].reshape(H,W).astype(np.float32));Cs.append(o[H*W:].reshape(2,H//2,W//2).astype(np.float32));Ms.append(masc(k,n))
    Y=np.stack(Ys);C=np.stack(Cs);w=(~np.stack(Ms)).astype(np.float32)
    def junta(X,w):
        w=np.stack([cv2.blur(cv2.erode(q,np.ones((5,5))),(5,5)) for q in w])*(w>0);s=w.sum(0);return (X*(w if X.ndim==3 else w[:,None])).sum(0)/np.maximum(s,1e-9),s<2e-3
    y,b=junta(Y,w);wc=np.stack([cv2.resize(q,(W//2,H//2),interpolation=cv2.INTER_AREA) for q in w]);wc=(wc>.99).astype(np.float32);c,bc=junta(C,wc)
    # na fusao cidade->multidao, tira a parte nitida da cidade antes de preencher
    p=0.
    if t<1175:
        h=lambda q:(q-cv2.GaussianBlur(q,(0,0),4))[~b];u,v=h(y),h(CY);p=float(np.clip((u@v)/(v@v),0,1));p=0. if p<.03 else p
    if b.any():
        z=difunde(y-p*CY,b)+p*CY;liso=cv2.GaussianBlur(y,(0,0),3);gr=(y-p*CY)-cv2.GaussianBlur(y-p*CY,(0,0),2)
        g=np.roll(gr,61,0);gb=np.roll(b,61,0);g[gb]=0;y=np.where(b,z+np.clip(g,-12,12),y)
    if bc.any():c=np.stack([difunde(q-p*cc,bc)+p*cc for q,cc in zip(c,CC)])
    y8=y.clip(0,255).round().astype(np.uint8);c8=c.clip(0,255).round().astype(np.uint8)
    return t,len(Ys),b.mean()*100,np.concatenate([y8.ravel(),c8.ravel()])
if __name__=='__main__':
    out=np.memmap('mult.yuv',np.uint8,'w+',shape=(Z-A,S));L=[]
    with P(5) as x:
        print(list(x.map(faixa,off)))
        for t,n,b,o in x.map(f,range(A,Z),chunksize=5):out[t-A]=o;L.append((t,n,round(float(b),3)))
    print(L[::25]);print('buraco max',sorted(L,key=lambda q:-q[2])[:5],'quadros com buraco',sum(q[2]>0 for q in L))
    rgb=lambda o:cv2.resize(cv2.cvtColor(o.reshape(-1,W),cv2.COLOR_YUV2BGR_I420),(960,540),interpolation=cv2.INTER_AREA)
    T=[1088,1092,1100,1120,1132,1140,1155,1170,1200,1290];cv2.imwrite('mult.jpg',np.vstack([np.hstack([rgb(np.array(out[t-A])) for t in T[i:i+2]]) for i in range(0,10,2)]),[1,90])
