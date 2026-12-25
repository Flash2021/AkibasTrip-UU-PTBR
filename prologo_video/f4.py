import numpy as np,cv2
H,W=1080,1920;S=H*W*3//2;R=lambda n:np.memmap(n,np.uint8,'r').reshape(-1,S)
V={k:R(k+'.yuv') for k in('us','ch')};off={'us':0,'ch':960}
def b(k,n):
    a=V[k][n-off[k]][:H*W].reshape(H,W);return np.concatenate([a[100:1000,:60],a[100:1000,-60:]],1)[::4,::4].astype(np.float32).ravel()
C=np.stack([b('ch',n) for n in range(960,1524)]);U=np.stack([b('us',t) for t in range(1072,1574)])
o=[]
for i,q in enumerate(U):
    if q.mean()<1.5:o.append((i+1072,None,0,0));continue
    g=(C@q)/((C*C).sum(1)+1);e=np.abs(C*g[:,None]-q).mean(1)/q.mean();e[(g>4)|(g<.6)]=9;j=int(e.argmin());o.append((i+1072,960+j-(i+1072-61),round(float(e[j]),3),round(float(g[j]),2)))
p=None
for x in o:
    k=(x[1],x[2]>.05)
    if k!=p:print(x,end=' ')
    p=k
print();print(o[-90::8])
np.save('alin.npy',np.array([(a,b if b is not None else 99,c,d) for a,b,c,d in o]))
