# 예고 동영상(NEXT576.SFD): 화면 글자 한글화 + 대사 자막
import sys,os,subprocess,struct,numpy as np,cv2; sys.path.insert(0,'tools'); from imk import *; import sfd
W,H=576,288; N=706; FB=W*H*3//2; FPS=30000/1001
def txt(items):
    """640×480 좌표의 글자들 → 576×288 RGBA. (글자,중심x,중심y,높이,글꼴,색,테두리색,테두리,칸폭)"""
    A=np.zeros((480,640,4),np.float32)
    for t,cx,cy,h,f,c,oc,ol,cw in items:
        g=Sheet.glyph(Sheet,t,f,h*SS); 
        if not cw: cw=g.shape[1]/SS*.68      # 게임은 576×288 그대로 보여 주므로 가로를 좁혀 바른 비율로
        if cw: g=cv2.resize(g,(int(cw*SS),g.shape[0]),interpolation=cv2.INTER_AREA)
        big=np.zeros((480*SS,640*SS),np.float32); y=int(cy*SS-g.shape[0]/2); x=int(cx*SS-g.shape[1]/2); assert x>=0,t; big[y:y+g.shape[0],x:x+g.shape[1]]=g
        dn=lambda z:cv2.resize(z,(640,480),interpolation=cv2.INTER_AREA); C=lambda c:np.broadcast_to(np.array(c,np.float32),(480,640,3))
        if ol: r=int(ol*SS); A=over(A,C(oc),dn(cv2.dilate(big,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))))
        A=over(A,C(c),dn(big))
    P=A.copy(); P[...,:3]*=P[...,3:]/255; P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA); P[...,:3]/=np.maximum(P[...,3:]/255,1e-4); return P
