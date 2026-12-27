import sys,pickle,collections,numpy as np; sys.path.insert(0,'tools'); import img
g=pickle.load(open('t1/gmap.pkl','rb')); U=pickle.load(open('t1/uniq.pkl','rb')); T=set(); N=collections.Counter(); R=[]; part=[]
for hs,u in U.items():
    w,h,b=u[:3]
    if b!=4 or hs in T or w%16 or h%16 or w<16: continue
    a=img.Tex(u[3]).idx(); C=[a[y:y+16,x:x+16].tobytes() for y in range(0,h,16) for x in range(0,w,16)]; nb=[c for c in C if any(c)]
    if not nb: continue
    k=sum(c in g for c in nb)/len(nb)
    if k>=.5: R.append(hs); N.update(c for c in nb if c not in g)
    elif k>0: part.append((round(k,2),w,h,u[4][0][:3]))
print(len(R),'새 글리프',len(N),collections.Counter((U[h][0],U[h][1]) for h in R).most_common(20)); print(part[:20],len(part))
pickle.dump([k for k,c in N.most_common()],open('t1/glyphs2.pkl','wb')); pickle.dump(R,open('t1/set2.pkl','wb'))
