"""INTERNET(드림패스포트) 시작 화면·머리 그림 한글화: {경로: 바이트}(원본 크기 이하)"""
import io,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
D='fs1/DPWWW/'; FT='../NanumSquareNeo-%s.ttf'; SE='../SeoulHangangEB.ttf'
def jpg(im,n):
    lim=len(open(D+n,'rb').read())
    for q in range(95,30,-3):
        b=io.BytesIO(); im.save(b,'JPEG',quality=q,subsampling=2)
        if b.tell()<=lim: return b.getvalue()
    raise RuntimeError(n)
def text(im,xy,t,f,fill,sh=None,sp=0,k=4):
    W,H=im.size; A=Image.new('L',(W*k,H*k)); d=ImageDraw.Draw(A); x,y=xy; x*=k
    for c in t: d.text((x,y*k),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+sp*k
    a=A.resize((W,H),Image.BOX); o=im.convert('RGB')
    if sh: s=Image.new('L',(W,H)); s.paste(a,sh); s=s.filter(ImageFilter.GaussianBlur(.7)); o.paste((0,0,0),(0,0),s)
    o.paste(fill,(0,0),a); return o
def make():
    import glob; R={}; f=glob.glob('../SeoulHangang*'); se=[x for x in f if 'EB' in x][0]
    B={'BBS':'정보 교환 게시판','FAQ':'자주 묻는 질문','GAL':'그래픽 갤러리','INT':'스페셜 인터뷰','KOU':'공략 지령서','LIN':'링크','QUI':'지온의 계보 퀴즈','SEN':'건담 센류'}
    S=np.stack([np.asarray(Image.open(f'{D}LOGO_{k}.JPG').convert('RGB')).astype(int) for k in B]); L=S.sum(-1); 
    # 글자(흰색)·그림자(검정)를 뺀 가운뎃값
    def clean(S,mx):
        c=(S.max(-1)-S.min(-1)).astype(float); c[S.sum(-1)>mx]=-1; i=c.argmax(0); g=np.take_along_axis(S,i[None,:,:,None],0)[0]; return g
    bg=np.median(S,0); lin=S[5]; bg[:,113:330]=lin[:,113:330]; g=clean(S,430); bg[8:46,14:113]=g[8:46,14:113]; m=np.asarray(Image.fromarray(bg.astype(np.uint8)).filter(ImageFilter.MedianFilter(3))); bg[8:46,14:113]=m[8:46,14:113]
    bg=Image.fromarray(bg.astype(np.uint8)); F=ImageFont.truetype(se,24*4)
    for k,t in B.items(): R[f'LOGO_{k}.JPG']=jpg(text(bg,(18,37),t,F,(255,255,255),(2,2),3),f'LOGO_{k}.JPG')
    b=['공략 지령서','지온의 계보 퀴즈','그래픽 갤러리','자주 묻는 질문','정보 교환 게시판','링크']; F=ImageFont.truetype(se,20*4)
    S=np.stack([np.asarray(Image.open(f'{D}TOPBOT{i}.JPG').convert('RGB')).astype(float) for i in range(1,7)]); lk=S[5].copy(); q=np.sort(S,0)[2:4].mean(0); ln=np.asarray(Image.fromarray(lk[:,70:71].astype(np.uint8)),float); q[3:25,4:70]=np.median(lk[3:25,70:110],1)[:,None]
    for i,t in enumerate(b):
        z=S[i].copy(); w=min(188,int(sum(F.getlength(c) for c in t)/4+40)); src=q.copy(); src[:,70:]=lk[:,70:]
        ow=[118,195,205,135,150,65][i]; e=max(ow,10); z[3:25,4:e]=src[3:25,4:e]; R[f'TOPBOT{i+1}.JPG']=jpg(text(Image.fromarray(z.clip(0,255).astype(np.uint8)),(8,21),t,F,(255,255,255),(2,1),0),f'TOPBOT{i+1}.JPG')
    g=Image.open(D+'WINDOW.GIF'); P=np.array(g.getpalette()[:768]).reshape(-1,3); I=np.asarray(g).copy(); A=P[I].astype(np.uint8)
    A[13:100,10:270]=A[9:10,10:270]; bar=A[119:121,8:272].mean(0); r=A[118:140,10:272]; u=r[np.abs(r.astype(int)-r.astype(int).mean(-1,keepdims=True)).max(-1)<6]; r[:]=np.median(u,0)
    im=Image.fromarray(A); F=ImageFont.truetype(FT%'cBd',17*4)
    for i,t in enumerate(('인터넷에 접속해','『기동전사 건담 기렌의 야망','지온의 계보』 홈페이지를','볼 수 있습니다.')): im=text(im,(13,29+i*22),t,F,(0,0,0))
    im=text(im,(12,134),'L/R 트리거로 메뉴가 나옵니다.',F,(0,200,0)); X=np.asarray(im).astype(int); tr=g.info['transparency']; Q=P.copy(); Q[tr]=9999
    N=((X[:,:,None]-Q[None,None])**2).sum(-1).argmin(-1).astype(np.uint8); N=np.where((X==P[I]).all(-1),I,N); o=Image.fromarray(N,'P'); o.putpalette(g.getpalette()); b=io.BytesIO(); o.save(b,'GIF',transparency=tr); R['WINDOW.GIF']=b.getvalue()
    for k,v in R.items(): n=len(open(D+k,'rb').read()); assert len(v)<=(n+2047)//2048*2048,(k,len(v),n)
    return {'DPWWW/'+k:v for k,v in R.items()}
if __name__=='__main__':
    R=make(); G=Image.new('RGB',(1110,560),(80,80,80))
    for i,(k,v) in enumerate(R.items()):
        im=Image.open(io.BytesIO(v)).convert('RGB'); print(k,len(v)); 
        G.paste(im,(i%2*555,i//2*62) if i<8 else ((i-8)%4*245,252+(i-8)//4*32) if i<14 else (0,330))
    G.save('cap/w.png')
