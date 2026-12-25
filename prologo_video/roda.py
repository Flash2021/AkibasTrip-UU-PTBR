import sys,os
sys.path.insert(0,os.getcwd());sys.path.insert(0,'.')
def conf(t):
    import monta,numpy as np,cv2;monta.SEM=True;_,y,uv,B=monta.f(t);d=np.abs(cv2.blur(y-B,(5,5)));return t,round(float(d.max()),1),tuple(int(v) for v in np.unravel_index(d.argmax(),d.shape)),int((d>14).sum())
if __name__=='__main__':
    import monta
    from concurrent.futures import ProcessPoolExecutor as P
    import cv2,numpy as np
    if sys.argv[1]=='ver':
        T=[int(x) for x in sys.argv[3].split(',')]
        with P(5) as x:I=[cv2.cvtColor(o.reshape(-1,1920),cv2.COLOR_YUV2BGR_I420) for t,o in x.map(monta.f,T)]
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack([cv2.resize(q,(960,540),interpolation=cv2.INTER_AREA) for q in I[i:i+2]]) for i in range(0,len(I),2)]),[1,92]);cv2.imwrite('um.png',I[2][300:900,300:1500])
    if sys.argv[1]=='confere':
        with P(5) as x:L=list(x.map(conf,range(90,1088,3),chunksize=6))
        print('piores',sorted(L,key=lambda q:-q[1])[:8])
    if sys.argv[1]=='video':
        sys.argv=['monta.py','v',sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5]];import runpy
        import subprocess
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-','-i',sys.argv[5]+'/lang_us/movie/mov_110_prologue_win32.mp4','-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-profile:v','main','-level','4.0','-preset','fast','-crf','15','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[4]]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        with P(4) as x:
            for t,o in x.map(monta.f,range(int(sys.argv[2]),int(sys.argv[3])),chunksize=6):p.stdin.write(o.tobytes())
        p.stdin.close();print('ffmpeg',p.wait())
