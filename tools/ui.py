"""UI 조각: 바탕을 되살리고 한글 비트맵(갈무리)으로 다시 그림 -> {hash:TX}"""
import pickle,re,os,numpy as np; from PIL import Image,ImageDraw,ImageFont; import functools; import ko
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts')
@functools.lru_cache(None)
def gf(n): return ImageFont.truetype(f'{FD}/Galmuri{n}.ttf',{7:8,9:10,11:12,14:15}[n])
def adv(c,n): return 3 if c==' ' else max(2,round(gf(n).getlength(c)))
def bit(t,n):
    """비트맵 한 줄(잉크 상자로 자름)"""
    W=sum(adv(c,n) for c in t); im=Image.new('1',(W+8,24)); d=ImageDraw.Draw(im); d.fontmode='1'; x=2
    for c in t:
        if c!=' ': d.text((x,18),c,font=gf(n),fill=1,anchor='ls')
        x+=adv(c,n)
    a=np.asarray(im).astype(bool); return a
def crop(a):
    y=np.where(a.any(1))[0]; x=np.where(a.any(0))[0]; return a[y[0]:y[-1]+1,x[0]:x[-1]+1]
def hbit(t,n):
    """세로는 한글 기준 상자(글자마다 높낮이가 흔들리지 않게)"""
    a=bit(t,n); r=np.where(bit('가힣분를',n).any(1))[0]; x=np.where(a.any(0))[0]; return a[r[0]:r[-1]+1,x[0]:x[-1]+1]
def restore(A,b):
    """행 두 줄(짝/홀)의 매끄러운 바탕을 골라 상자를 채움"""
    x0,y0,x1,y1=b; H=A.shape[0]; S=A[:,x0:x1].astype(int); out=A.copy(); best={}
    tv=np.abs(np.diff(S,axis=1)).sum(1); y=[i for i in range(max(0,y0-2),min(H,y1+2))]
    md=np.median(S[y0:y1],1); mm=np.median(S[y0:y1]); y=[i for i in y if abs(np.median(S[i])-mm)<=2.5] or y
    for p in(0,1):
        c=[i for i in y if i%2==p and y0<=i<y1] or [i for i in y if i%2==p] or y
        best[p]=min(c,key=lambda i:(tv[i],abs(i-(y0+y1)/2)))
    lim=min(tv[best[0]],tv[best[1]])*2+8
    for p in(0,1):
        if tv[best[p]]>lim: best[p]=best[1-p]
    for i in range(y0,y1): out[i,x0:x1]=A[best[i%2],x0:x1]
    return out,min(tv[best[0]],tv[best[1]])
def smooth(A,b):
    """깨끗한 행이 없는 바탕: 열마다 중간 밝기대의 최빈값을 폭 넓게 모아 매끈하게"""
    x0,y0,x1,y1=b; out=A.copy(); S=A[y0:y1,x0:x1]; W=S.shape[1]; g=[]
    for i in range(W):
        v=S[:,max(0,i-3):i+4].ravel(); v=v[(v>=6)&(v<=12)]; g.append(np.bincount(v).argmax() if len(v) else 10)
    g=np.array([int(np.median(g[max(0,i-4):i+5])) for i in range(W)]); g=np.maximum.accumulate(g[::-1])[::-1] if g[0]>=g[-1] else np.maximum.accumulate(g)
    out[y0:y1,x0:x1]=g; return out
def stamp(A,m,x,y,fg,sh,clip):
    h,w=m.shape; x0,y0,x1,y1=clip
    for (dx,dy),c in (((1,1),sh),((0,0),fg)):
        if c is None: continue
        for j,i in zip(*np.where(m)):
            Y,X=y+j+dy,x+i+dx
            if y0<=Y<y1 and x0<=X<x1: A[Y,X]=c
def label(A,t,b,fg,sh,al,log,key,ref,mx=11):
    """ref=원래 글자 잉크 상자(그림자 포함)"""
    x0,y0,x1,y1=b; H=y1-y0; W=x1-x0
    for n in [k for k in (11,9,7) if k<=mx]:
        m=hbit(t,n); h=m.shape[0]+1; w=m.shape[1]+1
        if h<=H and w<=W: break
    else: log.append(f'{key} 넘침 {t} {w}>{W} {h}>{H}')
    if ref is None: ref=b
    cy=(ref[1]+ref[3])/2; y=int(round(cy-h/2)); y=min(max(y,y0),max(y0,y1-h))
    x=ref[0] if al=='l' else ref[2]-w if al=='r' else int(round((ref[0]+ref[2])/2-w/2)); x=min(max(x,x0),max(x0,x1-w)); q=OFF.get((key,t),(0,0)); x+=q[0]; y+=q[1]
    stamp(A,m,x,y,fg,sh,b); return n
