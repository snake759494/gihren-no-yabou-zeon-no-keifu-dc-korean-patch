"""MRG/PTN 재조립: NEW{md5앞12: 새 TX}로 텍스처 교체"""
import struct,hashlib,sys,numpy as np; import img; from numba import njit
@njit(cache=True,nogil=True)
def _cmp(s,n):
    o=np.zeros(n*2+64,np.uint8); p=i=0
    while i<n:
        z=0
        while i<n and s[i]==0 and z<255: z+=1; i+=1
        o[p]=z; p+=1
        if i>=n: break
        q=p; p+=1; c=0
        while i<n and c<255:
            if s[i]==0 and (i+1>=n or s[i+1]==0) and (i+2>=n or s[i+2]==0): break
            o[p]=s[i]; p+=1; i+=1; c+=1
        o[q]=c
    return o[:p]
@njit(cache=True,nogil=True)
def _rln(s,n):
    o=np.zeros(n*2+64,np.uint8); p=i=0
    while i<n:
        r=1
        while i+r<n and s[i+r]==s[i] and r<129: r+=1
        if r>=3: o[p]=(256+2-r)&255; o[p+1]=s[i]; p+=2; i+=r; continue
        q=p; p+=1; c=0
        while i<n and c<128:
            if i+2<n and s[i]==s[i+1]==s[i+2]: break
            o[p]=s[i]; p+=1; i+=1; c+=1
        o[q]=c-1
    return o[:p]
def comp(d,k):
    a=np.frombuffer(d,np.uint8); e=(_cmp if k==b'CMP0' else _rln)(a,len(a)).tobytes(); r=k+struct.pack('<II',len(e)+12,len(d))+e
    r+=b'\0'*(-len(r)%4); assert img.uncmp(r+bytes(8))==d; return r
def md(d): return hashlib.md5(d).hexdigest()[:12]
def tex(b,NEW,U):
    """TX 또는 압축 TX 조각(뒤에 여분 포함 가능) -> 새 조각 또는 None"""
    k=b[:4]
    if k==b'TX\0\0': n=struct.unpack_from('<I',b,4)[0]; d=b[:n]; h=md(d); tail=b[n:]
    elif k in (b'CMP0',b'RLN0'): d=img.uncmp(b+bytes(8)); h=md(d); tail=b''
    else: return None
    if h not in NEW: return None
    U.add(h); v=NEW[h]
    if k==b'TX\0\0': return v+tail if len(v)==n else v+b'\0'*(-len(v)%4)
    return comp(v,k)
def _raw(d):
    return d[:struct.unpack_from('<I',d,4)[0]] if d[:4]==b'TX\0\0' else img.uncmp(d+bytes(8))
def _pack(r,p,RZ):
    G=np.zeros((256,256),bool); q=(14+p.nt+3)&~3; q+=8; O=struct.unpack_from(f'<{p.nf}H',p.b,q); mv={(i,j) for i,j,_,_ in RZ}
    for i,fr in enumerate(p.fr):
        for j,(w,h,u,v,_,_) in enumerate(fr):
            if (i,j) not in mv: G[v:v+h,u:u+w]=True
    for i,j,w,h in sorted(RZ,key=lambda z:-z[2]):
        ok=None
        for v in range(0,256-h+1):
            for u in range(0,256-w+1,4):
                if not G[v:v+h,u:u+w].any(): ok=(u,v); break
            if ok: break
        assert ok,('아틀라스 빈 곳 없음',i,j,w,h); u,v=ok; G[v:v+h,u:u+w]=True
        struct.pack_into('<BBBB',r,q+O[i]+2+8*j,w,h,u,v)
def rebuild(b,NEW,U,RAW=None,path=''):
    if RAW and path in RAW: return RAW[path]
    k=b[:4]
    if k==b'MRG\0':
        sz,n=struct.unpack_from('<II',b,4); O=list(struct.unpack_from(f'<{n}I',b,12)); S=sorted(set(O))+[len(b)]
        o=bytearray(b[:S[0]]); M={}
        for a,e in zip(S,S[1:]):
            M[a]=len(o); c=b[a:e]; r=rebuild(c,NEW,U,RAW,path+f'.{O.index(a)}')
            if len(r)!=len(c): r+=b'\0'*(-len(r)%4)
            o+=r
        struct.pack_into(f'<{n}I',o,12,*[M[x] for x in O]); struct.pack_into('<I',o,4,sz+len(o)-len(b)); return bytes(o)
    if k==b'PTN\0':
        p=img.Ptn(b,0); t=p.t0; q0=(14+p.nt+3)&~3; pe=t-struct.unpack_from('<I',b,q0+4)[0]+p.tsz
        PT=b[pe:] if t<pe<len(b) else b''   # 끝에 붙은 팔레트 구역
        b=b[:len(b)-len(PT)]
        m=struct.unpack_from('<I',b,t)[0]//4; T=list(struct.unpack_from(f'<{m}I',b,t)); S=sorted(set(T))+[len(b)-t]
        o=bytearray(b[t:t+S[0]]); M={}; RZ=[]
        for a,e in zip(S,S[1:]):
            M[a]=len(o); c=b[t+a:t+e]; h=struct.unpack_from('<I',c,0)[0]; P=list(struct.unpack_from(f'<{h//4}I',c,0)); Q=P+[len(c)]
            assert P==sorted(P); v=[]; ch=0
            for x,y in zip(Q,Q[1:]):
                r=tex(c[x:y],NEW,U)
                if r is None: r=c[x:y]
                else: ch=1; r+=b'\0'*(-len(r)%4)
                v.append(r)
            if not ch: o+=c; continue
            for i in [i for i,q in enumerate(T) if q==a]:
                for j,(r,x,y) in enumerate(zip(v,Q,Q[1:])):
                    A=img.Tex(_raw(r)); B=img.Tex(_raw(c[x:y]))
                    if (A.w,A.h)!=(B.w,B.h): RZ.append((i,j,A.w,A.h))
            z=h; w=[]
            for r in v: w.append(z); z+=len(r)
            o+=struct.pack(f'<{len(w)}I',*w)+b''.join(v)
        struct.pack_into(f'<{m}I',o,0,*[M[x] for x in T]); g=len(o)-(len(b)-t); r=bytearray(b[:t])+o
        if RZ: _pack(r,p,RZ)
        if g:
            q=(14+p.nt+3)&~3; struct.pack_into('<I',r,8,struct.unpack_from('<I',b,8)[0]+g); struct.pack_into('<I',r,q,p.tsz+g)
        return bytes(r)+PT
    r=tex(b,NEW,U); return b if r is None else r
