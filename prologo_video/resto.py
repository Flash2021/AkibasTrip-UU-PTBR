import numpy as np,cv2,sys
from concurrent.futures import ProcessPoolExecutor as P
H,W=1080,1920;S=H*W*3//2;v=3.3362;A,Z=1088,1362
def f(a):
    n,vel=a;cv2.setNumThreads(1);m=np.memmap(n,np.uint8,'r').reshape(-1,S);alt=int(vel*(Z-A))+H+4;s=np.zeros((alt,W),np.float32);c=np.zeros((alt,1),np.float32)
    for t in range(A,Z):
        y=m[t-1088][:H*W].reshape(H,W).astype(np.float32);h=cv2.GaussianBlur(y,(0,0),1)-cv2.GaussianBlur(y,(0,0),5);h=np.clip(h,-25,25);i=int(round(vel*(t-1000)))-int(round(vel*88));s[i:i+H]+=h;c[i:i+H]+=1
    r=s/np.maximum(c,1);r[c[:,0]<45]=0;return r
if __name__=='__main__':
    L=[('mult.yuv',v),('mult2.yuv',v),('mult2.yuv',4.2084),('mult2.yuv',2.7)]
    with P(4) as x:R=list(x.map(f,L))
    for l,r in zip(L,R):print(l,'desvio',r[200:-200,260:1660].std().round(3),'pior',np.abs(r[:,260:1660]).max().round(1),'>3:',int((np.abs(r[:,260:1660])>3).sum()))
    cv2.imwrite('resto.png',np.hstack([cv2.resize((128+r*20).clip(0,255).astype(np.uint8),(960,r.shape[0]//2),interpolation=cv2.INTER_AREA) for r in R[:2]]))
