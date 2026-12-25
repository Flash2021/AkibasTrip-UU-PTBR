import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as T
H,W=1080,1920;S=H*W*3//2
R=lambda n:np.memmap(n,np.uint8,'r').reshape(-1,S)
us=R('us.yuv');F={k:R(k+'_f.yuv') for k in('jp','ch','kr','sc')}
def med(L):
    A=np.stack(L);o=np.empty(S,np.uint8)
    def g(i):o[i:i+200000]=np.median(A[:,i:i+200000],axis=0).round()
    with T(6) as x:list(x.map(g,range(0,S,200000)))
    return o
# quadros da estacao: us 110..670 -> jp -111 ; cidade us 800..1070
def pega(a,b):
    L=[us[t] for t in range(a,b,(b-a)//18)]
    for k,d in(('jp',111),('kr',111),('sc',111),('ch',61)):
        i=[n for n in range(0,F[k].shape[0]) if a+4<=n*8+d<b-4];i=i[::max(1,len(i)//9)];L+=[F[k][n] for n in i]
    print(a,b,len(L));return med(L)
E=pega(150,660);C=pega(810,1060);np.save('E.npy',E);np.save('C.npy',C)
rgb=lambda o:cv2.cvtColor(o.reshape(-1,W),cv2.COLOR_YUV2BGR_I420)
cv2.imwrite('EC.jpg',np.vstack([rgb(E),rgb(C)]),[1,92])
# rolagem: perfil por linha do que e bem mais claro que o fundo
def perf(t,B):
    d=us[t][:H*W].reshape(H,W)[:,300:1620].astype(int)-B[:H*W].reshape(H,W)[:,300:1620];return (np.clip(d-60,0,None)).sum(1).astype(float)
def desl(p,q,mx=140):
    P=p-p.mean();Q=q-q.mean();r=np.array([(P[200+s:900]*Q[200:900-s]).sum()/ (np.linalg.norm(P[200+s:900])*np.linalg.norm(Q[200:900-s])+1) for s in range(0,mx)]);i=int(r.argmax())
    if 0<i<mx-1:a,b,c=r[i-1:i+2];return i+.5*(a-c)/(a-2*b+c),r[i]
    return i,r[i]
for t in(200,300,400,500,600):print(t,[round(desl(perf(t,E),perf(t+k,E))[0],2) for k in(1,2,3,4,5,10,20,25,30)])
for t in(820,900,1000):print(t,[round(desl(perf(t,C),perf(t+k,C))[0],2) for k in(1,2,3,10,20,25,30)])
