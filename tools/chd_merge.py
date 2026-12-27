"""바뀌지 않은 압축 단위(hunk)는 원본 CHD의 압축 데이터를 그대로 써서 CHD를 다시 엮는다(xdelta를 작게).
사용: python tools/chd_merge.py 원본.chd 한글판(createraw+메타자료).chd 결과.chd"""
import sys,struct,binascii
import numpy as np
class Bits:
    def __init__(s,b): s.b=b; s.p=0; s.a=0; s.n=0
    def get(s,n):
        while s.n<n: s.a=(s.a<<8)|(s.b[s.p] if s.p<len(s.b) else 0); s.p+=1; s.n+=8
        s.n-=n; v=s.a>>s.n; s.a&=(1<<s.n)-1; return v
def readmap(f):
    f.seek(0); h=f.read(124); n=-(-struct.unpack('>Q',h[32:40])[0]//struct.unpack('>I',h[56:60])[0]); f.seek(struct.unpack('>Q',h[40:48])[0]); m=f.read(16)
    size=struct.unpack('>I',m[:4])[0]; cur=int.from_bytes(m[4:10],'big'); crc=struct.unpack('>H',m[10:12])[0]; lb,sb=m[12],m[13]; B=Bits(f.read(size)); g=B.get; hb=struct.unpack('>I',h[56:60])[0]
    L=[]
    while len(L)<16:                                    # 허프만 길이표(RLE)
        v=g(4)
        if v!=1: L.append(v)
        else:
            v=g(4)
            if v==1: L.append(1)
            else: L+=[v]*(g(4)+3)
    cnt=[L.count(i) for i in range(17)]; cnt[0]=0; code={}; st=0; start=[0]*17
    for l in range(16,0,-1): nx=(st+cnt[l])>>1; start[l]=st; st=nx
    for s,l in enumerate(L):
        if l: code[(l,start[l])]=s; start[l]+=1
    def sym():
        c=0
        for l in range(1,17):
            c=c<<1|g(1)
            if (l,c) in code: return code[(l,c)]
        raise ValueError
    T=[]; rep=last=0
    for i in range(n):
        if rep: rep-=1; T.append(last); continue
        v=sym()
        if v==7: rep=2+sym(); T.append(last)
        elif v==8: rep=18+(sym()<<4); rep+=sym(); T.append(last)
        else: last=v; T.append(v)
    M=[]; ls=0
    for i,t in enumerate(T):
        if t<=3: ln=g(lb); c=g(16); M.append((t,ln,cur,c)); cur+=ln
        elif t==4: c=g(16); M.append((4,hb,cur,c)); cur+=hb
        else:
            if t==5: ls=g(sb)
            elif t==10: ls+=1
            elif t!=9: raise ValueError(t)
            M.append((5,0,ls,0))
    assert binascii.crc_hqx(rawmap(M),0xffff)==crc,'지도 CRC'
    return h,M
rawmap=lambda M:b''.join(bytes([t])+ln.to_bytes(3,'big')+o.to_bytes(6,'big')+c.to_bytes(2,'big') for t,ln,o,c in M)
def changed(start,n,S=2352):
    """트랙 3에서 바뀐 hunk 번호. start: 트랙 3의 첫 단위(섹터) 번호"""
    r=set(); B=8192
    with open('disc/orig3.bin','rb') as a,open('disc/ko3.bin','rb') as b:
        for i in range(0,n,B):
            x=np.frombuffer(a.read(B*S),np.uint8); y=np.frombuffer(b.read(B*S),np.uint8)
            if not np.array_equal(x,y): r|=set(((np.flatnonzero((x!=y).reshape(-1,S).any(1))+i+start)//8).tolist())
    return r
def merge(src,ko,dst,start=45000,n=504150):
    a,b=open(src,'rb'),open(ko,'rb'); ha,A=readmap(a); hb,K=readmap(b); assert len(A)==len(K)
    C=changed(start,n); E=[]; F=[]
    for i,(x,y) in enumerate(zip(A,K)):
        use=(i not in C) and not (x[0]==5 and x[2] in C); E.append(x if use else y); F.append(a if use else b)
    print('바뀐 단위',len(C),'원본 재사용',sum(f is a for f in F),'/',len(E))
    mo=struct.unpack('>Q',hb[48:56])[0]; b.seek(mo); meta=b.read(); q=bytearray(); p=0                 # 메타자료는 머리 바로 뒤(원본과 같은 자리)
    while True:
        d=bytearray(meta[p:p+16]); ln=int.from_bytes(d[5:8],'big'); nx=struct.unpack('>Q',d[8:])[0]; end=124+len(q)+16+ln; d[8:]=struct.pack('>Q',end if nx else 0); q+=d+meta[p+16:p+16+ln]; p+=16+ln
        if not nx: break
    first=cur=124+len(q); out=open(dst,'wb'); out.write(hb); out.write(q); M=[]
    for (t,ln,o,c),f in zip(E,F):
        if t==5: M.append((5,0,o,0)); continue
        f.seek(o); out.write(f.read(ln)); M.append((t,ln,cur,c)); cur+=ln
    lb=max(m[1] for m in M if m[0]<4).bit_length(); sb=max([m[2] for m in M if m[0]==5]+[1]).bit_length()
    s=['0100'*16]; s+=[f'{m[0]:04b}' for m in M]      # 모든 기호를 4비트로 하는 가장 단순한 허프만표
    for t,ln,o,c in M: s.append(f'{o:0{sb}b}' if t==5 else f'{c:016b}' if t==4 else f'{ln:0{lb}b}{c:016b}')
    s=''.join(s); s+='0'*(-len(s)%8); z=int(s,2).to_bytes(len(s)//8,'big')
    out.write(struct.pack('>I',len(z))+first.to_bytes(6,'big')+struct.pack('>HBBBB',binascii.crc_hqx(rawmap(M),0xffff),lb,sb,0,0)+z)
    out.seek(40); out.write(struct.pack('>QQ',cur,124)); out.close(); assert readmap(open(dst,'rb'))[1]==M; print('완성')
if __name__=='__main__': merge(*sys.argv[1:4])
