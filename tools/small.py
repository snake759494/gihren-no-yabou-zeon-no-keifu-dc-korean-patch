"""실행파일 안 작은 이름(반각 문자열) 한글화.
 - 1바이트 0xA6~0xDF : 자주 쓰는 음절(가타카나 칸 자리에 그림)
 - 2바이트 (0xE0|줄)(0xC0|칸) : 글꼴 그림 5번째 줄부터 이어 붙인 음절"""
import re,struct,pickle,collections,hashlib,sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
B=0x8c010000; TBL=0xf5be9
SP=dict(zip('!"#$',('II','개','형','III')))
def words():
    D={}; S={}; T=D
    for l in open('trans/han.txt',encoding='utf8').read().split('\n'):
        if l.startswith('=병기'): T=S; continue
        if '=' in l and l[0]!='=': a,b=l.split('=',1); T[a]=b
    return D,S
def scen():
    """시나리오 자료(22~27, 디스크2 149~154)의 인물·지역 이름 자리 {(디스크,파일):[(위치,최대,원문)]}"""
    import collect as cl,os
    f='t1/sn.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    R={}
    for d in(1,2):
        F=cl.load(d)
        for n in range(22+127*(d-1),28+127*(d-1)):
            b=bytes(F[n]); p=b.find('ﾚﾋﾞﾙ\0'.encode('cp932')); a=b.find('ｸﾞﾘｰﾝﾗﾝﾄﾞ\0'.encode('cp932')); L=[]
            for o,st,mx,c in((p,0x32,12,(a-0xff-p)//0x32+1),(a,0x72,11,78)):
                for i in range(c):
                    s=b[o+i*st:o+i*st+mx+1].split(b'\0')[0]
                    if s: s.decode('cp932'); L.append((o+i*st,mx,s))
            R[d,n]=L
    pickle.dump(R,open(f,'wb')); return R
def tr(s,D,S,miss):
    """토큰별 번역. '!'(II) '"'(개) '#'(형) '$'(III)는 원래 칸 그대로"""
    out=[]
    if s in D and '･' in s: return D[s]
    m=re.fullmatch(r'(.*?)( +%3d%%)',s)
    if m: return D[m[1]]+m[2]
    for p in re.split(r'([･\[\]/]| (?=[ｦ-ﾟ]))',s):
        if not re.search('[ｦ-ﾟ]',p): out.append(p.replace('・','･')); continue
        q=S.get(p,D.get(p)) if S else D.get(p)
        if q is None: miss[p]=miss.get(p,0)+1; q=p
        out.append(q)
    return ''.join(out)
def collect():
    R=pickle.load(open('t1/ns.pkl','rb')); D,S=words(); miss={}; O={}
    for d in(1,2):
        L=[]; q=0x100*(d-1)
        for k,a,n,s in R[d]:
            t=s.decode('cp932')
            if k=='X' and not(a==0xee4cc+(q-4 if d==2 else 0) or 0xf1ec0<=a-q<0xf2390 or 0x108900<=a-q<0x113e00): 
                if 'ﾀｯｾｲ' not in t: continue
            if not re.search('[ｦ-ﾟ・]',t) and k!='P': continue
            short=k=='U' or k=='X' and 0x108900<=a-q<0x108cd0
            L.append((k,a,12 if short else n,s,tr(t,D,S if short else None,miss)))
        for (e,n),g in scen().items():
            if e==d: L+=[('N',(n,a),mx+1,s,tr(s.decode('cp932'),D,None,miss)) for a,mx,s in g]
        O[d]=L
    return O,miss
def cmap(e):
    f=lambda c:e[TBL+(c-0x21 if c<0x80 else c-0xa5+90)]
    asc={f(c) for c in range(0x21,0x7f)}|{f(0xa5)}
    return {c:f(c) for c in range(0xa6,0xe0) if f(c) not in asc and f(c)!=255}
def code(O,e):
    H=lambda t:[c for c in t if '가'<=c<='힣']
    n=collections.Counter(c for t in {x[4] for x in O[1]} for c in H(t))
    # 좁은 표(병기 11바이트)를 넘기는 음절에 가중치
    for x in O[1]:
        if x[0]=='U':
            for c in H(x[4]): n[c]+=2*max(0,len(x[4])+len(H(x[4]))-9)
    for x in O[1]:
        if x[0]=='X' and len(x[4])+len(H(x[4]))>=len(x[3]):
            for c in H(x[4]): n[c]+=6
    for t,mx in {(x[4],x[2]-1) for x in O[1] if x[0]=='N'}:
        for c in H(t): n[c]+=2*max(0,len(t)+len(H(t))-mx)
    n['야']+=1000
    m=cmap(e); one=sorted(m); od=sorted(n,key=lambda c:(-n[c],c)); C={}; pos={}
    for c,k in zip(od,one): C[c]=bytes([k]); pos[c]=m[k]
    use={e[TBL+i] for i in range(90+59)}; free=[i for i in range(1,160) if i not in use]   # 원래 글꼴의 빈 칸도 활용
    for i,c in enumerate(od[len(one):]): k=5*32+i if i<320 else free[i-320]; r,x=k//32,k%32; C[c]=bytes([0xe0|r,0xc0|x]); pos[c]=k
    return C,pos,min(15,5+-(-(len(od)-len(one))//32))
def enc(t,C): return b''.join(C[c] if c in C else c.encode('cp932') for c in t)
_F=ImageFont.truetype('fonts/Galmuri7.ttf',8)
def glyph(c):
    m=Image.new('1',(12,12)); ImageDraw.Draw(m).text((0,0),c,font=_F,fill=1); a=np.array(m); y=np.nonzero(a.any(1))[0]; x=np.nonzero(a.any(0))[0]
    return a,(x[0],x[-1]+1,y[0],y[-1]+1)
def font(tx,pos,rows):
    """원래 글꼴 TX(256x40) -> 한글을 더한 TX"""
    b=np.frombuffer(tx,np.uint8,5120,12).reshape(40,128); i=np.zeros((rows*8,256),np.uint8); i[:40]=np.stack([b&15,b>>4],-1).reshape(40,256)
    for t,c in((0x2f,'개'),(0x30,'형')): pos={**pos,('*',t):c}
    y0=min(glyph(c)[1][2] for c in pos if isinstance(c,str))
    for c,t in pos.items():
        if isinstance(c,tuple): t,c=c[1],t
        a,(x0,x1,ya,yb)=glyph(c); x,y=t%32*8,t//32*8; z=np.zeros((8,8),np.uint8); w=min(8,x1); z[:, :w]=a[y0-1:y0+7,:w]; assert x1<=8 and yb-y0<=7 and y0>0,(c,x1,yb-y0)
        i[y:y+8,x:x+8]=z
    p=i[:,0::2]|i[:,1::2]<<4; h=rows*8; return b'TX\0\0'+struct.pack('<IHH',12+h*128,256,h)+p.tobytes()
def asm(src,base):
    """아주 작은 SH-4 조립기"""
    L={}; out=[]; pc=0
    rows=[]
    for l in src.strip().split('\n'):
        l=l.split(';')[0].strip()
        if not l: continue
        if l.endswith(':'): L[l[:-1]]=base+pc; continue
        rows.append((base+pc,l)); pc+=2
    r=lambda s:int(s.strip('@+').lstrip('r'))
    for a,l in rows:
        o,_,g=l.partition(' '); g=[x.strip() for x in g.split(',')] if g else []
        im=lambda s:int(s[1:],0)&255
        tg=lambda s:L[s] if s in L else int(s,16)
        if o=='nop': w=9
        elif o=='mov.b' and g[0].startswith('@(r0'): w=0xc|int(g[1])<<4 if 0 else 0x000c|r(g[2])<<8|r(g[1].rstrip(')'))<<4
        elif o=='mov.b': w=0x6000|r(g[1])<<8|r(g[0])<<4
        elif o=='mov' and g[0][0]=='#': w=0xe000|r(g[1])<<8|im(g[0])
        elif o=='mov': w=0x6003|r(g[1])<<8|r(g[0])<<4
        elif o=='add' and g[0][0]=='#': w=0x7000|r(g[1])<<8|im(g[0])
        elif o=='extu.b': w=0x600c|r(g[1])<<8|r(g[0])<<4
        elif o=='cmp/eq' and g[0][0]=='#': w=0x8800|im(g[0])
        elif o=='cmp/eq': w=0x3000|r(g[1])<<8|r(g[0])<<4
        elif o=='cmp/hs': w=0x3002|r(g[1])<<8|r(g[0])<<4
        elif o=='and': w=0xc900|im(g[0])
        elif o=='or': w=0x200b|r(g[1])<<8|r(g[0])<<4
        elif o=='shll2': w=0x4008|r(g[0])<<8
        elif o=='shll': w=0x4000|r(g[0])<<8
        elif o in('bt','bf','bt/s','bf/s'): d=(tg(g[0])-a-4)//2; assert -128<=d<128; w={'bt':0x8900,'bf':0x8b00,'bt/s':0x8d00,'bf/s':0x8f00}[o]|d&255
        elif o=='bra': w=0xa000|((tg(g[0])-a-4)//2)&0xfff
        elif o=='movl': d=(tg(g[0])-(a&~3)-4)//4; assert 0<=d<256; w=0xd000|r(g[1])<<8|d
        else: raise ValueError(l)
        out.append(w)
    return struct.pack(f'<{len(out)}H',*out)
# 글자 고르기 부분: r14=문자열, r9=0xff, 결과 칸 번호 -> {t}
CODE='''
 mov.b @r14,r0
 extu.b r0,r0
 cmp/eq #0x20,r0
 bt {skip}
 mov #0xe0,r1
 extu.b r1,r1
 cmp/hs r1,r0
 bt kor
 movl {tbl},r4
 mov #0x7f,r1
 cmp/hs r1,r0
 bf/s low
 add #-33,r0
 add #-42,r0
low:
 mov.b @(r0,r4),{t}
 extu.b {t},{t}
 cmp/eq r9,{t}
 bt {skip}
 bra {alloc}
 nop
kor:
 and #31,r0
 mov r0,{t}
 shll2 {t}
 shll2 {t}
 shll {t}
 add #1,r14
 mov.b @r14,r0
 and #31,r0
 or r0,{t}
 bra {alloc}
 nop
'''
def patch(e,d,O,C,rows):
    """실행파일(bytearray) 고치기"""
    q=0x100*(d-1); P=lambda a:a-B
    find=lambda sig,n=1:[m.start() for m in re.finditer(re.escape(sig),bytes(e[:0xeb000]))]
    # (시작, 끝=할당 시작, 건너뛰기, 표 상수, 칸 레지스터)
    o1=open('fs1/1ST_READ.BIN','rb').read()
    for st,al,sk,tb,t in((0x8c0240a8,0x8c0240ea,0x8c024144,0x8c0241d4,'r13'),(0x8c023f8e,0x8c023fce,0x8c02401e,0x8c024098,'r12')):
        f=find(o1[P(st):P(st)+0x1a]+b'') ; f=[x for x in f if e[x:x+12]==o1[P(st):P(st)+12]]
        k=min(f,key=lambda x:abs(x-P(st))); dl=k-P(st); assert struct.unpack_from('<I',e,P(tb)+dl)[0]==B+TBL+q,(hex(st),hex(dl))
        c=asm(CODE.format(skip=hex(sk),tbl=hex(tb),alloc=hex(al),t=t),st); assert len(c)<=al-st,(len(c),al-st)
        e[k:k+len(c)]=c
        if len(c)<al-st: e[k+len(c):k+al-st]=b'\x09\0'*((al-st-len(c))//2)
    # 글꼴 올리는 높이 40 -> rows*8
    h=rows*8; assert h<=127,h; f=[m.start() for m in re.finditer(rb'\x40\xe0.\x81\x28\xe0(?=.\x81|.\xd2)',bytes(e[:0xeb000]),re.S)]; assert len(f)==4,f
    for a in f: e[a+4]=h
    # 문자열
    L=O[d]; pt=[x for x in L if x[0]=='P']; lo=min(x[1] for x in pt); hi=max(x[1]+len(x[3])+1 for x in pt); hi=(hi+3)&~3; A={}; b=bytearray()
    for k,a,n,s,t in pt: A[a]=lo+len(b); z=enc(t,C)+b'\0'; b+=z+b'\0'*(-len(z)%4)
    for k,a,n,s,t in L:     # 자리가 모자란 'ﾙﾅ2'(루나2)는 이 구역 끝으로 옮김
        if s=='ﾙﾅ2'.encode('cp932') and k=='X':
            r=[m.start() for m in re.finditer(re.escape(struct.pack('<I',B+a)),bytes(e))]; assert len(r)==1; struct.pack_into('<I',e,r[0],B+lo+len(b)); z=enc(t,C)+b'\0'; b+=z+b'\0'*(-len(z)%4)
    assert len(b)<=hi-lo,(len(b),hi-lo); e[lo:hi]=b.ljust(hi-lo,b'\0')
    i=0xf4ea4+q
    while P(struct.unpack_from('<I',e,i)[0]) in A: struct.pack_into('<I',e,i,B+A[P(struct.unpack_from('<I',e,i)[0])]); i+=4
    assert (i-0xf4ea4-q)//4==743
    for k,a,n,s,t in L:
        if k in 'PN' or k=='X' and s=='ﾙﾅ2'.encode('cp932'): continue
        z=enc(t,C); m=(n-1) if n else (len(s)+4&~3)-1 if not a%4 else len(s)
        if len(z)>m: print('  칸 넘침',d,hex(a),t,len(z),m); z=z[:m]
        e[a:a+max(len(s),len(z))]=z.ljust(max(len(s),len(z)),b'\0')
def data(d,raw):
    """시나리오 자료 {번호: 고친 원자료}"""
    O,_=collect(); e=open('fs1/1ST_READ.BIN','rb').read(); C,_,_=code(O,e); R={}
    for k,(n,a),m,s,t in (x for x in O[d] if x[0]=='N'):
        b=R.setdefault(n,bytearray(raw[n])); z=enc(t,C); assert b[a:a+len(s)]==s
        if len(z)>m-1: print('  칸 넘침',d,n,t,len(z),m-1); z=z[:m-1]
        b[a:a+m]=z.ljust(m,b'\0')
    return {n:bytes(b) for n,b in R.items()}
def make():
    """-> {글꼴 TX 해시: 새 TX}, 실행파일 고치는 함수"""
    import collect as cl; O,miss=collect(); assert not miss,list(miss)
    e=open('fs1/1ST_READ.BIN','rb').read(); C,pos,rows=code(O,e)
    F=bytes(cl.load(1)[598]); o=struct.unpack_from('<I',F,12)[0]; tx=F[o:o+struct.unpack_from('<I',F,o+4)[0]]; N=font(tx,pos,rows)
    return {hashlib.md5(tx).hexdigest()[:12]:N},lambda e,d:patch(e,d,O,C,rows)
if __name__=='__main__':
    sys.path.insert(0,'tools'); O,miss=collect(); print('없음',len(miss),' '.join(miss))
    e=open('fs1/1ST_READ.BIN','rb').read(); C,pos,rows=code(O,e); print('음절',len(C),'1바이트',sum(len(v)==1 for v in C.values()),'줄',rows)
    for d in(1,2):
        b=bytearray(open(f'fs{d}/1ST_READ.BIN','rb').read()); patch(b,d,O,C,rows)
        import collect as cl; data(d,cl.load(d))
    N=list(make()[0].values())[0]; p=np.frombuffer(N,np.uint8,offset=12).reshape(-1,128); i=np.stack([p&15,p>>4],-1).reshape(-1,256); Image.fromarray(np.where(i==0,0,255-(np.maximum(i,1)-1)*80).astype(np.uint8)).resize((1280,rows*40),0).save('cap/f.png')
