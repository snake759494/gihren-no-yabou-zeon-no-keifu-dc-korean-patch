"""스태프롤(디스크2 27~40): 원래 줄·칸 자리에 한글로 다시 그림 -> {파일:{경로:새 조각}}"""
import struct,numpy as np; import img,ko,ending
def segs(a):
    R=[]
    for y in range(0,a.shape[0]-10,20):
        xs=np.nonzero((a[y:y+16]>0).any(0))[0]
        if not len(xs): continue
        S=[[xs[0],xs[0]]]
        for x in xs[1:]:
            if x-S[-1][1]>12: S.append([x,x])
            S[-1][1]=x
        R+=[(y,int(p),int(q),int(S[i+1][0]) if i+1<len(S) else a.shape[1]) for i,(p,q) in enumerate(S)]
    return R
def out(C):
    H,W=C.shape; E=np.zeros_like(C)
    for dy in(-1,0,1):
        for dx in(-1,0,1): q=np.zeros_like(C); q[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=C[max(-dy,0):H+min(-dy,0),max(-dx,0):W+min(-dx,0)]; E=np.maximum(E,q)
    return np.where(C>.08,np.clip(np.round(15-14*C*1.05),1,15),np.where(E>.25,15,0)).astype(np.uint8)
def make(F,of=0):
    """of: 파일 번호 더하기(디스크1은 4322)"""
    from PIL import Image; X={}; make.S=[]
    for l in open('trans/staff.txt',encoding='utf8').read().strip().split('\n'):
        k,t=l.split(' ',1); f,r=map(int,k.split('.')); f+=of; b=bytes(F[f]); s,e=img.mrg(b)[r]; c=b[s:e]; I=img.mrg(c); T=[c[x:y] for x,y in I]; a=ending.comp(T[0],T[1]); S=segs(a); t=t.split('|'); assert len(S)==len(t),k
        C=np.zeros(a.shape)
        for (y,p,q,n),w in zip(S,t):
            g=ko.cov(w,'cBd',15,H=20,base=14)/255.; m=n-p-4 if n<a.shape[1] else n-p-2
            if g.shape[1]>m: g=np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((m,20),Image.BOX))/255.
            x=max(1,(p+q)//2-g.shape[1]//2 if 90<p<110 else p+1); C[y+1:y+18,x:x+g.shape[1]]=np.maximum(C[y+1:y+18,x:x+g.shape[1]],g[:17])
        A=out(C); m,v,z=ending.pack(A,T[0],T[1]); m=m[:-4]+struct.pack('<I',len(v)) if struct.unpack_from('<I',T[0],len(T[0])-4)[0]==len(T[1]) else m
        if z[0]>max(z[1],176): print('  스태프롤 타일 증가',k,z)
        X.setdefault(f,{}).update({f'.{r}.0':m,f'.{r}.1':v}); make.S.append((a,A))
    # 글자 없는 조각: 아래 끝에 남은 다음 줄 윤곽 찌꺼기를 지움
    for f in range(27+of,41+of):
        b=bytes(F[f])
        for r,(s,e) in enumerate(img.mrg(b)):
            if f'.{r}.0' in X.get(f,{}): continue
            c=b[s:e]; T=[c[x:y] for x,y in img.mrg(c)]; a=ending.comp(T[0],T[1])
            if a.any() and not segs(a): m,v,z=ending.pack(np.zeros_like(a),T[0],T[1]); X.setdefault(f,{}).update({f'.{r}.0':m,f'.{r}.1':v})
    return X
if __name__=='__main__':
    import collect; from PIL import Image; X=make(collect.load(2)); S=make.S; G=Image.new('L',(292*6,212*(-(-len(S)//3))))
    for i,(a,A) in enumerate(S):
        for j,z in enumerate((a,A)): G.paste(Image.fromarray(np.where(z==0,60,np.where(z==15,0,255-(z.astype(int)-1)*17)).astype(np.uint8)),((i%3*2+j)*292,i//3*212))
    h=G.height//3; [G.crop((0,h*i,G.width,h*i+h)).save(f'cap/st{i}.png') for i in range(3)]; print(len(S))
