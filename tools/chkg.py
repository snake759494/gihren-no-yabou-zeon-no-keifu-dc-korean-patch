import pickle,numpy as np,glob,sys; sys.path.insert(0,'tools'); from cs import LUM
from PIL import Image,ImageDraw,ImageFont
L=pickle.load(open('t1/glyphs.pkl','rb')); R=open('tools/gtab.txt',encoding='utf8').read().split('\n')[:-1]
print([ (i,len(r)) for i,r in enumerate(R) if len(r)!=30]); T=''.join(R); print(len(T),len(L)); assert len(T)==len(L)
import collections; print('중복',[c for c,n in collections.Counter(T).items() if n>1])
FN=sys.argv[1]; F=ImageFont.truetype('C:/Windows/Fonts/'+FN,60)
def bl(a): 
    a=np.asarray(Image.fromarray(a).resize((16,16)),float); from numpy.lib.stride_tricks import sliding_window_view as w
    p=np.pad(a,1,mode='edge'); b=w(p,(3,3)).mean((2,3)); b=b-b.mean(); return b/(np.linalg.norm(b)+1e-9)
def ren(c,dx=0,dy=0):
    im=Image.new('L',(64,64)); ImageDraw.Draw(im).text((32+dx*4,32+dy*4),c,255,font=F,anchor='mm'); return bl(np.array(im.resize((16,16),Image.BOX)))
C=[chr(c) for c in range(0x3041,0x30fd)]+sorted({bytes([a,b]).decode('cp932','ignore') for a in list(range(0x88,0xa0))+list(range(0xe0,0xeb)) for b in range(0x40,0xfd)}-{''})
C=[c for c in dict.fromkeys(C+list(T)) if len(c)==1 and c not in 'ゟゖヵ']; M=np.stack([[ren(c,dx,dy).ravel() for c in C] for dx in(-1,0,1) for dy in(-1,0,1)])
X=np.stack([bl(LUM[np.frombuffer(k,np.uint8).reshape(16,16)]).ravel() for k in L]); S=(M@X.T).max(0); ix={c:i for i,c in enumerate(C)}; bad=[]
for j,c in enumerate(T):
    o=np.argsort(-S[:,j])[:3]; s=S[ix[c],j]
    if S[o[0],j]-s>.06: bad.append((j,c,round(float(s),2),''.join(C[k] for k in o)))
print(len(bad)); print(bad)
pickle.dump({k:c for k,c in zip(L,T)},open('t1/gmap.pkl','wb'))
