"""한글 조판. 글자별 정수 폭, 낱말 단위 줄바꿈."""
import os; from PIL import Image,ImageDraw,ImageFont; import functools
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
@functools.lru_cache(None)
def font(w='cBd',s=14): return ImageFont.truetype(os.path.join(B,f'NanumSquareNeo-{w}.ttf'),s)
ALT=set('αβγⒶⒷⓎ')
def pick(c,w,s):
    if c not in ALT: return font(w,s)
    return alt(s)
@functools.lru_cache(None)
def alt(s): return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s)
@functools.lru_cache(None)
def adv(c,w='cBd',s=14):
    a=pick(c,w,s).getlength(c)
    if c in '【】': return round(a)-s//3
    if c==' ': return max(4,round(a)+1)
    return max(1,round(a))
def width(t,w='cBd',s=14): return sum(adv(c,w,s) for c in t)
def wrap(t,W,w='cBd',s=14):
    """문단(\\n) 유지, 낱말 줄바꿈. 한 낱말이 폭보다 길면 글자 단위로 나눔."""
    L=[]
    for p in t.split('\n'):
        cur=''
        for wd in p.split(' '):
            c=cur+' '+wd if cur else wd
            if width(c,w,s)<=W: cur=c; continue
            if cur: L.append(cur)
            while width(wd,w,s)>W:
                k=len(wd)
                while width(wd[:k],w,s)>W: k-=1
                L.append(wd[:k]); wd=wd[k:]
            cur=wd
        L.append(cur)
    return L
import numpy as np
LUM=np.array([0,230,213,205,197,189,172,164,156,139,123,106,90,82,65,41])
def near(lum):
    """밝기(0~255 비율 0~1) 표 -> 256단계 피복률을 팔레트 번호로"""
    lum=np.asarray(lum,float); return np.array([int(np.abs(lum-lum.max()*c/255).argmin()) for c in range(256)],np.uint8)
IDX=near(LUM)
@functools.lru_cache(None)
def glyph(c,w,s,H,base):
    im=Image.new('L',(s*3,H)); d=ImageDraw.Draw(im); f=pick(c,w,s); X=s
    if c=='…':
        for k in range(3): d.text((X+k*3+1,base-3),'.',font=f,fill=255,anchor='ls')
    elif c!=' ': d.text((X-(s//3 if c=='【' else 0),base),c,font=f,fill=255,anchor='ls')
    return np.asarray(im)
def cov(t,w='cBd',s=14,W=None,H=16,base=13,x=0,sp=0):
    """한 줄의 피복률 그림. 글자마다 정수 위치."""
    W=W or width(t,w,s)+len(t)*sp; o=np.zeros((H,W+s*6),np.uint8); P=s*2
    for c in t:
        g=glyph(c,w,s,H,base); a=P+x-s
        if 0<=a and a+g.shape[1]<=o.shape[1]: v=o[:,a:a+g.shape[1]]; np.maximum(v,g,out=v)
        x+=adv(c,w,s)+sp
    return o[:,P:P+W]
def block(L,W,H,w='cBd',s=14,lh=16,base=13):
    o=np.zeros((H,W),np.uint8)
    for i,l in enumerate(L):
        if l: o[i*lh:i*lh+16]=np.maximum(o[i*lh:i*lh+16],cov(l,w,s,W=W,base=base))
    return o
def tx(idx,bpp=4):
    import struct; h,w=idx.shape; idx=np.asarray(idx); p=-w%(4 if bpp==4 else 2 if bpp==8 else 1); a=np.pad(idx,((0,0),(0,p))).reshape(-1).astype(np.uint8)
    if bpp==4:
        if len(a)&1: a=np.append(a,0)
        d=(a[0::2]|(a[1::2]<<4)).tobytes()
    elif bpp==8: d=a.tobytes()
    else: d=idx.astype('<u2').tobytes()
    return b'TX\0\0'+struct.pack('<IHH',len(d)+12,w,h)+d
