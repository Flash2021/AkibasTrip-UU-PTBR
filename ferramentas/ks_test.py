import sys
inst, game = sys.argv[1], sys.argv[2]
d = open(inst,'rb').read()
def ks(name, p, s):
    pl = open(game+'\\'+name,'rb').read()
    return bytes(a^b for a,b in zip(d[p:p+s], pl)), pl
k1,p1 = ks('BRFlag.dll',6233483,2706944)
k2,p2 = ks('SRLx32.dll',12908291,681984)
k3,p3 = ks('Cache.srl',8940470,3928990)
n=min(len(k1),len(k2))
eq = sum(1 for i in range(n) if k1[i]==k2[i])
print('BRFlag vs SRL keystream equal bytes', eq, 'of', n)
# ECB test: identical 16B plaintext blocks -> identical ciphertext?
c = d[6233483:6233483+2706944]
from collections import defaultdict
for bs in (8,16):
    m=defaultdict(set); bad=0; good=0
    for i in range(0, len(p1)-bs, bs):
        m[p1[i:i+bs]].add(c[i:i+bs])
    for k,v in m.items():
        if len(v)==1: good+=1
        else: bad+=1
    print('blocksize',bs,'consistent',good,'inconsistent',bad)
# does keystream depend on plaintext? check k1 at positions where p1==0
z=[k1[i] for i in range(4096) if p1[i]==0][:32]
print('ks where plain=0', bytes(z).hex())
print('k1 head', k1[:64].hex())
print('k3 head', k3[:64].hex())
