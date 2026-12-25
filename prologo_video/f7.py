# camada exata do texto ingles: I = k*B + c em coordenada de rolagem
import numpy as np,cv2
H,W=1080,1920;S=H*W*3//2;us=np.memmap('us.yuv',np.uint8,'r').reshape(-1,S)
Y=lambda t:us[t][:H*W].reshape(H,W).astype(np.float32)
E=np.load('E.npy')[:H*W].reshape(H,W).astype(np.float32);C=np.load('C.npy')[:H*W].reshape(H,W).astype(np.float32)
def perf(t,B):return np.clip(Y(t)[:,400:1500]-B[:,400:1500]-60,0,None).mean(1)
def s(t,m,B):
    p,q=perf(t,B),perf(t+m,B);P=p-p.mean();Q=q-q.mean();c=int(m*4.2075);r=[(P[60+z:1020]*Q[60:1020-z]).sum()/(np.linalg.norm(P[60+z:1020])*np.linalg.norm(Q[60:1020-z])) for z in range(c-6,c+7)];i=int(np.argmax(r));a,b,d=r[max(i-1,0):i+2] if 0<i<12 else (0,1,0);return (c-6+i+.5*(a-d)/(a-2*b+d))/m
v=[s(t,150,E) for t in(200,260,320,380,440,500)]+[s(t,150,C) for t in(810,860,900)];print(np.round(v,4));v=float(np.median(v));print('v',v)
alt=int(v*1070)+H+4;n=np.zeros((alt,W),np.float32);sb,si,sbb,sbi=[np.zeros((alt,W),np.float32) for _ in range(4)]
us_t=[t for t in list(range(125,662))+list(range(806,1072)) if abs(((v*t)+.5)%1-.5)<.16];print(len(us_t))
for t in us_t:
    B=E if t<700 else C;i=int(round(v*t));a=slice(140,940);d=slice(i+140,i+940);I=Y(t)[a];b=B[a]
    n[d]+=1;sb[d]+=b;si[d]+=I;sbb[d]+=b*b;sbi[d]+=b*I
n=np.maximum(n,1);vb=sbb/n-(sb/n)**2;k=(sbi/n-sb*si/n/n)/np.maximum(vb,1);k=np.where(vb>25,k,1);k=np.clip(k,0,1);c=si/n-k*sb/n
np.savez('camada.npz',k=k.astype(np.float16),c=c.astype(np.float16),v=v,n=n[:,0],vb=vb.astype(np.float16))
r0=int(v*300)+400;print(alt,n[:,900][::400]);x=slice(420,1400)
im=np.hstack([np.clip(k[r0:r0+420,x]*255,0,255),np.clip(c[r0:r0+420,x],0,255)]).astype(np.uint8);cv2.imwrite('cam.png',im)