SUB=[(4.5,7.75,'드디어 시작되는 화조 공연 『소년 레드』'),(7.85,9.8,'주역 쟁탈전이 또다시!'),(9.85,11.95,'이기면 주역, 지면 조역!'),(12.0,13.8,'지력, 체력, 그리고 시운!'),(14.3,16.6,'다음 회, 화조대전 컬럼스 2'),(16.62,18.9,'『붉은 가면은 누구의 손에』'),(19.0,20.85,'다이쇼 벚꽃에 낭만의 폭풍!'),(20.9,22.95,'이 주역, 양보할 수 없어요!')]
def render():
    X=np.fromfile('t1/nx2.yuv',np.uint8).reshape(N,FB); G=lambda k:cv2.cvtColor(X[k].reshape(H*3//2,W),cv2.COLOR_YUV2RGB_I420).astype(np.float32)
    def put(k,f): X[k]=cv2.cvtColor(np.clip(f+.5,0,255).astype(np.uint8),cv2.COLOR_RGB2YUV_I420).reshape(-1)
    lum=X[:,:W*H].reshape(N,-1); ref=next(k for k in range(100,130)); R=G(ref); mask=R[...,0]>200; me=cv2.erode(mask.astype(np.uint8),np.ones((5,5)))>0; bg=cv2.dilate(mask.astype(np.uint8),np.ones((9,9)))==0
    cell=[(4,146),(146,290),(290,430),(430,572)]; M=[]
    # 다섯 글자: 1단계 '다음', 이어서 회·예·고
    al=[txt([(c,64+128*i,240,440,'sh',(255,255,255),0,0,118)])[...,3]/255 for i,c in enumerate('다음회예고')]; ST=[np.maximum(al[0],al[1]),al[2],al[3],al[4]]
    end=next(k for k in range(150,200) if G(k)[...,1].max()<20)   # 장면이 까맣게 끝나는 프레임
    S=G(end-3); n=0
    for k in range(47,end-3):
        f=G(k); B=np.median(f[bg],0); T=[np.median(f[:,a:b][me[:,a:b]],0) for a,b in cell]
        if k<143:
            if B.min()>250 or f[bg].std()>30: continue
            o=np.broadcast_to(B,(H,W,3)).copy()
            for a,t in zip(ST,T): o=o*(1-a[...,None])+t*a[...,None]
        else:
            g=min(1,f[bg][:,1].sum()/max(1,S[bg][:,1].sum())); s=S*g; r=float(np.clip(np.median((f-s)[me][:,0])/235,0,1)); a=np.maximum.reduce(ST)[...,None]
            if r<.02: continue
            o=np.clip(s+a*np.array([255*r,0,0]),0,255)
        put(k,o); n+=1
    print('예고 글자',n,'끝',end)
    def cap(a,b,layer,fade=0):
        q=layer[...,3:]/255
        for k in range(a,b):
            w=min(1,(k-a+1)/(fade+1),(b-k)/(fade+1)); f=G(k); put(k,f*(1-q*w)+layer[...,:3]*q*w)
    WH=(255,255,255); PK=(190,20,90)
    cuts=[k for k in range(1,N) if np.abs(lum[k].astype(int)-lum[k-1]).mean()>25]; nx=lambda k:min(c for c in cuts if c>k)
    lg=txt([('사쿠라대전 화조대전 컬럼스 2',320,362,31,'e',WH,(20,60,150),3,0)]); a=nx(27); cap(a,nx(a),lg); print('로고',a,nx(a))
    for a,b,t in ((331,340,'우체통'),(340,349,'스쿠터'),(349,364,'전투원')): cap(a,b,txt([(c,318,130+62*i,40,'h',(255,50,255),WH,3,30) for i,c in enumerate(t)]))
    cap(394,407,txt([('대흉',72,408,44,'h',(10,5,5),(255,200,60),4,0)]))
    for a,b,t in SUB: cap(round(a*FPS),round(b*FPS),txt([(t,320,436,33,'e',WH,(10,10,10),3,0)]),2)
    X.tofile('t1/ko.yuv'); return X
def encode(q):
    subprocess.run([os.path.abspath('tools/ffmpeg.exe'),'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-r','30000/1001','-i','t1/ko.yuv','-threads','1','-c:v','mpeg1video','-qscale:v',str(q),'-g','15','-flags','+cgop','-sc_threshold','1000000000','-bf','2','-b_strategy','0','-mbd','rd','-f','mpeg1video',f't1/ko{q}.m1v'],check=True); return open(f't1/ko{q}.m1v','rb').read()
def mux(e,b):
    """원본 묶음 배치를 유지하고 영상 자료·PTS만 바꿈. 그림마다 원본 위치보다 앞서지 않게 0을 채움"""
    L=[p for p in sfd.packs(b) if p[2]==0xe0]; oe=sfd.es(b); OP=sfd.pics(oe); P=sfd.pics(e); assert len(P)==len(OP)==N,(len(P),len(OP)); D=sfd.disp(P)
    e=bytearray(e); e[4:8]=oe[4:8] if 0 else e[4:7]+bytes([oe[7]])   # 화면비·프레임 부호
    o=bytearray(); st=[]; lag=0; tail=len(oe)
    for i,p in enumerate(P):
        d=e[p[0]:P[i+1][0] if i+1<N else len(e)]
        if i==N-1 and d[-4:]==b'\0\0\1\xb7': d=d[:-4]
        o+=b'\0'*max(0,OP[i][0]-len(o)); lag=max(lag,len(o)-OP[i][0]); st.append(len(o)); o+=d
    x=oe.rfind(b'\0\0\1\xb7'); 
    if x>=0: o+=b'\0'*max(0,x-len(o))+b'\0\0\1\xb7'
    assert len(o)<=tail,(len(o),tail); o+=b'\0'*(tail-len(o)); r=bytearray(b); pos=0; i=0
    # 시작 번호: 앞머리를 뺀 원래 PTS 규칙 = 3006 + 3003×표시순서(정수 반올림)
    for s,en,c,q,pp,pt,dt in L:
        n=en-q; r[q:en]=o[pos:pos+n]; k=next((j for j in range(max(0,i-2),N) if st[j]>=pos),None)
        if k is not None: i=k
        if pp is not None:
            if k is None or st[k]>=pos+n: k=None
            enc=lambda v,m:bytes([m<<4|(v>>30&7)<<1|1,v>>22&255,(v>>15&127)<<1|1,v>>7&255,(v&127)<<1|1])
            if k is not None:
                v=3006*(D[k]+1); w=3006*k
                if dt is not None: r[pp:pp+5]=enc(v,3); r[pp+5:pp+10]=enc(max(3006,w),1)
                else: r[pp:pp+5]=enc(v,2)
        pos+=n
    print('지연 최대',lag,'남음',tail-len(o)); return bytes(r)
if __name__=='__main__':
    if 'enc' not in sys.argv: render()
    b=open('orig/NEXT576.SFD','rb').read()
    # GOP마다 원본 자리에 맞는 화질을 고름
    OP=sfd.pics(sfd.es(b)); C=[]
    for q in (3,5,8,13,20):
        e=encode(q); P=sfd.pics(e); C.append((q,e,P,[i for i in range(N) if e[P[i][0]+3] in(0xb3,0xb8)]))
    assert all(c[3]==C[0][3] for c in C); gs=C[0][3]+[N]; out=bytearray(); pos=0; use=[]
    for a,z in zip(gs,gs[1:]):
        for q,e,P,_ in C:
            n=pos; lag=0
            for i in range(a,z): n=max(n,OP[i][0]); lag=max(lag,n-OP[i][0]); n+=(P[i+1][0] if i+1<N else len(e))-P[i][0]
            if lag<45000 and (z>=N or n-OP[z][0]<20000): break
        use.append(q); pos=n; out+=e[P[a][0]:P[z][0] if z<N else len(e)]
    print('화질',use); e=bytes(out)
    r=mux(e,b); open('t1/NEXT576.SFD','wb').write(r)
    subprocess.run([os.path.abspath('tools/ffmpeg.exe'),'-v','error','-y','-f','mpeg','-i','t1/NEXT576.SFD','-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','t1/chk.yuv'])
    A=np.fromfile('t1/chk.yuv',np.uint8).reshape(-1,FB); K=np.fromfile('t1/ko.yuv',np.uint8).reshape(-1,FB); print('확인 프레임',len(A),'평균 오차',round(float(np.abs(A[:N,:W*H:7].astype(int)-K[:len(A),:W*H:7]).mean()),2))
    fr=[33,50,60,68,80,87,100,150,158,164,168,180,250,310,335,345,355,400,440,470,540,560,600,620,660,690]; o=Image.new('RGB',(6*330,5*250))
    for i,k in enumerate(fr): o.paste(Image.fromarray(cv2.cvtColor(A[k].reshape(H*3//2,W),cv2.COLOR_YUV2RGB_I420)).resize((326,246)),(i%6*330,i//6*250))
    o.save('tmp_b.png')
