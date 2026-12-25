import sys;sys.path.insert(0,'.')
import numpy as np,cv2,os
from concurrent.futures import ProcessPoolExecutor as P
H,W=1080,1920;S=H*W*3//2;T0=1574;R=lambda n:np.memmap(n,np.uint8,'r').reshape(-1,S)
V0=4.208439826965332;B0=1567;ULT=6127
def prepara():
    import letra as L
    T=open('pt.txt',encoding='utf-8').read().strip('\n').split('\n');ln=sum(1 for t in T);vaz=sum(1 for t in T if not t)
    extra=(ULT-B0-80*(ln-1))/vaz;print('linhas',ln,'extra por paragrafo',round(extra,1))
    y=B0;alt=ULT+60+1200;a=np.zeros((alt,W),np.float32)
    for t in T:
        if not t:y+=80+extra;continue
        l=L.linha(t);c=np.where((l>.4).any(0))[0];x=int(round(960-(c[0]+c[-1])/2));b=int(round(y));a[b-L.AS:b+L.DE,x:x+l.shape[1]]=np.maximum(a[b-L.AS:b+L.DE,x:x+l.shape[1]],l);y+=80
    k=L.sombra(a,1.8,2.5,1,2);np.save('pt_a.npy',a);np.save('pt_k.npy',k)
    z=np.load('camada.npz');n=z['n'][:,None];m=((z['k'].astype(np.float32)<.93)|(z['c'].astype(np.float32)>10))&(z['c'].astype(np.float32)>-60)
    nu=(z['c'].astype(np.float32)>90).astype(np.uint8);nu=cv2.dilate(nu,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)));np.save('en_m.npy',nu)
    A,q=np.load('vin.npy');A[A==0]=0;f=(A==0).astype(np.uint8);X=(A/235*255).clip(0,255).astype(np.uint8);X=cv2.inpaint(X,f,6,cv2.INPAINT_NS).astype(np.float32)/255
    np.save('V.npy',cv2.GaussianBlur(cv2.resize(X,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),12).clip(0,1))
def pega(a,pos,fill):
    i=int(np.floor(pos));f=pos-i;o=np.full((H+1,W),fill,np.float32);s0=max(i,0);e=min(i+H+1,len(a))
    if e>s0:o[s0-i:e-i]=a[s0:e]
    return o[:-1]*(1-f)+o[1:]*f
Q={};SEM=False
def c(n):
    if n not in Q:Q[n]=np.load(n,mmap_mode='r')
    return Q[n]
sp=lambda o:(np.asarray(o[:H*W]).reshape(H,W).astype(np.float32),np.asarray(o[H*W:]).reshape(2,H//2,W//2).astype(np.float32))
lado=lambda y:np.concatenate([y[:,:60],y[:,-60:]],1)
def f(t):
    cv2.setNumThreads(1);y,uv=sp(R('us.yuv')[t]);info=None
    if t<1088:
        E,C=sp(c('E.npy')),sp(c('C.npy'));e,g,u=lado(E[0])-16,lado(C[0])-16,lado(y)-16
        if t<130:w=float((e*u).sum()/(e*e).sum());B=(16+w*(E[0]-16),128+w*(E[1]-128));info=w
        elif t<680:B=E
        elif t<812:
            d=g-e;w=float(np.clip(((u-e)*d).sum()/(d*d).sum(),0,1));B=(E[0]*(1-w)+C[0]*w,E[1]*(1-w)+C[1]*w);info=w
        else:B=C
        i=V0*t;m=np.zeros((H,W),np.uint8);q=np.asarray(c('en_m.npy')[int(round(i)):int(round(i))+H]);m[:len(q)]=q
        if t>=1000:
            j=int(round(4.2075*(t-1000)));q=np.asarray(c('us_m.npy')[j:j+H]);m[:len(q)]|=(q>0).astype(np.uint8)
        a=cv2.blur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32),(5,5));a2=cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA)
        y=y*(1-a)+B[0]*a;uv=uv*(1-a2)+B[1]*a2
    elif t<1465:
        b,q=sp(R('mult3.yuv')[t-1088]);g=1.
        if t>=1362:g=float(c('ganho.npy')[t-1362]);b=16+(b-16)*g;q=128+(q-128)*g
        y,uv=b,q;info=g
    if SEM:return t,y,uv,(B[0] if t<1088 else None)
    p=V0*t;a=pega(c('pt_a.npy'),p,0);k=pega(c('pt_k.npy'),p,1);Vg=c('V.npy');lz=1.
    if t<130:lz=min(1.,max(0.,info or 0))

    y=y*k+a*(16*(1-lz)*0+235*Vg*lz);k2=cv2.resize(1-(1-k)*1.,(W//2,H//2),interpolation=cv2.INTER_AREA);uv=128+(uv-128)*k2
    return t,np.concatenate([y.clip(0,255).round().astype(np.uint8).ravel(),uv.clip(0,255).round().astype(np.uint8).ravel()])
def ganho():
    # escurecimento final da versao US: razao com a filmagem limpa, suavizada
    us,mu=R('us.yuv'),R('mult3.yuv');r=[]
    for t in range(1362,1470):
        a,b=lado(sp(us[t])[0])-16,lado(sp(mu[t-1088])[0])-16;r.append(np.median(a.ravel()[::7])/max(np.median(b.ravel()[::7]),.5))
    r=np.array(r);g=np.array([np.median(r[max(0,i-5):i+6]) for i in range(len(r))]);g=np.convolve(np.pad(g,4,'edge'),np.ones(9)/9,'valid');np.save('ganho.npy',g);print('ganho',g[::12].round(2))
    # luz do texto: brilho das letras inglesas ao longo do fim
    V=np.load('V.npy');m=np.load('us_m.npy');l=[]
    for t in range(1362,1450,4):
        y=sp(us[t])[0];q=y/np.maximum(V,.3);j=int(round(4.2075*(t-1000)));M=np.zeros((H,W),bool);z=m[j:j+H]>0;M[:len(z)]=z;l.append((t,round(float(np.percentile(q[M],97)),0) if M.sum()>500 else None))
    print(l)
if __name__=='__main__':
    if sys.argv[1]=='prep':prepara();ganho();sys.exit()
    ini,fim,nome=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    import subprocess
    G=sys.argv[5];cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-']
    if ini==0:cmd+=['-i',G+'/lang_us/movie/mov_110_prologue_win32.mp4','-map','0:v','-map','1:a','-c:a','copy']
    p=subprocess.Popen(cmd+['-c:v','libx264','-profile:v','main','-level','4.0','-preset','fast','-crf','15','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-movflags','+faststart',nome],stdin=subprocess.PIPE)
    with P(4) as x:
        for t,o in x.map(f,range(ini,fim),chunksize=6):p.stdin.write(o.tobytes())
    p.stdin.close();print(p.wait())
