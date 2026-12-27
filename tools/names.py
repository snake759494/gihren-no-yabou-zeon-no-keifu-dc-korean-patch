"""명판·개발계획 제목·연표/안내문·동영상 제목·페이즈·로고"""
import pickle,re,os,functools,numpy as np; from PIL import Image,ImageDraw,ImageFont
import ko,ui,win
TT=os.path.join(ko.B,'')
@functools.lru_cache(None)
def ft(n,s): return ImageFont.truetype(f'{TT}{n}.ttf',s)
def cover(t,font,s,maxw=None,H=64,base=44,sp=0,shear=0):
    """큰 배율로 그린 뒤 줄여 피복률(0~1). maxw 넘으면 가로로 좁힘. 잉크 가로만 자르고 세로는 기준선 base 유지"""
    z=4; F0=ft(font,s*z); f=None; W=int(F0.getlength(t))+s*z*2+sp*z*len(t); im=Image.new('L',(W+H*z,H*z)); d=ImageDraw.Draw(im); x=s*z//2
    for c in t: f=ko.alt(s*z) if c in ko.ALT else F0; d.text((x,base*z),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+sp*z
    if shear: im=im.transform(im.size,Image.AFFINE,(1,shear,-shear*base*z,0,1,0),Image.BILINEAR)
    a=np.asarray(im); k=np.where(a.any(0))[0]; im=im.crop((int(k[0]),0,int(k[-1])+1,H*z)); w=im.width/z
    if maxw and w>maxw: w=maxw
    return np.asarray(im.resize((max(1,int(round(w))),H),Image.BOX)).astype(float)/255
def engrave(A,t,box,s,log,key,base):
    """홈 새김: 어두운 글자 + 오른쪽 아래 밝은 선. base=box 안 기준선"""
    x0,y0,x1,y1=box; W=x1-x0; c=cover(t,'NanumSquareNeo-dEb',s,maxw=W-2); c=np.clip(c*1.25,0,1); h,w=c.shape
    if W-2<=w and cover(t,'NanumSquareNeo-dEb',s).shape[1]>(W-2)*1.45: log.append(f'{key} 너무 좁음 {t}')
    x=int(round((x0+x1)/2-w/2)); G=A[y0:y1,x0:x1].astype(float); C=np.zeros(G.shape); 
    c=c[44-base:44-base+y1-y0]; C[:c.shape[0],x-x0:x-x0+w]=c
    S=np.zeros_like(C); S[1:,1:]=C[:-1,:-1]; S=np.clip(S*.85,0,1)
    G=G*(1-S)+1.5*S; G=G*(1-C)+14*C; m=(C>.05)|(S>.05); A[y0:y1,x0:x1]=np.where(m,np.clip(np.round(G),1,15),A[y0:y1,x0:x1]).astype(np.uint8)
def names():
    """도감 파일번호 -> 이름"""
    import chk,glob
    T=pickle.load(open('t1/txt.pkl','rb')); K={}
    for f in glob.glob('trans/k*.txt'): K.update({k:v[1] for k,v in chk.load(f).items()})
    N={}
    for i,r in enumerate(T):
        for d,f,p in r[4]:
            if int(d)==1 and 3781<=int(f)<4230 and p.startswith('/0') and i in K: N[int(f)]=K[i]
    N.update({k:v for k,v in M()['0'].items()}); return N
@functools.lru_cache(None)
def M():
    D={};s=None
    for l in open('trans/msg.txt',encoding='utf8').read().split('\n'):
        if l[:1]=='@': s=l[1:].split(' ',1); fm=s[1] if len(s)>1 else '%s'; s=s[0]; D[s]={}
        elif l: n,t=l.split(' ',1); D[s][int(n)]=fm.replace('%s',t)
    return D
ARM=dict(zip([620,621,626,627,636,637,638,639,640,655,656,658,659,681,682,685,686,687,689,690,691,694,695,696,697,698,704,705,706,707,716,717,719,720,722,723,729,730],'ABABABABCABABABABCABCABCABABABABABABAB'))
def plate(f,N):
    n=N[3781+f-443-(f>598)]
    if f in ARM: n=re.split(r'[:/]',n)[0].strip()+f'(무장{ARM[f]})'
    if f==601: n='짐 커맨드(지상전 사양)'
    if f in(662,): n='릭 디아스(크와트로 전용)'
    n=n.replace(': 티탄즈 사양','(티탄즈 사양)').replace(': 메가 바주카 런처','(메가 바주카)').replace('프로토 제로(제로 무라사메)','제로 무라사메').replace('캐스발 렘 다이쿤','캐스발 다이쿤').replace('가브리엘 라미레스 가르시아','가브리엘 가르시아').replace('【알렉스】','"알렉스"').replace('신 마츠나가 전용','S. 마츠나가 전용').replace('Mk-II 디펜서/티탄즈','Mk-II 디펜서')
    return re.sub(r'강화인간 (\d+)호.*',r'강화인간-\1',n)
def line(a,t,log,key):
    """검은 바탕 16줄 흰 글씨(대사 글꼴). 'a-b:글'은 그 열만"""
    H,W=a.shape; A=a.copy(); seg=[]
    for p in t.split('|'):
        m=re.match(r'(\d+)-(\d+):(.*)$',p); seg.append((int(m[1]),int(m[2]),m[3]) if m else (0,W,p))
    for x0,x1,s in seg:
        x1=min(x1,W); A[:,x0:x1]=0; ic={'Ⓐ':None,'Ⓑ':None}; w=x1-x0; z=14
        while z>11 and ko.width(s,'cBd',z)>w: z-=1
        if ko.width(s,'cBd',z)>w: log.append(f'{key} 넘침 {ko.width(s,"cBd",z)}>{w} {s}')
        c=ko.cov(s,'cBd',z,W=w,H=H,base=13 if H>=16 else H-2); A[:,x0:x1]=ko.IDX[c]
        if 'Ⓐ' in s or 'Ⓑ' in s:
            i=min(s.find(q) for q in 'ⒶⒷ' if q in s); src=0 if i==0 else 144; x=x0+ko.width(s[:i],'cBd',z)+(ko.adv(s[i],'cBd',z)-16)//2; x=max(0,x); A[:,x:x+16]=a[:,src:src+16]
    return A
def fillgrad(cv,G):
    """cv 피복률, G 행별 색번호 -> idx(0 투명)"""
    g=np.asarray(G,float)[:,None]; v=np.round(15-(15-g)*np.clip(cv*1.15,0,1)); return np.where(cv>.12,np.clip(v,1,15),0).astype(np.uint8)
def logo(a,t,s,log,key,dark=False):
    """기울인 금속 글자 + 왼쪽 아래로 늘어진 그림자"""
    H,W=a.shape; s0=s; big=H>=27
    while cover(t,'NanumSquareNeo-eHv',s,shear=.25).shape[1]>W-12 and s>s0-5: s-=1
    b=22 if big else 20 if H>=25 else 17 if H>=22 else H-6; c=cover(t,'NanumSquareNeo-eHv',s,maxw=W-12,shear=.25); W0=np.where(a.any(0))[0][-1]+1; r=min(1.18,(W0-12)/c.shape[1])
    if r>1.03: c=np.asarray(Image.fromarray(c.astype(np.float32)).resize((int(c.shape[1]*r),c.shape[0]),Image.BICUBIC)).clip(0,1)
    h,w=c.shape; F=np.zeros((H+24,W+24)); x=(9 if big else 6); y=44-b
    F[:H,x:x+w]=c[y:y+H]; S=np.zeros_like(F); D=6 if big else 4
    for k in range(1,D+1): S[k:,:-k]=np.maximum(S[k:,:-k],F[:-k,k:])
    F=F[:H,:W]; S=S[:H,:W]; o=np.zeros((H,W),np.uint8)
    y=np.arange(H); sg=np.interp(y,[b*.4,b*.6,b,H-1],[9,7,9,12]); mg=np.interp(y,[b-s*.85,b-s*.45,b-s*.3,b],[5,1,1,4]); 
    q=fillgrad(S,sg); o=np.where(q>0,q,o)
    E=np.zeros_like(F)
    for dx,dy in((1,0),(0,1),(1,1),(-1,0),(0,-1),(-1,1)): E=np.maximum(E,np.roll(np.roll(F,dy,0),dx,1))
    o=np.where(E>.35,np.where(E>.6,13,np.maximum(o,11)),o); q=fillgrad(F,mg); f=F[:,:]; o=np.where(f>.2,np.clip(np.round(13-(13-mg[:,None])*np.clip(f*1.1,0,1)),1,15),o).astype(np.uint8); return o
LOGO={'13.1/0':'지구연방군','13.1/1':'연방 DISC·특별편','13.1/2':'티탄즈','13.1/3':':자미토프','13.1/4':':시로코','13.1/5':'델라즈 플리트','13.1/6':'에우고','13.1/7':'지온 공국','13.1/8':'정통 지온','13.1/9':'신생 지온','13.1/10':'네오 지온','13.1/11':'액시즈','13.1/12':'지온 DISC·특별편','13.1/13':'확장 소켓','1752.0/6':'확장 소켓','1752.0/11':'메카닉 도감','1752.0/12':'캐릭터 도감','1752.0/13':'무비 리플레이'}
FAC={3:'지온 공국군',4:'지구연방군',5:'델라즈군',6:'네오 지온군',7:'정통 지온군',8:'신생 지온군',9:'액시즈군',10:'에우고군',11:'티탄즈군'}
def cvname(t,W):
    for z,sp in((14,0),(14,-1),(13,0),(13,-1),(12,0),(12,-1),(11,0),(11,-1),(10,0)):
        w=ko.width(t,s=z)+sp*len(t)
        if w<=W: return ko.cov(t,s=z,W=W,sp=sp)
    raise ValueError(t)
CV={'33d84f9c7f09': '이케다', '883ff075977f': '한', 'af7104c7a53d': '호키', 'aff482be2463': '토쿠마루', '3f4907ba328e': '츠지타니', 'bb3a18c0ede4': '코바야시', '539072f78a1d': '시마다', 'cd6d00ec23ac': '야마다', 'dd2e929f9d29': '후지이', '99ed1606797b': '츠다', '44c81f0ee306': '무라마츠', 'b786036a51d4': '오카모토', '01dd5e719f18': '이노우에', '0709aeae3fd2': '겐다', 'fb84dd89f6f7': '토다', 'cb3643992704': '사와키', 'efa913c3b836': '미키모토', 'f850c4b4d5d3': '호리카와', 'b3014228b883': '미도리카와'}
PH={0:'전략 페이즈',1:'행동 설정 페이즈',2:'공격 실행 페이즈',3:'적 사고 페이즈'}
def make(log=None):
    lg=[] if log is None else log; R,I=ui.index(); C={}; K={}
    def put(k,A,key): C[k]=A; K[k]=key
    N=names(); Z=np.stack([R[I[1,f'{f}.1/0']][0] for f in range(599,893) if f!=699 and (1,f'{f}.1/0') in I and R[I[1,f'{f}.1/0']][0].shape==(13,180)]); MB=np.apply_along_axis(lambda v:np.bincount(v).argmax(),0,Z).astype(np.uint8)
    for y in range(1,12):
        for x in range(26,152):
            m=np.median(MB[y,x-4:x+5]);
            if abs(int(MB[y,x])-m)>1.5: MB[y,x]=int(m)
    for f in range(443,893):
        k=I.get((1,f'{f}.1/0'))
        if k is None or k in C or f==598: continue
        a=R[k][0]; H,W=a.shape
        if W==104: b=(1,0,101,12); s=10
        else: b=(24,1,154,12); s=10
        B=ui.restore(a,b)[0] if W==104 or f==699 else MB.copy(); engrave(B,plate(f,N),b,s,lg,f,10 if W==104 else 9); put(k,B,str(f))
    for l in open('trans/dev.txt',encoding='utf8'):
        f,t=l.rstrip('\n').split(' ',1); k=I.get((1,f'{f}.1/2'))
        if k is None: lg.append('없음 '+f); continue
        a=R[k][0]; b=(0,0,129,20); B,_=ui.restore(a,b); engrave(B,t,b,13,lg,f,15); put(k,B,f)
    for s,D in M().items():
        for n,t in D.items():
            key=(f'{s}.{n}/0' if s=='3742' else f'{n}/0' if s=='0' else f'{s}/{n}'); k=I.get((1,key)) or I.get((2,key))
            if k is None: lg.append('없음 '+key); continue
            put(k,line(R[k][0],t,lg,key),key)
    for l in open('trans/movie.txt',encoding='utf8'):
        k,t=l.rstrip('\n').split(' ',1); d,n=k.split(':'); key=('1752' if d=='1' else '1879')+f'.11/{n}'; k=I.get((int(d),key)); 
        if k is None: lg.append('없음 '+key); continue
        put(k,line(R[k][0],t,lg,key),key)
    T=[r[0] for r in pickle.load(open('t1/txt.pkl','rb'))]; P={p[0][0]:k for k,(a,p,l) in R.items() if len(p)==1}
    for i,t in enumerate(open('trans/area.txt',encoding='utf8').read().strip().split('|')): k=P[T[i]]; put(k,line(R[k][0],t,lg,f'지역{i}'),f'지역{i}')
    k=I[1,'4230.0/2']; put(k,line(R[k][0],'작품',lg,'작품'),'작품')
    for key,t in LOGO.items():
        k=I[1,key]; a=R[k][0]; put(k,logo(a,t,23 if a.shape[0]>=27 else 20 if a.shape[0]>=25 else 16 if a.shape[0]>=22 else 12,lg,key),key)
    for n,t in FAC.items():
        k=I[1,f'274/{n}']; a=R[k][0]; H,W=a.shape; c=cover(t,'NanumSquareNeo-eHv',13,maxw=W-4); o=np.zeros((H,W)); F=np.zeros((H,W)); e=min(W-3,int(np.where((a>0).any(0))[0][-1])-1); F[:,e-c.shape[1]:e]=c[44-12:44-12+H]; S=np.zeros_like(F); S[1:,1:]=F[:-1,:-1]
        v=np.where(S>.3,3,0); v=np.where(F>.35,np.where(F>.65,14,9),v); put(k,v.astype(np.uint8),f'274/{n}')
    # 'XX군 ·사고 중' 막대(두 장에 걸침)
    a0,a1=R[I[1,'274/0']][0],R[I[1,'274/1']][0]; A=np.hstack([a0,a1]); b=(131,3,184,23); B,_=ui.restore(A,b); D=np.abs(A.astype(int)-B)>1; c=cover('·사고 중','NanumSquareNeo-eHv',13); F=np.zeros(A.shape); F[17-12:17-12+16,134:134+c.shape[1]]=c[44-12:44-12+16]; S=np.zeros_like(F); S[1:,1:]=F[:-1,:-1]; B=np.where(S>.3,3,B); B=np.where(F>.35,np.where(F>.65,14,9),B).astype(np.uint8)
    k=I[1,'274/2']; H,W=R[k][0].shape; Q=F[5:5+H,139:139+W]; assert F[:,139+W:].max()<.1; put(k,np.where(Q>.65,1,np.where(Q>.35,8,0)).astype(np.uint8),'274/2')   # 깜빡이는 글자(바탕 글자와 겹침)
    put(I[1,'274/0'],B[:,:a0.shape[1]],'274/0'); put(I[1,'274/1'],B[:,a0.shape[1]:],'274/1')
    for n,t in PH.items():
        k=I[1,f'9999.0/{n}']; a=R[k][0]; H,W=a.shape; c=np.pad(cover(t,'SeoulHangangEB',35,maxw=W-6,H=64,base=44),((0,0),(1,2))); c=np.maximum(np.maximum(c,np.roll(c,1,1)),np.roll(c,2,1)*.6); o=np.zeros((H,W),np.uint8); x=(W-c.shape[1])//2; q=c[44-28:44-28+H]; o[:,x:x+c.shape[1]]=np.where(q>.06,np.clip(np.round(15-14*np.clip(q*1.1,0,1)),1,15),0); put(k,o,f'9999.0/{n}')
    out={}
    for k,A in C.items(): assert A.shape==R[k][0].shape; win.split_parts(A,R[k][1],out)
    # 인물 도감 성우 이름(글 목록에 없던 19개)
    for h,t in CV.items(): v=pickle.load(open('t1/lefti.pkl','rb'))[h][1]; out[h]=ko.tx(ko.IDX[cvname(t,v.shape[1])])
    # 지역 이름 '茨の園': 원본 48px -> 폭을 늘림(PTN 재배치는 rb가 처리)
    out['630045b607c0']=ko.tx(line(np.zeros((16,80),np.uint8),'가시나무 정원',lg,'363'))
    out.update(win.make()); make.C=C; make.K=K; make.R=R
    if log is None and lg: print('\n'.join(lg))
    return out
if __name__=='__main__':
    import sys; sys.path.insert(0,'t1'); lg=[]; make(lg); print('\n'.join(lg)); from s6 import big
    from s2 import sheet
    S=[(make.K[k],A) for k,A in make.C.items()]; pn=lambda k:k.isdigit()
    sheet([z for z in S if pn(z[0]) and int(z[0])<893],'na'); sheet([z for z in S if pn(z[0]) and int(z[0])>=893],'nb')
    sheet([z for z in S if not pn(z[0]) and z[0] not in LOGO and z[0][:3] not in('274','999')],'nc')
    big([z for k,A in make.C.items() if make.K[k] in LOGO or make.K[k][:3] in('274','999') for z in ((make.K[k],make.R[k][0]),('',A))],'nd')
