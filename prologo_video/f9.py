import numpy as np,cv2,sys
from concurrent.futures import ProcessPoolExecutor as P
H,W=1080,1920;S=H*W*3//2;R=lambda n,m='r':np.memmap(n,np.uint8,m).reshape(-1,S)
D=dict(jp=111,kr=111,sc=111,ch=61);A,Z=1088,1470;al=np.load('alin.npy');EXT=9;LIM=3
MAT=lambda t:t<1362 and (t<1088 or (al[t-1072][1]==0 and al[t-1072][2]<.022))
from cam import difunde
CID=np.load('C.npy');CC=CID.astype(np.float32)
def sp(o):return [np.asarray(o[:H*W]).reshape(H,W).astype(np.float32)]+[q for q in np.asarray(o[H*W:]).reshape(2,H//2,W//2).astype(np.float32)]
CP=sp(CID)
def mk(k,t):
    v,i0=(4.2075,1000) if k=='us' else (3.332,962);n=t-D.get(k,0);m=np.load(k+'_m.npy',mmap_mode='r');i=int(round(v*(n-i0)));o=np.zeros((H,W),np.uint8);q=np.asarray(m[i:i+H]);o[:len(q)]=q>0
    return cv2.dilate(o,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(EXT,EXT)))>0
def baixa(m):return cv2.dilate(cv2.resize(m.astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_NEAREST),np.ones((3,3)))>0
def p1(t):
    cv2.setNumThreads(1);nu=[0,0,0];de=[0,0]
    for k in D:
        x=sp(R(k+'.yuv')[t-D[k]-960]);m=mk(k,t);w=(~m).astype(np.float32);w=np.minimum(w,cv2.blur(w,(9,9)))**2;w2=(~baixa(m)).astype(np.float32)
        nu[0]=nu[0]+x[0]*w;nu[1]=nu[1]+x[1]*w2;nu[2]=nu[2]+x[2]*w2;de[0]=de[0]+w;de[1]=de[1]+w2
    b,b2=de[0]<1e-4,de[1]<.5;o=[nu[0]/np.maximum(de[0],1e-6),nu[1]/np.maximum(de[1],1e-6),nu[2]/np.maximum(de[1],1e-6)]
    return t,np.concatenate([q.clip(0,255).round().astype(np.uint8).ravel() for q in o]),np.packbits(b),np.packbits(b2)
def le(t):
    o=sp(R('m4.yuv')[t-A]);h=np.load('m4_b.npy',mmap_mode='r')[t-A];h2=np.load('m4_b2.npy',mmap_mode='r')[t-A];return o,np.unpackbits(h).reshape(H,W)>0,np.unpackbits(h2).reshape(H//2,W//2)>0
def nb(x,v,s):
    v=v.astype(np.float32);return cv2.GaussianBlur(x*v,(0,0),s)/np.maximum(cv2.GaussianBlur(v,(0,0),s),1e-3)
def p2(t):
    cv2.setNumThreads(1);M,b,b2=le(t);tot=b.mean()
    if not b.any():return t,0.,0.,R('m4.yuv')[t-A].copy()
    fal,fal2=b.copy(),b2.copy();ts=sorted([u for u in range(max(A,t-LIM),min(1362,t+LIM+1)) if MAT(u)],key=lambda u:(abs(u-t),u))
    for u in ts:
        if fal.sum()<150:break
        us=sp(R('us.yuv')[u]);mu=mk('us',u);mu2=baixa(mu);l=fal&~mu;l2=fal2&~mu2
        if l.sum()<max(100,.12*fal.sum()):continue
        # membrana: a diferenca e casada exatamente na borda do buraco (sem degrau)
        for j,ll,ff,mm,s in((0,l,fal,mu,2.5),(1,l2,fal2,mu2,1.5),(2,l2,fal2,mu2,1.5)):
            ok=~(ff|mm);d=difunde(nb(M[j]-us[j],ok,s),~ok);M[j]=np.where(ll,us[j]+d,M[j])
        fal&=~l;fal2&=~l2
    # pouco que resta: difusao, tirando a cidade nitida na fusao
    p=0.
    if t<1175:h=lambda q:(q-cv2.GaussianBlur(q,(0,0),4))[~b];u,v=h(M[0]),h(CP[0]);p=float(np.clip((u@v)/(v@v),0,1))
    r=fal.mean()
    for j,ll in((0,fal),(1,fal2),(2,fal2)):
        if ll.any():
            q=M[j]-p*CP[j];z=difunde(q,ll)
            if j==0:gr=q-cv2.GaussianBlur(q,(0,0),2);g=np.roll(gr,97,0);g[np.roll(cv2.dilate(b.astype(np.uint8),np.ones((9,9)))>0,97,0)]=0;z=z+np.clip(g,-14,14)
            M[j]=np.where(ll,z+p*CP[j],M[j])
    return t,float(tot*100),float(r*100),np.concatenate([q.clip(0,255).round().astype(np.uint8).ravel() for q in M])
if __name__=='__main__' and sys.argv[1]=='v':
    T=[1104,1118,1134,1150,1168,1187,1200,1230]
    with P(4) as x:r=list(x.map(p2,T))
    def im(q):return cv2.cvtColor(np.asarray(q).reshape(H*3//2,W),cv2.COLOR_YUV2BGR_I420)[430:930,310:1610]
    old=R('mult.yuv');print([(q[0],round(q[1],1),round(q[2],2)) for q in r])
    cv2.imwrite('v.jpg',np.vstack([np.hstack([im(old[q[0]-A]),im(q[3])]) for q in r[:4]]));cv2.imwrite('v2.jpg',np.vstack([np.hstack([im(old[q[0]-A]),im(q[3])]) for q in r[4:]]))
elif __name__=='__main__':
    with P(5) as x:
        if sys.argv[1]=='1':
            o=np.memmap('m4.yuv',np.uint8,'w+',shape=(Z-A,S));b=[];b2=[]
            for t,q,h,h2 in x.map(p1,range(A,Z),chunksize=6):o[t-A]=q;b.append(h);b2.append(h2)
            np.save('m4_b.npy',np.stack(b));np.save('m4_b2.npy',np.stack(b2))
        else:
            o=np.memmap('mult2.yuv',np.uint8,'r+',shape=(Z-A,S));L=[]
            for t,a,r,q in x.map(p2,range(A,Z),chunksize=4):o[t-A]=q;L.append((round(a,1),round(r,2)))
            print('coberto nos 4 / resto inventado %',L[::25],max(q[1] for q in L))
