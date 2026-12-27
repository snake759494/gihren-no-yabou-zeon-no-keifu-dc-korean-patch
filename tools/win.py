"""도움말·계획 창(1753~1903): 본문을 지우고 한글로 다시 그림"""
import pickle,re,os,numpy as np; import ko
def split_parts(A,P,out,ox=0,oy=0):
    """합성 그림을 원래 조각으로 잘라 등록"""
    for h,x,y,w,hh in P: out[h]=ko.tx(A[oy+y:oy+y+hh,ox+x:ox+x+w])
def load(fn='trans/win.txt'):
    D={};k=None
    for l in open(fn,encoding='utf8').read().split('\n'):
        m=re.match(r'@(\d+) (.*)',l)
        if m: k=int(m[1]); D[k]=[m[2],[]]
        elif k: D[k][1].append(l)
    return {k:(t,'\n'.join(b).strip('\n')) for k,(t,b) in D.items()}
def runs(v,g=1):
    y=np.where(v)[0]; R=[]
    for i in y:
        if R and i-R[-1][1]<=g: R[-1][1]=i
        else: R.append([i,i])
    return R
def put(A,t,x,y,bg,w='cBd',s=12,lo=1):
    """(x,y)=글자 12줄 상자의 왼쪽 위"""
    c=ko.cov(t,w,s,H=16,base=12); h,W=c.shape; v=np.round(bg-(bg-lo)*(c/255.)).astype(np.uint8); m=c>14
    Y=y-1; R=A[Y:Y+h,x:x+W]; v=v[:R.shape[0],:R.shape[1]]; m=m[:R.shape[0],:R.shape[1]]; R[m]=v[m]
def draw(A,title,body,log):
    A=A.copy(); H,W=A.shape; bg=12
    c=A[:,150:210]; con=(c==c[:,:1]).all(1); z=[y for y in range(14,60) if con[y] and c[y,0]<9 and (A[y-1,46:52]>=11).all()]
    top=z[0]; bg=int(np.bincount(A[top+4:top+30,11:16].ravel()).argmax())   # 제목 상자 아래 밝은 줄
    A[top-14:top,45:228]=np.where(A[top-14:top,45:228]>bg,A[top-14:top,45:228],bg); put(A,title,int(round(136.5-ko.width(title,'cBd',12)/2)),top-14,bg,lo=int(A[top,150]))
    b0=top+4; b1=H-14; B=A[b0:b1,10:264]; box=(B==bg+1).mean(1)>.5; yy=np.where(box)[0]
    if len(yy): box[yy[0]:yy[-1]+1]=True
    lo=int(B.min()); ink=((B<lo+8)).any(1)
    yb=np.where(box)[0]; nb=[l[2:] for l in body.split('\n') if l.startswith('* ')]; tx='\n'.join(l for l in body.split('\n') if not l.startswith('* '))
    m=~box; T=[r for r in runs(ink&m,2) if r[1]-r[0]>4]; L=[]
    for r in T:
        n=max(1,round((r[1]-r[0]+3)/14)); L+=[r[0]+14*i for i in range(n)]
    base=L[0]; G=[[L[0]]]
    for y in L[1:]:
        if y-G[-1][-1]>16.5: G.append([y])
        else: G[-1].append(y)
    S=tx.strip('\n').split('\n\n')
    if len(S)!=len(G): log.append(f'{title}: 문단 {len(S)}≠{len(G)} {G}')
    A[b0:b1][:,10:264][m]=bg
    for s,g in zip(S,G):
        l=ko.wrap(s,248,'cBd',12); 
        if len(l)>len(g): log.append(f'{title}: 넘침 {len(l)}>{len(g)} {l[-1]}')
        for i,t in enumerate(l): put(A,t,13,b0+g[0]+14*i,bg,lo=lo)
    if nb:
        X=A[b0+yb[0]:b0+yb[-1]+1,10:264]; k=np.where((B[yb[0]]==bg+1))[0]; X[:,k[0]:k[-1]+1]=bg+1; n=round((len(yb)-3)/14); l=[]
        for t in nb:
            z=ko.wrap('· '+t,244,'cBd',12); l+=z
        if len(l)>n: log.append(f'{title}: 상자 넘침 {len(l)}>{n}')
        o=(len(yb)-14*len(l)+2)//2
        for i,t in enumerate(l): put(A,t,15,b0+yb[0]+o+14*i,bg+1,lo=lo)
    return A
def make(log=None):
    log=[] if log is None else log; out={}; W=pickle.load(open('t1/win.pkl','rb')); D=load(); S={}
    for f,(t,b) in D.items():
        q=sorted(x for x in W if x[0]==f); I=[W[x] for x in q]; h=max(i[1].shape[0] for i in I); A=np.hstack([np.pad(i[1],((0,h-i[1].shape[0]),(0,0))) for i in I])
        N=draw(A,t,b,log); S[f]=(A,N); x=0
        for i in I: split_parts(N,i[2],out,x); x+=i[1].shape[1]
    make.S=S
    if __name__!='__main__' and log: print('\n'.join(log))
    return out
if __name__=='__main__':
    log=[]; make(log); print('\n'.join(log)); from PIL import Image
    V=np.array([0]+[255-17*i for i in range(15)],np.uint8); F=[1756,1759,1761,1771,1782,1796,1797,1805,1814,1818,1833,1838,1843,1850,1858,1869,1884,1901]
    O=Image.new('L',(6*280,900),60)
    for i,f in enumerate(F):
        A,N=make.S[f]; O.paste(Image.fromarray(V[N]),(i%6*280,i//6*300))
        if i<6: O.paste(Image.fromarray(V[A[:120]]),(i%6*280,175))
    O.save('cap/win.png')
