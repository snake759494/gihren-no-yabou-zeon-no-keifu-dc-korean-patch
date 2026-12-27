"""python tools/build.py [1|2]  : 번역 그림을 만들어 두 디스크를 빌드"""
import sys,os,struct,time,pickle,glob,re,numpy as np; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tools'); import mkd,sd0,rb,ko,necc,img
def trans():
    """txt.pkl 번호별 번역"""
    import chk; K={}
    for f in glob.glob('trans/k*.txt'): K.update({k:v[1] for k,v in chk.load(f).items()})
    return K
def texts(K,skip):
    """대사가 아닌 고정 배치 글 -> {hash: 새 TX}"""
    R=pickle.load(open('t1/txt.pkl','rb')); N={}
    for n,r in enumerate(R):
        if n not in K or r[0] in skip: continue
        w=64 if n==2984 else r[1]   # '赤鼻'(2글자) 자리는 넓혀서 '아카하나'
        L=ko.wrap(K[n],w); assert len(L)*16<=r[2],(n,L); N[r[0]]=ko.tx(ko.IDX[ko.block(L,w,r[2])])
    return N
def part(m):
    """그림 묶음 하나(입력이 그대로면 저장해 둔 것을 씀)"""
    q=f't1/c_{m}.pkl'; src=glob.glob('trans/*.txt')+[f for f in glob.glob('tools/*.py') if os.path.basename(f) not in('build.py','play.py','fc.py','ram.py','stub.py','asr.py')]; key=sorted((f,os.path.getmtime(f)) for f in src)
    if os.path.exists(q):
        k,v=pickle.load(open(q,'rb'))
        if k==key: return v
    if m=='dlg':
        import dlg; K=trans(); N,X=dlg.make(K); N.update(texts(K,N)); v=(N,X)
    elif m=='small': import small; v=(small.make()[0],None)
    else: import clamp; v=(clamp.fix(__import__(m).make()),None)
    pickle.dump((key,v),open(q,'wb')); return v
def new():
    from concurrent.futures import ProcessPoolExecutor; N={}
    with ProcessPoolExecutor(4) as p:
        for v,X in p.map(part,('dlg','ui','names','small')):
            N.update(v)
            if X is not None: pickle.dump(X,open('t1/dx.pkl','wb'))
    return N
def raw(d):
    import ending; X=ending.make(d); Y=pickle.load(open('t1/dx.pkl','rb'))[d]; assert not set(X)&set(Y); X.update(Y)
    import staff,collect; Y=staff.make(collect.load(d),4322 if d==1 else 0); assert not set(X)&set(Y); X.update(Y)
    import title; Y=title.make(collect.load(d),1752 if d==1 else 1879); assert not set(X)&set(Y); X.update(Y)
    import small; F,b=mkd.files(d); q=127*(d-1); Z=small.data(d,{i:sd0.dec(b[k][s*2048:(s+z)*2048]+bytes(64))[0] for i,k,s,z,r in F if 22+q<=i<28+q}); assert not set(X)&set(Z); X.update({i:{'':v} for i,v in Z.items()}); return X