def ink(A,B,b):
    x0,y0,x1,y1=b; D=(np.abs(A.astype(int)-B)[y0:y1,x0:x1]>1); y=np.where(D.any(1))[0]; x=np.where(D.any(0))[0]
    return (x0+x[0],y0+y[0],x0+x[-1]+1,y0+y[-1]+1) if len(x) else None
def spec():
    st=None; L=[]
    for l in open('trans/ui.txt',encoding='utf8').read().split('\n'):
        if not l: continue
        if l[0]=='#': st=l[1]; continue
        m=re.match(r'(2:)?([\d.]+/\d+)(?:@(\d+),(\d+),(\d+),(\d+))?(?:\*(\d+))?(?:\^(\d+))? (.+)$',l); L.append((st,(int(m[1][0]) if m[1] else 1),m[2],tuple(map(int,m.group(3,4,5,6))) if m[3] else None,m[7],m[9],int(m[8] or 11)))
    return L
def index():
    R=pickle.load(open('t1/im.pkl','rb')); I={}
    for k,(a,p,l) in R.items():
        for d,f,q in l: I[d,f'{f}{q}']=k
    return R,I
FW={}
def frag(key,t,r,out):
    """특별 플랜 이름 조각: 갈무리9, 위쪽 맞춤. 넘치면 폭을 늘림(배치는 exe 표에서 조정)"""
    a,p,_=r; m=hbit(t,9); h,w=m.shape; W=max(a.shape[1],(w+4)//4*4); A=np.zeros((max(a.shape[0],h),W),np.uint8); A[:h,:w][m]=1; FW[int(key[4:])]=w; out[p[0][0]]=ko.tx(A)
def sysmsg():
    D={};k=None
    for l in open('trans/sys.txt',encoding='utf8').read().split('\n'):
        if l[:1]=='@': k=l[1:]; D[k]=[]
        elif k: D[k].append(l)
    return {k:'\n'.join(v).rstrip('\n').split('\n') for k,v in D.items()}
def msg(A,L,key,log):
    f=int(key.split(':')[-1].split('.')[0]); H,W=A.shape; A=A.copy(); s,pitch=(14,18) if key=='1752.1/0' else (12,14)
    bg=int(np.bincount(A.ravel()).argmax()); x0,y0,x1,y1=0,0,W,H
    if key=='1752.10/3': y1=46
    if key=='1752.10/6': y1=61
    if f==1837:
        bg=int(np.bincount(A[H//2-6:H//2+8,7:W-14].ravel()).argmax()); q=max(range(4,9),key=lambda i:(A[:,i]==bg).sum()); c=A[:,q]==bg; y=[i for i in range(12,H) if c[i:i+8].all()]; y0=y[0]; y1=next(i for i in range(y0,H) if not c[i])
        r=A[(y0+y1)//2]; x0=8; x1=W-1
        if key=='1837.1/0': A[y0:y1,W-45:W-8]=bg
        while not (A[y0:y1,x1-1]==bg).all() or not (A[y0:y1,x1-3:x1]==bg).all(): x1-=1
        x0=next(i for i in range(4,20) if (A[y0:y1,i]==bg).all())
        if key=='1837.25/0': y1=68
        if key=='1837.4/0': y1=min(y1,H-12)
    if L[0][0] in 'ⒶⒷⓎ':
        c=(A!=bg).any(0); i=int(np.where(c)[0][0]); i+=int(np.where(~c[i:])[0][0]); x0=i+1; L=[L[0][1:].strip()]
    S=A[y0:y1,x0:x1]; lo=int(S.min()) if bg else 1; ys=np.where((S!=bg).any(1))[0]; xs=np.where((S!=bg).any(0))[0]; w=max(ko.width(t,'cBd',s) for t in L); X1=x1-x0
    if w>X1-1: log.append(f'{key} 폭 {w}>{X1-1} {max(L,key=len)}')
    n=len(L); of=[0]
    for t in L[1:]: of.append(of[-1]+(pitch if t else pitch//2))
    h=of[-1]+s; cy=(ys[0]+ys[-1]+1)/2; y=int(round(cy-h/2)); y=max(0,min(y,y1-y0-h)); x=min(int(xs[0]),X1-1-w); x=max(x,0)
    if h>y1-y0: log.append(f'{key} 높이 {h}>{y1-y0}')
    S[:]=bg
    for i,t in enumerate(L):
        if not t: continue
        c=ko.cov(t,'cBd',s,H=s+5,base=s); Y=y+of[i]
        for j in range(c.shape[0]):
            if 0<=Y+j<S.shape[0]:
                r=S[Y+j,x:x+c.shape[1]]; q=c[j,:len(r)]/255.
                if bg==0: r[:]=np.where(q>.06,np.clip(np.round(15-14*q),1,15),r)   # 검은 바탕(투명): 밝기 1이 가장 밝음
                else: r[:]=np.where(q>.06,np.round(bg-(bg-lo)*q),r)
    return A
OFF={('284/4','부대 수'):(0,-1),('284/4','사관 수'):(0,1),('364.3/2','지휘 범위 표시'):(-6,0)}
DBG=[]
STY={'b':(6,15),'t':(1,14),'g':(1,14),'d':(14,1)}
def make(log=None):
    lg=[] if log is None else log; R,I=index(); C={}; out={}; O={}
    SP=spec(); GB={}
    for st,d,key,*_ in SP:
        if st=='b' and (d,key) in I: x=R[I[d,key]][0]; GB.setdefault(x.shape,[]).append(x)
    for sh,v in GB.items():
        Z=np.stack(v).astype(int); H,W=sh
        def md(V): V=V[(V!=6)&(V!=15)]; return np.bincount(V).argmax() if len(V) else 0
        B=np.array([[md(Z[:,j,i]) for i in range(W)] for j in range(H)])
        for i in range(2,W-2):
            for p in(0,1): r=[j for j in range(2,H-2) if j%2==p]; B[r,i]=np.bincount(B[r,i]).argmax()
        for i in range(4,W-4):
            if B[4:H-4,i].min()<=5: B[2:H-2,i]=B[2:H-2,i-1]
        GB[sh]=B.astype(np.uint8)
    for st,d,key,b,fg,t,mx in SP:
        k=I.get((d,key))
        if k is None: lg.append('없음 '+key); continue
        a=R[k][0]; H,W=a.shape
        if key.startswith('278/') and key!='278/0': frag(key,t,R[k],out); continue
        if k not in C: C[k]=a.copy()
        A=C[k]; f,s=STY[st]; f=int(fg) if fg else f; al='l' if key.startswith('278/') and key!='278/0' else 'c'
        if st=='b': b=b or (2,2,W-2,H-2)
        b=b or (0,0,W,H)
        if st=='t':
            B=A.copy(); B[b[1]:b[3],b[0]:b[2]]=0; s=None if key in('1752.1/1',) or key.startswith('278/') else s
            v=a[a>0]; 
            if not key.startswith('278/') and key not in('1752.1/1',):      # 원래 글자가 쓰던 색 번호를 그대로
                h=np.bincount(v,minlength=16)/max(1,len(v)); F0=next((i for i in range(1,12) if h[i]>=.1),f); f=int(h[1:12].argmax())+1; F0!=f and DBG.append((key,t,F0,f,(h*100).astype(int).tolist())); g=int(h[12:].argmax())+12; s=g if h[g]>=.08 else None
        else:
            B,tv=restore(A,b) if st!='b' else (GB[a.shape].copy(),0)
            if tv>26 and st!='b': B=smooth(A,b); 
            if key.startswith('275.2/') and 57<=int(key[6:])<=65: B[:]=np.where(True,15,0); f,s=7,None; al='l'
            if key.startswith('275.1/') and 85<=int(key.split('@')[0][6:])<=90: f,s=4,14
            if key.startswith('275.1/82'): f,s=4,14; B[2:13,6:60]=np.bincount(a[3:12,50:80].ravel()).argmax()
        if key.startswith('4230.0/1'): s=None; B[1:12,23:72]=4
        r=ink(a,B,b); label(B,t,b,f,s,al,lg,key,r,mx); C[k]=B; O[k]=(key,a)
    M=sysmsg()
    for key,L in M.items():
        d=int(key[0]) if key[1]==':' else 1; k=I.get((d,key.split(':')[-1]))
        if k is None: lg.append('없음 '+key); continue
        a=R[k][0]; C[k]=msg(a,L,key,lg); O[k]=(key,a)
    import win
    for k,A in C.items(): win.split_parts(A,R[k][1],out)
    make.C=C; make.O=O; make.R=R
    if log is None and lg: print('\n'.join(lg))
    return out
if __name__=='__main__':
    import sys; sys.path.insert(0,'t1'); lg=[]; make(lg); print('\n'.join(lg)); from s6 import big
    Z=lambda c:[x for k,A in make.C.items() if c(make.O[k][0]) for x in ((make.O[k][0],make.O[k][1]),('',A))]
    big(Z(lambda k:'.0/' in k and k[:3] in('275','276','277') or k.startswith('275.4')),'A')
    big(Z(lambda k:k.startswith(('275.1','275.2','275.3','277.2'))),'B')
    big(Z(lambda k:k.startswith(('274','278','28','364','1187','4230','1752.1/'))),'C')
    big([(make.O[k][0],A) for k,A in make.C.items() if k and make.O[k][0].startswith(('12.','1752.10','2:'))],'D',W=1420,H=1500)
    big([(make.O[k][0],A) for k,A in make.C.items() if make.O[k][0].startswith('1837')],'E',W=1420,H=1200)
