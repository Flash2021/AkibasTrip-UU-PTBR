import numpy as np,cv2
H,W=1080,1920;S=H*W*3//2;us=np.memmap('us.yuv',np.uint8,'r').reshape(-1,S);z=np.load('camada.npz');c=z['c'].astype(np.float32);v=float(z['v'])
s=np.zeros((27,48));n=np.zeros((27,48));core=cv2.erode((c>222).astype(np.uint8),np.ones((3,3)))>0
core2=core.copy()
for t in list(range(130,662,3))+list(range(806,1070,3)):
    i=int(round(v*t));m=core[i:i+H];y=us[t][:H*W].reshape(H,W)
    if len(m)<H:m=np.pad(m,((0,H-len(m)),(0,0)))
    q=np.where(m);np.add.at(n,(q[0]//40,q[1]//40),1);np.add.at(s,(q[0]//40,q[1]//40),y[q])
A=s/np.maximum(n,1);A[n<40]=0;np.set_printoptions(linewidth=250);print(A[:, ::3].round().astype(int));np.save('vin.npy',np.stack([A,n]))
