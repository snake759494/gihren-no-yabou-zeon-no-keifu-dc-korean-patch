"""새 그림이 원본에 없는 색 번호를 쓰지 않게(팔레트가 어긋나 엉뚱한 색이 되는 것 방지)"""
import struct,pickle,numpy as np
def px(d):
    w,h=struct.unpack_from('<HH',d,8); q=(w+3)//4*2; a=np.frombuffer(d,np.uint8,q*h,12).reshape(h,q); return np.stack([a&15,a>>4],-1).reshape(h,-1)[:,:w]
def pack(a):
    h,w=a.shape; q=(w+3)//4*2; b=np.zeros((h,q*2),np.uint8); b[:,:w]=a; return (b[:,0::2]|b[:,1::2]<<4).tobytes()
def one(o,v):
    a=px(o); b=px(v); A=np.bincount(a.ravel(),minlength=16); n=(a>0).sum(); al=[i for i in range(1,16) if A[i]>=max(3,.025*n)]
    if not al: return v
    m=np.arange(16)
    for i in range(1,16):
        if i not in al: m[i]=min(al,key=lambda k:(abs(k-i),-k))
    c=m[b].astype(np.uint8)
    if a.shape==b.shape: c=np.where(a==b,b,c)
    r=v[:12]+pack(c); return r+v[len(r):]
def fix(N):
    O=pickle.load(open('t1/og.pkl','rb')); assert not set(N)-set(O),len(set(N)-set(O)); return {h:one(O[h],v) for h,v in N.items()}
