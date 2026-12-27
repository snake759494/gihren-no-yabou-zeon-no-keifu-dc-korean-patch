"""대사가 아닌 텍스처를 파일순으로 선반 배치: pack4.py bpp out접두 최소w 최소h"""
import sys,pickle; sys.path.insert(0,'tools'); import cs,glyph
from PIL import Image,ImageDraw
bpp=int(sys.argv[1]); pre=sys.argv[2]; U=pickle.load(open('t1/uniq.pkl','rb')); T={r[0] for r in pickle.load(open('t1/txt.pkl','rb'))}
L=sorted(((h,u) for h,u in U.items() if u[2]==bpp and h not in T and u[0]>=int(sys.argv[3]) and u[1]>=int(sys.argv[4])),key=cs.key); W,H=1400,1000; cs.MONO=False
n=0; idx=[]
def new(): 
    global O,d,x,y,rh; O=Image.new('RGB',(W,H),(60,0,60)); d=ImageDraw.Draw(O); x=y=rh=0
def fin():
    global n; O.save(f'{pre}{n:02d}.png'); n+=1
new(); lf=None
for i,(h,u) in enumerate(L):
    w,hh=min(u[0],W),min(u[1],400)
    if x+w+3>W: x=0; y+=rh; rh=0
    if y+hh+10>H: fin(); new()
    f=(u[4][0][0],u[4][0][1]); lab=f'{f[0]}:{f[1]}{u[4][0][2]}' if f!=lf else u[4][0][2]; lf=f
    d.text((x,y-2),lab,fill=(255,255,0),font_size=9); O.paste(cs.pic(u).crop((0,0,w,hh)),(x,y+9)); x+=max(w,len(lab)*5)+3; rh=max(rh,hh+12); idx.append((h,n))
fin(); pickle.dump(idx,open(f'{pre}.pkl','wb')); print(pre,len(L),n)
