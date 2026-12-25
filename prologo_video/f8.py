import numpy as np,cv2,pickle
z=np.load('camada.npz');c=np.clip(z['c'].astype(np.float32),0,240)/236;n=z['n']
EN='''Akihabara. "Akiba," for short.
This town's seen it all, from Japan's post-war reconstruction
to the economic bubblegum crisis of the '80s. Now, with
the yen soaring above the dollar and deflation hitting the
market like a ton of bricks, Akiba has found itself booming
like never before, absorbing a wide variety of cultural
influences from every corner of the country and beyond.
In essence, it's become a microcosm of modern Japanese society.
Always on the cutting edge of progress, with a little something
to offer even the most fetishistic of appetites, it was almost
inevitable that this singular technocracy of indulgence would
give birth to a whole new kind of appetite altogether.
It should come as no surprise, then, that the town
is always teeming with rumors. Things like:
"I hear there are people out there who hunt otaku for sport!"
"I hear there's a long-established maid cafe somewhere with
a secret menu. If you order from it...well, let's just say
you get some REAL fan-service..."
"Supposedly, there's a man out there who offers people
underground jobs. Like, off-the-grid kinda stuff."
"Yeah, and what about that hacker group? They say those guys
can pull up any information you want on anything, but the catch
is, they always ask you to pay with something other than cash."
"People have been talking about horrible monsters lurking
in the back alleys. You cross 'em and you'll be crippled for
life...if you're lucky."
"I heard that men who keep their virginity past age 30 turn
into fairies."
...and so forth.
It's all absurd. Contrived. Immature.
All such obvious nonsense.
And yet...
I don't know. There's some part of me that can't help but get
caught up in it all. Some part of me that hangs on every word.
And finds it suspicious that there are just...so many stories.
So many bizarre things people are claiming to be true.'''.split('\n')
m=(c>.45);lin=m[:,250:1670].sum(1)>0
# blocos de linha: junta por espaco
R=[];a=None
for y in range(len(lin)):
    if n[y]<8:lin[y]=False
    if lin[y] and a is None:a=y
    if not lin[y] and a is not None:
        if R and a-R[-1][1]<6:R[-1][1]=y
        elif y-a>14:R.append([a,y])
        a=None
print(len(R),[(int(a),int(b)) for a,b in R][:45])
np.save('linhas.npy',np.array(R))
G={};ruins=[]
print('passos',np.diff([a for a,b in R]).tolist())
for (a,b),t in zip(R,EN):
    col=(m[a-2:b+2].sum(0)>0).astype(int);d=np.diff(np.r_[0,col,0]);S=[(int(x),int(y)) for x,y in zip(np.where(d==1)[0],np.where(d==-1)[0]) if y-x>1]
    esp=''.join(('""' if ch=='"' else ch) for ch in t if ch!=' ')
    if len(S)!=len(esp):ruins.append((t[:30],len(S),len(esp)));continue
    for s,ch in zip(S,esp):G.setdefault(ch,[]).append((a,b,s[0],s[1]))
print('ruins',ruins);print({k:len(v) for k,v in sorted(G.items())})
pickle.dump((G,R,EN),open('gl.pkl','wb'))
