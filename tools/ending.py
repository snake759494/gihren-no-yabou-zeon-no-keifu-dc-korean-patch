"""엔딩 문장 1681~1688(디스크2 +127), 부제 카드 4363~4369"""
import sys,struct,functools,numpy as np; import img,ko
BG=0
def comp(m,t):
    w,h=struct.unpack_from('<HH',m,8); a=np.frombuffer(m,'<u2',count=w*h,offset=12).reshape(h,w); t=img.Tex(t).idx(); n=t.shape[1]//16; O=np.zeros((h*16,w*16),np.uint8)
    for j in range(h):
        for i in range(w): k=int(a[j,i]); O[j*16:j*16+16,i*16:i*16+16]=t[k//n*16:k//n*16+16,k%n*16:k%n*16+16]
    return O
def pack(A,m,t):
    """그림 -> (MP16, TX). 원본 TX 크기를 유지"""
    T=img.Tex(t); n=T.w//16; w,h=struct.unpack_from('<HH',m,8); assert A.shape==(h*16,w*16); D={bytes(256):0}; L=[np.full((16,16),0,np.uint8)]; M=np.zeros((h,w),'<u2')
    for j in range(h):
        for i in range(w):
            c=A[j*16:j*16+16,i*16:i*16+16]; b=c.tobytes()
            if b not in D: D[b]=len(L); L.append(c)
            M[j,i]=D[b]
    H=max(T.h,-(-len(L)//n)*16); O=np.zeros((H,T.w),np.uint8)
    for k,c in enumerate(L): O[k//n*16:k//n*16+16,k%n*16:k%n*16+16]=c
    return m[:12]+M.tobytes()+m[12+w*h*2:],ko.tx(O,T.bpp),(H,T.h)
def runs(A):
    y=(A==1).any(1); return np.where(np.diff(np.r_[0,y.astype(int),0]))[0].reshape(-1,2)
def fit(P):
    """조각마다 아래쪽에 남는 행 수 p"""
    best=None
    for p in range(16):
        if p and any((x[-p:]!=0).any() for x in P[:2]): continue
        A=np.vstack([x[:len(x)-p] for x in P]); r=runs(A); t=[a for a,b in r if 13<=b-a<=19]; q=min(sum(min((a-c)%19,(c-a)%19)>1 for a in t) for c in range(19)); s=(q+3*sum(b-a<13 for a,b in r),p)
        if best is None or s<best: best=s
    return best
def text(L,W,s=16):
    """문단 유지 줄나눔. 빈 줄=None"""
    o=[]
    for l in L: o+=ko.wrap(l,W-2,'cBd',s) if l else [None]
    return o
def draw(lines,H,W,Y,s):
    C=np.zeros((H,W))
    for i,l in enumerate(lines):
        if not l: continue
        w=ko.width(l,'cBd',s); x=(W-w)//2 if i==0 else 1; c=ko.cov(l,'cBd',s,W=W-x,H=s+6,base=s-1)/255.; y=Y[i]; e=min(H-y,s+6); C[y:y+e,x:]=np.maximum(C[y:y+e,x:],c[:e])
    E=np.zeros_like(C)
    for dy in(-1,0,1):
        for dx in(-1,0,1): q=np.zeros_like(C); q[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=C[max(-dy,0):H+min(-dy,0),max(-dx,0):W+min(-dx,0)]; E=np.maximum(E,q)
    o=np.where(E>.25,15,0); return np.where(C>.08,np.clip(np.round(15-14*C*1.05),1,15),o).astype(np.uint8)
def load():
    D={}
    for l in open('trans/end.txt',encoding='utf8').read().rstrip('\n').split('\n'):
        if l[:1]=='@': k=tuple(map(int,l[1:].split('.'))); D[k]=[]
        else: D[k].append(l)
    return D
LOG=[]
TAB=[struct.unpack_from('<3h',open('fs1/1ST_READ.BIN','rb').read(),0xfd138+i*6) for i in range(32)]   # 게임이 조각을 놓는 간격
def make(d,show=False):
    import collect; F=collect.load(d); X={}; S={}
    for (f,r),L in load().items():
        f+=127*(d==2); b=F[f]; s,e=img.mrg(b,0)[r]; c=b[s:e]; I=img.mrg(c,0); T=[c[x:y] for x,y in I]; g=[i for i in range(len(T)) if T[i][:4]==b'MP16']
        P=[comp(T[i],T[i+1]) for i in g]; q,p=fit(P); W=P[0].shape[1]; h=[len(x)-p for x in P]
        z=TAB[sorted(k for k in load() if k[0]<=1688).index((f-127*(d==2),r))]; assert all(abs(z[i]-h[1])<=2 or z[i]<=0 for i in range(1)),(f,r,z,h); h=[z[0],z[1]-z[0],len(P[2])]
        H=sum(h); A0=np.vstack([np.pad(x,((0,max(0,k-len(x))),(0,0)))[:k] for x,k in zip(P,h)]); r0=runs(A0)
        while L and not L[-1]: L.pop()
        fs=16; t=text(L,W,fs); top=1
        end=int(r0[-1][1]); n=len(t); pitch=19 if top+19*(n-1)+19<=H else (H-top-19)/(n-1)
        if pitch<17: LOG.append(f'{f}.{r} 간격 {pitch:.1f} 줄 {n} 높이 {H}')
        Y=[int(round(top+i*pitch)) for i in range(n)]
        for c in (h[0],h[0]+min(h[1],len(P[1])),h[0]+h[1]):     # 조각 경계에 걸친 줄은 여유가 있으면 문단째 아래로
            j=next((i for i in range(n) if t[i] and Y[i]<c<Y[i]+18),None)
            if j is None: continue
            while j and t[j-1]: j-=1
            z=c-Y[j]
            if z<60 and Y[-1]+z+19<=H: Y=Y[:j]+[v+z for v in Y[j:]]
        A=draw(t,H,W,Y,fs); y=0
        for i,x,k in zip(g,P,h):
            B=np.zeros_like(x); e=min(k,len(x)); B[:e]=A[y:y+e]; y+=k; m,v,z=pack(B,T[i],T[i+1])
            if z[0]>z[1]: LOG.append(f'{f}.{r} 타일 증가 {z}')
            X.setdefault(f,{})[f'.{r}.{i}']=m; X[f][f'.{r}.{i+1}']=v
        S[f,r]=(A0,A,q,p)
    import card; card.make(F,X,d); make.S=S; return X
if __name__=='__main__':
    from PIL import Image; make(1); print('\n'.join(LOG)); S=make.S; print({k:(v[2],v[3],len(v[1]),int(runs(v[0])[-1][1]),int(runs(v[1])[-1][1])) for k,v in S.items()})
    g=lambda A:Image.fromarray(np.where(A==0,70,255-17*A.astype(int)).astype(np.uint8))
    for n in range(2):
        K=[k for i,k in enumerate(S)][n*16:n*16+16]; im=Image.new('L',(8*292,1500),40)
        for i,k in enumerate(K): im.paste(g(S[k][1]),(i%8*292,i//8*750))
        im.save(f'cap/end{n}.png')