def archive(d,N,X):
    """새 AZZZZZZZ0/1.MKD, 실행파일"""
    F,b=mkd.files(d); n,m,T=mkd.table(b[0]); U=set(); H={x[7]:0 for x in ()}
    P=pickle.load(open(f't1/tex{d}.pkl','rb')); W={x[0] for x in P if x[2]=='TX' and x[8] in N}|set(X)
    st=[0,0]
    def f(x):
        i,k,s,z,r=x; q=b[k][s*2048:(s+z)*2048]
        if i not in W: return i,k,q,r
        o,_=sd0.dec(q+bytes(64)); v=rb.rebuild(o,N,U,X.get(i)); st[1]=max(st[1],len(v)-len(o)); e=sd0.enc(v); e+=b'\0'*(-len(e)%4); e=e[:4]+struct.pack('<I',len(e))+e[8:]; st[0]+=1
        return i,k,e.ljust(-(-len(e)//2048)*2048,b'\0'),len(e)%2048 or 2048
    with ThreadPoolExecutor(5) as p: R=list(p.map(f,F,chunksize=1))
    # 배치: 한 번 정한 자리(슬롯)를 되도록 유지 -> 에뮬 상태 저장을 다음 빌드에서도 쓸 수 있음
    Z={i:z for i,k,s,z,r in F}; ln={i:len(q)//2048 for i,k,q,r in R}; lp=f't1/lay{d}.pkl'; S=pickle.load(open(lp,'rb')) if os.path.exists(lp) else None
    if os.environ.get('REL'): S=ln      # 배포판은 틈 없이
    elif S is None or any(ln[i]>S[i] for i in ln):
        print(f'디스크{d} 자리 새로 배정',[i for i in ln if S and ln[i]>S[i]][:9]); S=dict(ln); room=[T[n+1][0]-sum(ln[i] for i,k,q,r in R if k==0)-40,T[m+1][0]-sum(ln[i] for i,k,q,r in R if k==1)-40]
        for i,k,q,r in sorted(R,key=lambda x:(x[0] not in W,-ln[x[0]])):
            e=min(max(1,ln[i]//40),room[k]) if i in W else 0
            if e>0: S[i]+=e; room[k]-=e
        pickle.dump(S,open(lp,'wb'))
    O=[bytearray(),bytearray()]; t=[None]*(m+2)
    for i,k,q,r in R: t[i]=(len(O[k])//2048,r); O[k]+=q.ljust(S[i]*2048,b'\0')
    t[n+1]=(len(O[0])//2048,0); t[m+1]=(len(O[1])//2048,0); assert t[n+1][0]<65536
    for i,x in enumerate(t): struct.pack_into('<HH',O[0],0x24+i*4,*x)
    for k in (0,1): assert len(O[k])<=len(b[k]),(k,len(O[k]),len(b[k])); O[k]+=bytes(len(b[k])-len(O[k]))
    print(f'디스크{d} 파일 {st[0]} 교체, 텍스처 {len(U)}/{len(N)}, 해제 크기 증가 최대 {st[1]}, 끝 섹터 {t[n+1][0]}/{T[n+1][0]} {t[m+1][0]}/{T[m+1][0]}')
    return {'AZZZZZZZ0.MKD':bytes(O[0]),'AZZZZZZZ1.MKD':bytes(O[1])},U
def exe(d,N,U,FW):
    """실행파일: 내장 SD0(페이즈 제목), 계급표, 특별 플랜 이름 배치표"""
    e=bytearray(open(f'fs{d}/1ST_READ.BIN','rb').read()); o=e.index(b'SD0\0',0xf0000); n=struct.unpack_from('<I',e,o+4)[0]; v,_=sd0.dec(bytes(e[o:o+n+64])); c=sd0.enc(rb.rebuild(v,N,U)); assert len(c)<=n,(len(c),n)
    c=c[:4]+struct.pack('<I',n)+c[8:]; e[o:o+n]=c.ljust(n,b'\0')
    i=e.index(bytes.fromhex('4142434446454544')); e[i+5]=0x44      # 軍曹 -> 중사
    i=e.index(bytes.fromhex('020903 1f3302 0000'.replace(' ',''))); k=0
    while e[i+1] and e[i]<=72 and (e[i+3]<=72 or e[i+3]==255) and e[i+2] in(1,2,3):
        a,b=e[i],e[i+3]
        if a in FW: e[i+1:i+3]=bytes((8,3)); 
        if b!=255:
            if a in FW: e[i+4]=8+FW[a]+5
            if b in FW: e[i+5]=3
        i+=12; k+=1
    import small; small.make()[1](e,d)
    print(f'디스크{d} 내장 그림 {len(c)}/{n}, 플랜 이름 {k}개'); return bytes(e)
FI={d:{l.split(' ',2)[2].strip():tuple(map(int,l.split(' ',2)[:2])) for l in open(f'list{d}.txt',encoding='utf8')} for d in (1,2)}
def write(d,R):
    src=f'disc/o{d}_3.bin'; dst=f'disc/k{d}_3.bin'; import shutil
    if not os.path.exists(dst): shutil.copy(src,dst)
    assert not os.path.samefile(src,dst); c=0
    with open(dst,'r+b') as f:
        for p,v in R.items():
            lba,sz=FI[d][p]; cap=(sz+2047)//2048; assert len(v)<=cap*2048,(p,len(v),sz); v=v.ljust(cap*2048,b'\0')
            for a in range(0,cap,4096):
                n=min(4096,cap-a); f.seek((lba+a-45000)*2352); S=np.frombuffer(f.read(n*2352),np.uint8).reshape(-1,2352).copy(); D=np.frombuffer(v,np.uint8,count=n*2048,offset=a*2048).reshape(-1,2048)
                h=np.where((S[:,16:2064]!=D).any(1))[0]
                if not len(h): continue
                T=S[h]; T[:,16:2064]=D[h]; S[h]=necc.fix(T); f.seek((lba+a-45000)*2352); f.write(S.tobytes()); c+=len(h)
    print(f'디스크{d} 기록 {c}섹터')
def one(d,N,FW):
    t=time.time(); R,U=archive(d,N,raw(d)); R['1ST_READ.BIN']=exe(d,N,U,FW); import www; R.update(www.make()); a=time.time(); write(d,R); print(f'디스크{d} 재조립 {a-t:.1f}초, 기록 {time.time()-a:.1f}초',flush=True); return U
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    t=time.time(); N=new(); print('그림',len(N),round(time.time()-t,1),flush=True); D=list(map(int,sys.argv[1] if len(sys.argv)>1 else '12'))
    with ProcessPoolExecutor(2) as p: al=set().union(*p.map(one,D,[N]*len(D),[__import__('ui').FW]*len(D)))
    if len(D)==2: print('안 쓰인 새 그림',len(set(N)-al))
