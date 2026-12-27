"""SD0 압축(LZ) 해제/압축"""
import numpy as np, struct
from numba import njit
@njit(cache=True)
def _dec(s,n):
    o=np.zeros(n+64,np.uint8); i=0; p=0
    while p<n:
        f=s[i]; i+=1
        for k in range(8):
            if p>=n: break
            if not (f>>k)&1: o[p]=s[i]; p+=1; i+=1
            else:
                a=int(s[i]); b=int(s[i+1]); i+=2; t=a&15; d=(b<<4)+(a>>4)
                if t==2:
                    for j in range(d+18):
                        if p<n+64: o[p]=s[i]
                        p+=1; i+=1
                elif t==1:
                    for j in range((a>>4)+3):
                        if p<n+64: o[p]=b
                        p+=1
                else:
                    if t==0: t=int(s[i])+16; i+=1
                    for j in range(t):
                        if p<n+64: o[p]=o[p-d]
                        p+=1
    return o,p,i
def dec(b):
    assert b[:4]==b'SD0\0'; c,n=struct.unpack_from('<II',b,4)
    o,p,i=_dec(np.frombuffer(b,np.uint8,offset=12).astype(np.uint8),n)
    assert n<=p<=n+64,(p,n)
    return o[:n].tobytes(), i+12
@njit(cache=True,nogil=True)
def _enc(s,n,depth):
    INF=1<<30
    ml=np.zeros(n+1,np.int32); md=np.zeros(n+1,np.int32); rl=np.zeros(n+2,np.int32)
    head=np.full(65536,-1,np.int32); prev=np.full(n+1,-1,np.int32)
    for i in range(n-1,-1,-1): rl[i]=rl[i+1]+1 if i+1<n and s[i]==s[i+1] else 1
    for i in range(n-2):
        h=((int(s[i])*2654435+int(s[i+1])*40503+int(s[i+2])*2057)>>3)&65535
        j=head[h]; c=0; best=2; bd=0; m=min(271,n-i)
        if i and ml[i-1]==271 and rl[i]>271: ml[i]=min(271,m); md[i]=1; prev[i]=j; head[h]=i; continue
        while j>=0 and i-j<=4095 and c<depth:
            if best<m and s[j+best]==s[i+best]:
                k=0
                while k<m and s[j+k]==s[i+k]: k+=1
                if k>best:
                    best=k; bd=i-j
                    if k==m: break
            j=prev[j]; c+=1
        if bd: ml[i]=best; md[i]=bd
        prev[i]=head[h]; head[h]=i
    C=np.zeros(n+1,np.int64); K=np.zeros(n+1,np.int32)   # K: 0 리터럴, <0 블록(-길이), 1..271 매치, 1000+ 반복
    dq=np.zeros(n+2,np.int32); a=0; e=0
    for i in range(n-1,-1,-1):
        j=i+18
        if j<=n:
            v=C[j]+8*j
            while e>a and C[dq[e-1]]+8*int(dq[e-1])>=v: e-=1
            dq[e]=j; e+=1
            while dq[a]>i+4113: a+=1
        b=C[i+1]+9; k=0
        if e>a:
            v=C[dq[a]]+17+8*(int(dq[a])-i)
            if v<b: b=v; k=-(int(dq[a])-i)
        r=min(18,rl[i])
        for L in range(3,r+1):
            v=C[i+L]+17
            if v<b: b=v; k=1000+L
        M=ml[i]
        for L in range(3,min(15,M)+1):
            v=C[i+L]+17
            if v<b: b=v; k=L
        if M>=16:
            lo=16 if M<64 else M-24
            for L in range(lo,M+1):
                v=C[i+L]+25
                if v<b: b=v; k=L
        C[i]=b; K[i]=k
    o=np.zeros(n+n//8+64,np.uint8); p=0; i=0; bit=8; fp=0
    while i<n:
        if bit==8: fp=p; o[p]=0; p+=1; bit=0
        k=K[i]
        if k==0: o[p]=s[i]; p+=1; i+=1
        else:
            o[fp]|=1<<bit
            if k<0:
                L=-k; d=L-18; o[p]=((d&15)<<4)|2; o[p+1]=d>>4; p+=2
                for j in range(L): o[p]=s[i]; p+=1; i+=1
            elif k>1000:
                L=k-1000; o[p]=((L-3)<<4)|1; o[p+1]=s[i]; p+=2; i+=L
            else:
                d=md[i]; t=k if k<16 else 0
                o[p]=((d&15)<<4)|t; o[p+1]=d>>4; p+=2
                if t==0: o[p]=k-16; p+=1
                i+=k
        bit+=1
    return o[:p]
def enc(b,depth=600):
    o=_enc(np.frombuffer(b,np.uint8),len(b),depth).tobytes()
    return b'SD0\0'+struct.pack('<II',len(o)+12,len(b))+o
