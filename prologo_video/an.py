import numpy as np,subprocess,sys,cv2
FF='ffmpeg';G=sys.argv[1]
def le(l,s=1,vf='scale=480:270',w=480,h=270):
    b=subprocess.run([FF,'-v','error','-i',f'{G}/lang_{l}/movie/mov_110_prologue_win32.mp4','-vf',vf,'-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w)
from concurrent.futures import ThreadPoolExecutor as T
with T(5) as x:V=dict(zip(('us','jp','ch','kr','sc'),x.map(le,('us','jp','ch','kr','sc'))))
np.savez('peq.npz',**V)
for k,v in V.items():
    lado=np.concatenate([v[:,40:230,:40],v[:,40:230,-20:]],2).astype(int) # quase sem texto
    m=lado.mean((1,2));d=np.abs(np.diff(lado,axis=0)).mean((1,2))
    print(k,len(v),'media',m[::60].round(0).astype(int).tolist());print('  dif',d[::1].reshape(-1)[:len(d)//30*30].reshape(-1,30).max(1).round(1).tolist())
for a in('kr','sc','ch'):
    n=min(len(V['jp']),len(V[a]));print(a,'x jp borda',np.abs(V['jp'][:n,:,:40].astype(int)-V[a][:n,:,:40]).mean((1,2))[::60].round(1).tolist())
# rolagem US: correlacao vertical entre quadros 30 distantes
v=V['us'].astype(np.float32)
for t in range(150,1300,150):
    a=cv2.Laplacian(v[t,:,120:360],cv2.CV_32F);b=cv2.Laplacian(v[t+30,:,120:360],cv2.CV_32F);r=[(a[s:]*b[:270-s]).mean() for s in range(5,60)];print(t,5+int(np.argmax(r)),end=' ')
