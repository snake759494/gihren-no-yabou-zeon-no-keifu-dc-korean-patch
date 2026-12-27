"""타이틀 로고 바로 아래 작은 한글 제목(원본 로고는 그대로)"""
import struct,sys,numpy as np; sys.path.insert(0,'tools'); import img
from PIL import Image,ImageDraw,ImageFont
S='기동전사 건담  기렌의 야망  지온의 계보'
def make(F,n):
    b=bytes(F[n]); T=[b[s:e] for s,e in img.mrg(b)]; m,t,p=T[9],T[6],T[3]; W,H=struct.unpack_from('<HH',m,8); w,h=struct.unpack_from('<HH',t,8); assert (W,H,w,h)==(19,6,128,224)
    c=np.frombuffer(p,'<u2',256,12); L=((c&31)+(c>>5&31)*2+(c>>10&31))*2.0; sat=np.abs((c&31).astype(int)-(c>>10&31)); L[(sat>3)]=-99; L[0]=-999; near=np.array([int(np.abs(L-v).argmin()) for v in range(256)],np.uint8); print('밝기',near[[0,8,60,128,200,240]],[hex(c[i]) for i in near[[0,8,60,128,200,240]]])
    k=8; f=ImageFont.truetype('../NanumSquareNeo-dEb.ttf',11*k); A=Image.new('L',(W*16*k,16*k)); B=A.copy(); q=dict(anchor='ms',font=f,fill=255); x=157*k; y=int(9.5*k)
    ImageDraw.Draw(A).text((x,y),S,**q); ImageDraw.Draw(B).text((x,y),S,stroke_width=int(1.2*k),**q); r=lambda i:np.asarray(i.resize((W*16,16),Image.BOX),float)/255; a,o=r(A),r(B)
    v=a*225+8; I=near[np.clip(v,0,255).astype(int)]; I=np.where(o>.35,I,0); assert not I[:,0].any()
    M=list(np.frombuffer(m,'<u2',W*H,12)); X=np.frombuffer(t,np.uint8,w*h,12).reshape(h,w); fr=[i for i in range(8*h//16) if i not in M]; new=[]; row=[]
    for i in range(W):
        z=I[:,i*16:i*16+16]; row.append(None if z.any() else 0); 
        if z.any(): new.append(z)
    nh=h+-(-max(0,len(new)-len(fr))//8)*16; X=np.vstack([X,np.zeros((nh-h,w),np.uint8)]).copy(); fr=[i for i in range(8*nh//16) if i not in M]; it=iter(new)
    for j,z in enumerate(row):
        if z is None: u=fr.pop(0); X[u//8*16:u//8*16+16,u%8*16:u%8*16+16]=next(it); row[j]=u
    print('빈 타일 사용',len(new),'높이',h,nh)
    m2=m[:8]+struct.pack('<HH',W,H+1)+np.array(M+row,'<u2').tobytes()+m[12+W*H*2:]; m2=m2[:4]+struct.pack('<I',struct.unpack_from('<I',m,4)[0]+len(m2)-len(m))+m2[8:]
    t2=t[:4]+struct.pack('<I',struct.unpack_from('<I',t,4)[0]+(nh-h)*w)+struct.pack('<HH',w,nh)+X.tobytes()+t[12+w*h:]
    return {n:{'.6':t2,'.9':m2}}
if __name__=='__main__':
    import collect
    for d,n in((1,1752),(2,1879)):
        F=collect.load(d); R=make(F,n)[n]; print({k:(len(v),v[:12].hex()) for k,v in R.items()})
        b=bytes(F[n]); T=[b[s:e] for s,e in img.mrg(b)]; print(T[6][:12].hex(),len(T[6]),T[9][:12].hex(),len(T[9]),T[9][-8:].hex())
    m,t=R['.9'],R['.6']; H=7; o=np.zeros((112,304),np.uint8); h=(len(t)-12)//128; X=np.frombuffer(t,np.uint8,h*128,12).reshape(h,128); M=np.frombuffer(m,'<u2',133,12)
    for i,u in enumerate(M): o[i//19*16:i//19*16+16,i%19*16:i%19*16+16]=X[u//8*16:u//8*16+16,u%8*16:u%8*16+16]
    c=np.frombuffer(T[3],'<u2',256,12); Image.fromarray(np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],-1).astype(np.uint8)[o]).resize((912,336)).save('cap/tt.png')
