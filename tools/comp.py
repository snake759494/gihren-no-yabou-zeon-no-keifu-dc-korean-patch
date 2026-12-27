"""4bpp 이미지 전수(조각 합성) -> t1/im.pkl {합성md5:(idx배열,[(조각md5,x,y,w,h)],[(disc,file,path)…])}"""
import sys,struct,pickle,hashlib,collections; sys.path.insert(0,'tools'); import collect,img,numpy as np
from concurrent.futures import ProcessPoolExecutor
def md(d): return hashlib.md5(d).hexdigest()[:12]
def get(b):
    d=img.uncmp(b) if b[:4]!=b'TX\0\0' else b[:struct.unpack_from('<I',b,4)[0]]
    return d if d[:4]==b'TX\0\0' else None
def run(d):
    R={}; bad=collections.Counter(); badl=[]
    def add(a,parts,loc):
        k=md(a.tobytes()+str(a.shape).encode()); R.setdefault(k,(a,parts,[]))[2].append(loc)
    def walk(f,b,o,end,path):
        k=b[o:o+4]
        if k==b'MRG\0':
            for i,(s,e) in enumerate(img.mrg(b,o)):
                if s<end: walk(f,b,s,min(e,end),path+f'.{i}')
        elif k==b'PTN\0':
            p=img.Ptn(b,o)
            for i,(a,h) in enumerate(p.tex):
                P=[get(p.b[a+x:]) for x in struct.unpack_from(f'<{h//4}I',p.b,a)]
                if any(x is None for x in P): bad['x']+=1; continue
                T=[img.Tex(x) for x in P]
                if T[0].bpp!=4: continue
                fr=p.fr[i] if i<len(p.fr) else None
                if fr is None or len(fr)!=len(T) or any(r[0]!=t.w or r[1]!=t.h for r,t in zip(fr,T)):
                    bad['프레임']+=1; badl.append((f,path,i,fr and fr[:4],[(t.w,t.h) for t in T]))
                    for j,t in enumerate(T): add(t.idx(),[(md(P[j]),0,0,t.w,t.h)],(d,f,path+f'/{i}_{j}'))
                    continue
                x0=min(r[4] for r in fr); y0=min(r[5] for r in fr); W=max(r[4]+r[0] for r in fr)-x0; H=max(r[5]+r[1] for r in fr)-y0
                A=np.zeros((H,W),np.uint8); L=[]
                for r,t,x in zip(fr,T,P): A[r[5]-y0:r[5]-y0+r[1],r[4]-x0:r[4]-x0+r[0]]=t.idx(); L.append((md(x),r[4]-x0,r[5]-y0,r[0],r[1]))
                add(A,L,(d,f,path+f'/{i}'))
        elif k in(b'TX\0\0',b'CMP0',b'RLN0'):
            x=get(b[o:end]+bytes(8))
            if x: 
                t=img.Tex(x)
                if t.bpp==4: add(t.idx(),[(md(x),0,0,t.w,t.h)],(d,f,path))
    for f,b in collect.load(d).items(): walk(f,b,0,len(b),'')
    return R,bad,badl
if __name__=='__main__':
    with ProcessPoolExecutor(2) as p: A,B=p.map(run,(1,2))
    R=A[0]
    for k,v in B[0].items():
        if k in R: R[k][2].extend(v[2])
        else: R[k]=v
    pickle.dump(R,open('t1/im.pkl','wb')); print(len(R),A[1],B[1],A[2][:12]); print(collections.Counter(len(v[1]) for v in R.values()))
