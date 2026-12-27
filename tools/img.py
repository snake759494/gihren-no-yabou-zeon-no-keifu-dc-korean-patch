"""MRG/PTN/TX/PL/MP16/CMP0 해석과 렌더링"""
import struct,sys,numpy as np
from numba import njit
from PIL import Image
@njit(cache=True)
def _cmp0(s,n):
    o=np.zeros(n+256,np.uint8); i=p=0
    while p<n and i<len(s):
        p+=s[i]; i+=1
        if p>=n: break
        c=s[i]; i+=1
        for j in range(c):
            if p<n+256: o[p]=s[i]
            p+=1; i+=1
    return o[:n]
@njit(cache=True)
def _rln0(s,n):
    o=np.zeros(n+256,np.uint8); i=p=0
    while p<n and i<len(s):
        c=int(s[i]); i+=1
        if c>=128:
            for j in range(2-(c-256)):
                if p<n+256: o[p]=s[i]
                p+=1
            i+=1
        else:
            for j in range(c+1):
                if p<n+256: o[p]=s[i]
                p+=1; i+=1
    return o[:n]
def uncmp(b):
    k=b[:4]; n=struct.unpack_from('<I',b,8)[0]; s=np.frombuffer(b,np.uint8,offset=12)
    if k==b'CMP0': return _cmp0(s,n).tobytes()
    if k==b'RLN0': return _rln0(s,n).tobytes()
    if k==b'SD0\0': import sd0; return sd0.dec(b)[0]
    return b
def mrg(b,o=0):
    n=struct.unpack_from('<I',b,o+8)[0]; O=list(struct.unpack_from(f'<{n}I',b,o+12)); e=struct.unpack_from('<I',b,o+4)[0]
    return [(o+x,o+(O[i+1] if i+1<n else e+0)) for i,x in enumerate(O)]
class Tex:
    def __init__(s,b):
        s.w,s.h=struct.unpack_from('<HH',b,8); s.d=b[12:]; z=struct.unpack_from('<I',b,4)[0]-12; s.bpp=next((k for k,r in ((4,(s.w+3)//4*2),(8,(s.w+1)//2*2),(16,s.w*2)) if s.h and z>>2==(r*s.h+3)//4),0) or (round(z*8/(s.w*s.h)) if s.w*s.h else 0); s.raw=b
    def idx(s):
        a=np.frombuffer(s.d,np.uint8)
        if s.bpp==4: r=(s.w+3)//4*2; a=a[:r*s.h]; a=np.stack([a&15,a>>4],-1); return a.reshape(s.h,r*2)[:,:s.w]
        if s.bpp==8:
            r=(s.w+1)//2*2; r=r if len(a)>=r*s.h else s.w; return a[:r*s.h].reshape(s.h,r)[:,:s.w]
        if s.bpp==16: return np.frombuffer(s.d[:s.w*s.h*2],'<u2').reshape(s.h,s.w)
def pal(b):
    n=struct.unpack_from('<H',b,8)[0]; c=np.frombuffer(b,'<u2',count=(len(b)-12)//2,offset=12); return c
def rgb(c):
    c=np.asarray(c).astype(int); return np.stack([(c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31],-1).astype(np.uint8)
class Ptn:
    def __init__(s,b,o=0):
        s.size=struct.unpack_from('<I',b,o+8)[0]; b=s.b=b[o:o+12+s.size+64]; s.nf,s.nt=b[12],b[13]
        q=(14+s.nt+3)&~3; s.ids=list(b[14:14+s.nt]); q=q+0; s.tsz,s.toff=struct.unpack_from('<II',b,q); q+=8; s.q=q
        s.fr=[]
        base=q
        O=struct.unpack_from(f'<{s.nf}H',b,q)
        for x in O:
            n=struct.unpack_from('<H',b,q+x)[0]; s.fr.append([struct.unpack_from('<BBBBhh',b,q+x+2+8*i) for i in range(n)])
        t=s.t0=12+s.toff; k=struct.unpack_from('<I',b,t)[0]//4; T=struct.unpack_from(f'<{k}I',b,t); s.tex=[]
        for x in T: s.tex.append((t+x,struct.unpack_from('<I',b,t+x)[0]))
