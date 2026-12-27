"""두 디스크 합친 고유 텍스처 -> t1/uniq.pkl {hash:(w,h,bpp,raw,[ (disc,file,path,off,cmp) ])}"""
import sys,pickle,collections; sys.path.insert(0,'tools'); import img,collect
U={}
for d in ('1','2'):
    D=collect.load(d); R=pickle.load(open(f't1/tex{d}.pkl','rb'))
    for x in R:
        if x[2]!='TX': continue
        f,p,_,o,c,w,h,bpp,hs=x
        if hs not in U: U[hs]=[w,h,bpp,None,[]]
        U[hs][4].append((d,f,p,o,c))
    pickle.dump(None,open('t1/_','wb'))
    for hs,u in U.items():
        if u[3] is None:
            dd,f,p,o,c=u[4][0]
            b=D[f]; u[3]=img.uncmp(b[o:]) if c!='TX\0' else b[o:o+img.struct.unpack_from('<I',b,o+4)[0]]
pickle.dump(U,open('t1/uniq.pkl','wb')); print(len(U))
C=collections.Counter((u[0],u[1],u[2]) for u in U.values()); print([c for c in C.most_common(90)])
print('4bpp',sum(u[2]==4 for u in U.values()),'8bpp',sum(u[2]==8 for u in U.values()),'16',sum(u[2]==16 for u in U.values()))
