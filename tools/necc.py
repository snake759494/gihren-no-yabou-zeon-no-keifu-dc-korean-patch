# MODE1/2352 EDC+ECC 벡터 계산 (섹터 묶음)
import numpy as np
E=np.zeros(256,np.uint32)
for i in range(256):
    r=i
    for _ in range(8): r=(r>>1)^0xD8018001 if r&1 else r>>1
    E[i]=r
F=np.zeros(256,np.uint8);B=np.zeros(256,np.uint8)
for i in range(256):
    j=((i<<1)^(0x11d if i&0x80 else 0))&0xff; F[i]=j; B[i^j]=i
def _blk(S,mj,mi,mm,inc,dst):
    size=mj*mi; idx=np.zeros((mj,mi),int)
    for M in range(mj):
        x=(M>>1)*mm+(M&1)
        for m in range(mi):
            idx[M,m]=x; x+=inc
            if x>=size: x-=size
    a=np.zeros((len(S),mj),np.uint8);b=a.copy()
    for m in range(mi):
        t=S[:,12+idx[:,m]]; a^=t; b^=t; a=F[a]
    a=B[F[a]^b]; S[:,dst:dst+mj]=a; S[:,dst+mj:dst+2*mj]=a^b
def fix(S):
    """S: (n,2352) uint8, 헤더(12~15)와 데이터가 채워져 있어야 함"""
    e=np.zeros(len(S),np.uint32)
    for i in range(0x810): e=E[(e^S[:,i])&255]^(e>>8)
    for k in range(4): S[:,0x810+k]=(e>>(8*k))&255
    S[:,0x814:0x81c]=0
    _blk(S,86,24,2,86,0x81c); _blk(S,52,43,86,88,0x81c+172)
    return S
