"""대사: 16칸 단위 띠를 이어 붙인 TX(폭 240) + 줄별 칸 수 표"""
import pickle,struct,numpy as np,functools; import ko
MAXC=18
EX={(1,3468):'레빌 장군, 건담 개발 계획은 시작 3호기의 완성으로 종료할 예정이었습니다. 그러나 이 계획에서 얻은 연구 성과가 「시작 4호기」의 설계를 가능하게 했습니다. 이 설계도를 장군께 드리겠습니다. 앞으로도 저희 회사를 잘 부탁드립니다.',(2,3515):'예, 압사라스의 개발을 개시하도록 기니어스 님께 전하겠습니다.'}
def lay(t,h,log=None,key=''):
    """-> (idx 그림, 줄별 칸 수)"""
    cap=h//16*15; L=[l for l in ko.wrap(t,MAXC*16) if l]
    # 마지막 줄이 한 낱말만 남으면 폭을 조금 줄여 고르게
    if len(L)>1 and ko.width(L[-1])<48:
        for W in range(MAXC*16-8,200,-8):
            q=[l for l in ko.wrap(t,W) if l]
            if len(q)!=len(L): break
            if ko.width(q[-1])>=72: L=q; break
    C=[max(1,-(-ko.width(l)//16)) for l in L]; S=np.concatenate([ko.cov(l,W=c*16) for l,c in zip(L,C)],1); n=sum(C); H=max(h,-(-n//15)*16)
    if H>h and log is not None: log.append(f'{key} 높이 {h}->{H}')
    o=np.zeros((H,240),np.uint8)
    for r in range(-(-n//15)): z=S[:,r*240:r*240+240]; o[r*16:r*16+16,:z.shape[1]]=z
    return ko.IDX[o],C
def table(C,old):
    n=old[0]; u=old[(1+n+3)//4*4:][:4]; b=bytes([len(C)])+bytes(C); return b.ljust((len(b)+3)//4*4,b'\0')+u
def make(K,log=None):
    """K 번호->번역. (그림 {hash:TX}, {디스크:{파일:{경로:표}}})"""
    T=pickle.load(open('t1/txt.pkl','rb')); I={r[0]:i for i,r in enumerate(T)}; N={}; X={1:{},2:{}}; M={}
    for d,f,p,h,w,H,c,z,s in pickle.load(open('t1/dl.pkl','rb')):
        if w!=240: continue
        assert z==(1+c[0]+3)//4*4+4,(d,f,c); t=EX.get((d,f)) if h not in I else K.get(I[h])
        if t is None: (log if log is not None else []).append(f'{d}:{f} 번역 없음'); continue
        if h not in M: a,C=lay(t,H,log,f'{d}:{f}'); N[h]=ko.tx(a); M[h]=C
        q,i=p.rsplit('.',1); X[d].setdefault(f,{})[f'{q}.{int(i)+2}']=table(M[h],c)
    make.M=M; return N,X
if __name__=='__main__':
    import build,collections; K=build.trans(); lg=[]; N,X=make(K,lg); print(len(N),len(lg),lg[:20]); print(collections.Counter(len(c) for c in make.M.values()))
