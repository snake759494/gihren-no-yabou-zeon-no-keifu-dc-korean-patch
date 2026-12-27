"""고유 텍스처 시트: cs.py out w h bpp start count cols [scale]"""
import sys,pickle; sys.path.insert(0,'tools'); import img,numpy as np
from PIL import Image,ImageDraw
LUM=np.array([0,230,213,205,197,189,172,164,156,139,123,106,90,82,65,41],np.uint8)
def pic(u):
    t=img.Tex(u[3]); a=t.idx()
    if t.bpp==4: g=LUM[a] if u[0]==240 and MONO else (a*17).astype(np.uint8); return Image.fromarray(g).convert('RGB')
    if t.bpp==8: return Image.fromarray(a.astype(np.uint8)).convert('RGB')
    return Image.fromarray(img.rgb(a))
MONO=True
def key(kv): h,u=kv; d,f,p,o,c=u[4][0]; return (d,f,o)
def sheet(L,out,cols,sc=1,lab=True):
    w=max(u[0] for h,u in L)*sc+4; y=[0]*1; rows=[L[i:i+cols] for i in range(0,len(L),cols)]
    H=[max(u[1] for h,u in r)*sc+(11 if lab else 2) for r in rows]; O=Image.new('RGB',(w*cols,sum(H)),(60,0,60)); d=ImageDraw.Draw(O); Y=0; n=0
    for r,hh in zip(rows,H):
        for i,(h,u) in enumerate(r):
            p=pic(u); O.paste(p.resize((u[0]*sc,u[1]*sc),Image.NEAREST),(i*w,Y+(9 if lab else 0)))
            if lab: d.text((i*w,Y-2),f'{n} {u[4][0][0]}:{u[4][0][1]}{u[4][0][2]}',fill=(255,255,0),font_size=9)
            n+=1
        Y+=hh
    O.save(out)
if __name__=='__main__':
    U=pickle.load(open('t1/uniq.pkl','rb')); out,w,h,bpp,st,ct,cols=sys.argv[1],*map(int,sys.argv[2:8]); sc=int(sys.argv[8]) if len(sys.argv)>8 else 1
    L=sorted(((k,u) for k,u in U.items() if u[2]==bpp and (not w or u[0]==w) and (not h or u[1]==h)),key=key); print(len(L)); sheet(L[st:st+ct],out,cols,sc)
