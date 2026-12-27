import struct,numpy as np
from functools import lru_cache
@lru_cache(None)
def twmap(w,h):
    m=min(w,h); b=m.bit_length()-1
    y,x=np.mgrid[0:h,0:w]; v=np.zeros((h,w),np.int64); xl=x&(m-1); yl=y&(m-1)
    for i in range(b): v|=((yl>>i)&1)<<(2*i); v|=((xl>>i)&1)<<(2*i+1)
    return v+((x//m)+(y//m))*m*m
def px16(v,f):
    v=v.astype(np.uint32)
    if f==0: a=np.where(v>>15,255,0);r=(v>>10)&31;g=(v>>5)&31;b=v&31; r=r*255//31;g=g*255//31;b=b*255//31
    elif f==1: r=((v>>11)&31)*255//31;g=((v>>5)&63)*255//63;b=(v&31)*255//31;a=np.full(v.shape,255)
    else: a=(v>>12)*17;r=((v>>8)&15)*17;g=((v>>4)&15)*17;b=(v&15)*17
    return np.stack([r,g,b,a],-1).astype(np.uint8)
def to16(p,f):
    p=p.astype(np.uint32); r,g,b,a=p[...,0],p[...,1],p[...,2],p[...,3]; q=lambda c,m:(c*m+127)//255
    if f==0: v=(np.where(a>=128,1,0)<<15)|q(r,31)<<10|q(g,31)<<5|q(b,31)
    elif f==1: v=q(r,31)<<11|q(g,63)<<5|q(b,31)
    else: v=q(a,15)<<12|q(r,15)<<8|q(g,15)<<4|q(b,15)
    return v.astype(np.uint16)
def mmoff(w,unit):  # 밉맵 건너뛰기 오프셋(바이트), unit=bytes/texel
    s=1;n=0
    while s<w: n+=s*s; s*=2
    return n
def info(b,o):
    """o: 'PVRT' 위치 → (fmt,typ,w,h,dataoff,len)"""
    ln=struct.unpack_from('<I',b,o+4)[0]; return b[o+8],b[o+9],*struct.unpack_from('<HH',b,o+12),o+16,ln-8
def decode(b,o,pal=None):
    """returns (rgba or index array, isindex)"""
    f,t,w,h,d,ln=info(b,o)
    if t in(5,6,7,8):
        bpp=4 if t in(5,6) else 8
        if t in(6,8): d+= (mmoff(w,1)+ (1 if t==8 else 1))*bpp//8 if bpp==8 else (mmoff(w,1)+1)//2+0
        m=twmap(w,h)
        if bpp==8: ix=np.frombuffer(b,np.uint8,w*h,d)[m]
        else:
            r=np.frombuffer(b,np.uint8,w*h//2,d); q=np.empty(w*h,np.uint8); q[0::2]=r&15; q[1::2]=r>>4; ix=q[m]
        if pal is not None: return pal[ix],True
        return ix,True
    if t in(3,4,0x10,0x11):
        n=256
        if t in(0x10,0x11): n={8:16,16:32,32:64 if t==0x11 else 128,64:256}.get(w,256); 
        cb=np.frombuffer(b,np.uint16,n*4,d).reshape(n,4); d+=n*8
        if t in(4,0x11): d+=1+mmoff(w//2,1) if w>2 else 0
        m=twmap(w//2,h//2); ix=np.frombuffer(b,np.uint8,(w//2)*(h//2),d)[m]; e=cb[ix]
        v=np.empty((h,w),np.uint16); v[0::2,0::2]=e[...,0]; v[1::2,0::2]=e[...,1]; v[0::2,1::2]=e[...,2]; v[1::2,1::2]=e[...,3]
        return px16(v,f),False
    if t in(9,0xb,0xa): return px16(np.frombuffer(b,np.uint16,w*h,d).reshape(h,w),f),False
    if t in(1,2,0xd):
        if t==2: d+=2*(mmoff(w,1)+1)
        return px16(np.frombuffer(b,np.uint16,w*h,d)[twmap(w,h)],f),False
    raise ValueError('type %x'%t)
def palette(b):
    """PVPL"""
    o=b.find(b'PVPL')
    if o<0: return None
    f=b[o+8]; n=struct.unpack_from('<H',b,o+14)[0]; n=min(n,(len(b)-o-16)//2) if n else 0
    return f,n,px16(np.frombuffer(b,np.uint16,n,o+16),{0:0,1:1,2:2}.get(f,2))
def find(b):
    r=[];i=-1
    while (i:=b.find(b'PVRT',i+1))>=0:
        ln=struct.unpack_from('<I',b,i+4)[0]
        if i+8+ln<=len(b)+64 and b[i+9]<=0x12: r.append(i)
    return r
