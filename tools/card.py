"""부제 카드(320x240 MP16+TX) 합성/재작성"""
import sys,struct,numpy as np; import img,ko
C1={4363:('제1부','기렌의 야망','연방 편'),4364:('제2부','지온의 계보','연방 편'),4365:('기렌의 야망 외전','자미토프의 음모','티탄즈(자미토프) 편'),4366:('기렌의 야망 외전','시로코의 야심','티탄즈(시로코) 편'),4367:('기렌의 야망 외전','Z의 고동','에우고 편'),4368:('기렌의 야망 외전','지온의 잔광','델라즈 플리트 편'),4369:('기렌의 야망 외전','화려한 싸움','연방 디스크 특별편')}
C2={4363:('제1부','기렌의 야망','지온 편'),4364:('제2부','지온의 계보','지온 편'),4365:('기렌의 야망 외전','정통 지온','정통 지온 편'),4366:('기렌의 야망 외전','가르마의 영광','신생 지온 편'),4367:('기렌의 야망 외전','역습의 샤아','네오 지온 편'),4368:('기렌의 야망 외전','하만의 조소','액시즈 편'),4369:('기렌의 야망 외전','데긴의 우울','지온 디스크 특별편')}
def art(A0,t):
    """원본의 세 줄 잉크 상자 안에 가운데 맞춤, 위(밝음)->아래(어두움) 그라데이션"""
    import names; A=np.full_like(A0,15); y=(A0<13).any(1); r=np.where(np.diff(np.r_[0,y.astype(int),0]))[0].reshape(-1,2); R=[]
    for a,b in r:
        if R and a-R[-1][1]<2: R[-1][1]=b
        else: R.append([a,b])
    R=[z for z in R if z[1]-z[0]>=5]
    if len(R)!=3: print('카드 줄 수',R)
    for (a,b),s,n in zip((R[0],R[1],R[-1]),t,(0,1,2)):
        H=b-a; o=A0[a:b]; G=[]
        for j in range(H): v=o[j][o[j]<13]; G.append(np.percentile(v,20) if len(v) else np.nan)
        G=np.interp(np.arange(H),[0,H*.3,H-1],[1,1.5,9]); z=int(H*(1.0 if n==1 else .98)); s='～ '+s+' ～' if n==2 else s
        base=int(round(H*.86)); c=names.cover(s.replace('～','~'),'SeoulHangangEB',z,maxw=300,H=64,base=44)
        c=np.pad(c,((0,0),(1,2))); c=np.maximum(c,np.roll(c,1,1)*.8) if n!=1 else np.maximum(c,np.roll(c,1,1)); c=c[44-base:44-base+H]; w=c.shape[1]; x=(320-w)//2
        A[a:b,x:x+w]=np.where(c>.08,np.clip(np.round(15-(15-G[:,None])*np.clip(c*1.1,0,1)),1,15),15)
    return A
def make(F,X,d,out=None):
    import ending
    for f,t in (C1 if d==1 else C2).items():
        T=[F[f][s:e] for s,e in img.mrg(F[f],0)]; A0=ending.comp(T[2],T[1]); A=art(A0,t); m,v,z=ending.pack(A,T[2],T[1]); X[f]={'.1':v,'.2':m}
        if out is not None: out.append((A0,A))
        if z[0]>z[1]: ending.LOG.append(f'카드 {d}:{f} 타일 {z}')
if __name__=='__main__':
    import collect; from PIL import Image; o=[]; make(collect.load(1),{},1,o); make(collect.load(2),{},2,o); S=Image.new('L',(4*324,4*244),90)
    for n,(a,A) in enumerate(o): S.paste(Image.fromarray(np.where(A==0,20,255-16*A.astype(int)).astype(np.uint8)),(n%4*324,n//4*244))
    S.save('cap/card.png')
