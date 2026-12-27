"""동영상 자막 합성: 자막이 걸린 GOP만 다시 부호화해 원래 그림 자리에 그대로 끼움(음성·PTS·나머지 그림은 원본).
 python tools/build_mov.py [G04 …]  → mov/ko/<해시>.sfd"""
import sys,os,subprocess,json,re,numpy as np; sys.path.insert(0,'tools'); import sfd
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
FF=os.path.abspath('tools/ffmpeg.exe'); FT='../NanumSquareNeo-dEb.ttf'
def subs():
    S={}
    for l in open('trans/sub.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if l[0]=='@': k=l[1:].strip(); S[k]=[]
        else: a,b,t=l.split(' ',2); S[k].append((float(a),float(b),t.split('|')))
    return S
def layer(L,W,H,size=20,ol=2.6,lh=26,bot=16):
    """(알파 글자, 알파 테두리): 4배로 그려 줄임. 아래 가운데"""
    k=4; im=Image.new('L',(W*k,H*k)); o=Image.new('L',(W*k,H*k)); d=ImageDraw.Draw(im); e=ImageDraw.Draw(o); z=size
    while max(ImageFont.truetype(FT,z).getlength(t) for t in L)>W-24: z-=1
    f=ImageFont.truetype(FT,z*k)
    for i,t in enumerate(L):
        y=(H-bot-(len(L)-1-i)*lh)*k; d.text((W*k//2,y),t,font=f,fill=255,anchor='ms'); e.text((W*k//2,y),t,font=f,fill=255,anchor='ms',stroke_width=int(ol*k))
    s=lambda x:np.asarray(x.resize((W,H),Image.BOX),np.float32)/255
    return s(im),s(o),z
def dec(h,W,H):
    b=subprocess.run([FF,'-v','error','-i',f'mov/{h}.m1v','-threads','2','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True,check=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,W*H*3//2).copy()
QS=(2,3,4,5,6,8,10,13,17,22,31)
def enc(X,q,W,H,gop):
    r=subprocess.run([FF,'-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-r','24','-i','-','-threads','1','-c:v','mpeg1video','-qscale:v',str(q),'-g',str(gop),'-sc_threshold','1000000000','-bf','2','-b_strategy','0','-mbd','rd','-trellis','1','-f','mpeg1video','-'],input=X.tobytes(),capture_output=True)
    if r.returncode or r.stderr: raise RuntimeError(r.stderr.decode()[-500:])
    return r.stdout
def hdr(e,P,i):
    """그림 i의 (앞머리, 그림) 자르기: 그림 시작 부호 위치"""
    return e.index(b'\0\0\1\0',P[i][0])
def one(a):
    n,h,S=a; b=open(f'mov/{h}.sfd','rb').read(); e=sfd.es(b); P=sfd.pics(e); D=sfd.disp(P); N=len(P); W=(e[4]<<4)|(e[5]>>4); H=((e[5]&15)<<8)|e[6]; fps={2:24,3:25,4:30000/1001,5:30}[e[7]&15]
    end=e.rfind(b'\0\0\1\xb7'); end=end if end>P[-1][0] else len(e)
    st=[p[0] for p in P]+[end]; g=[i for i in range(N) if e[st[i]+3] in(0xb3,0xb8)]+[N]
    X=dec(h,W,H); assert len(X)==N,(len(X),N); used=np.zeros(N,bool); info=[]
    for s,t,L in S:
        al,o,z=layer(L,W,H); info.append(z); Y0,Y1=np.where(o.any(1))[0][[0,-1]]; a0,a1=round(s*fps),min(N,round(t*fps)); o2=lambda x:x.reshape(H//2,2,W//2,2).mean((1,3))
        for f in range(max(0,a0),a1):
            y=X[f,:W*H].reshape(H,W).astype(np.float32); y=y*(1-o)+16*o; y=y*(1-al)+232*al; X[f,:W*H]=np.clip(y+.5,0,255).reshape(-1)
            for c in(0,1):
                v=X[f,W*H+c*(W*H//4):W*H+(c+1)*(W*H//4)]; u=v.reshape(H//2,W//2).astype(np.float32); m=o2(o); v[:]=(u*(1-m)+128*m+.5).reshape(-1)
            used[f]=1
    # 이어진 부호화 구간(닫힌 GOP로 시작)마다
    T=[p[1] for p in P]; seg=[i for i in g[:-1] if T[i]==1 and (i+1>=N or T[i+1]==2)]+[N]; assert seg[0]==0
    out={}; worst=wl=mism=0; ST=list(st)
    for s0,s1 in zip(seg,seg[1:]):
        need=[k for k in range(len(g)-1) if s0<=g[k]<s1 and any(used[D[i]] for i in range(g[k],g[k+1]))]
        if not need: continue
        gop=max([g[k+1]-g[k] for k in range(len(g)-1) if s0<=g[k]<s1])
        # 자막 GOP가 이어진 덩어리만 부호화: 앞 GOP부터 시작하면 표시 순서가 맞음
        runs=[]
        for k in need:
            if runs and k-runs[-1][1]<=1: runs[-1][1]=k
            else: runs.append([k,k])
        for k0,k1 in runs:
            q0=k0 if g[k0]==s0 else k0-1; i0,i1=g[q0],g[k1+1]
            i1x=i1 if i1>=s1 else min(s1,i1)
            # 표시 순서로 i0의 I 그림부터. 앞 GOP의 앞쪽 B(열린 GOP)는 빼고 부호화
            ds=sorted(D[i] for i in range(i0,i1)); lead=[i for i in range(i0,i1) if D[i]<D[i0]]; ds=[d for d in ds if d>=D[i0]]
            idx=[i for i in range(i0,i1) if D[i]>=D[i0]]; F=X[ds]; pat=[T[i] for i in idx]; C={}
            def E(q):
                if q not in C:
                    z=enc(F,q,W,H,gop); p=sfd.pics(z)
                    if [x[1] for x in p]!=pat: raise RuntimeError(f'{n} 그림 종류가 다름')
                    C[q]=(z,[x[0] for x in p]+[len(z)-(4 if z[-4:]==b"\0\0\1\xb7" else 0)])
                return C[q]
            for k in range(k0,k1+1):
                js=[j for j,i in enumerate(idx) if g[k]<=i<g[k+1]]
                for q in QS:
                    z,zs=E(q); pos=hdr(e,P,g[k]); lag=0; put=[]
                    for j in js:
                        i=idx[j]; a=hdr(e,P,i); y=z.index(b'\0\0\1\0',zs[j]); pos=max(pos,a); lag=max(lag,pos-a); put.append((pos,i,j,y,zs[j+1])); pos+=zs[j+1]-y
                    if pos<=st[g[k+1]] and lag<=30000: break
                else: raise RuntimeError(f'{n} 크기 초과 {pos-st[g[k+1]]}')
                worst=max(worst,q); wl=max(wl,lag); d0=bytearray(st[g[k+1]]-hdr(e,P,g[k])); o0=hdr(e,P,g[k])
                for pos,i,j,y,ye in put:
                    a=hdr(e,P,i); d=bytearray(z[y:ye]); w0=(e[a+4]<<2)|(e[a+5]>>6)
                    if ((d[4]<<2)|(d[5]>>6))!=w0: mism+=1; d[4]=w0>>2; d[5]=(d[5]&63)|(w0&3)<<6
                    d[5]=(d[5]&0xf8)|(e[a+5]&7); d[6]=e[a+6]; d[7]=(e[a+7]&0xf8)|(d[7]&7); d0[pos-o0:pos-o0+len(d)]=d; ST[i]=pos if i!=g[k] else st[i]
                out[o0]=bytes(d0)
    r=bytearray(e)
    for a,d in out.items(): r[a:a+len(d)]=d
    # 묶음에 나눠 담고, 그림 시작이 밀린 묶음은 PTS를 고침
    V=[p for p in sfd.packs(b) if p[2]==0xe0]; o=bytearray(b); pos=0; PT={}; DT={}; own={}; i=0
    import bisect
    for x,p in enumerate(V):
        l=p[1]-p[3]
        if p[5] is not None:
            i=bisect.bisect_left(st,pos)
            if i<N and st[i]<pos+l: PT[i]=p[5]; DT[i]=p[6] if p[6] is not None else p[5]
        pos+=l
    pos=0; fix=0; enc5=lambda v,m:bytes([m<<4|(v>>30&7)<<1|1,v>>22&255,(v>>15&127)<<1|1,v>>7&255,(v&127)<<1|1])
    for p in V:
        l=p[1]-p[3]; o[p[3]:p[1]]=r[pos:pos+l]
        if p[4] is not None:
            i0=bisect.bisect_left(st,pos); i=bisect.bisect_left(ST,pos)
            if i<N and ST[i]<pos+l and i!=i0 and i in PT:
                o[p[4]:p[4]+5]=enc5(PT[i],3 if p[6] is not None else 2); fix+=1
                if p[6] is not None: o[p[4]+5:p[4]+10]=enc5(DT[i],1)
        pos+=l
    os.makedirs('mov/ko',exist_ok=True); open(f'mov/ko/{h}.sfd','wb').write(o); open(f'mov/ko/{h}.m1v','wb').write(r)
    # 확인: 다시 풀어 목표 그림과 비교
    v=subprocess.run([FF,'-v','warning','-i',f'mov/ko/{h}.m1v','-threads','2','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True); Z=np.frombuffer(v.stdout,np.uint8).reshape(-1,W*H*3//2)
    er=np.abs(Z[:,:W*H:5].astype(np.int16)-X[:,:W*H:5]).mean(1) if len(Z)==N else np.array([99]); return n,h,f'그림 {N} 바뀐 GOP {len(out)} 최대양자화 {worst} 지연 {wl} PTS수정 {fix} 시간번호수정 {mism} 오차 평균 {er.mean():.2f} 최대 {er.max():.2f} 글자크기 {min(info)}',v.stderr.decode()[-300:]
if __name__=='__main__':
    M={}
    for d,n,h,s in json.load(open('mov/map.json')): M.setdefault(n[:-4],h)
    S=subs(); J=[(n,M[n],S[n]) for n in (sys.argv[1:] or S)]
    with ProcessPoolExecutor(min(4,len(J))) as p:
        for r in p.map(one,J): print(*r,flush=True)
