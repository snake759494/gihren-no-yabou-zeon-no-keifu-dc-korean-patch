import sys,pickle,collections,numpy as np; sys.path.insert(0,'tools'); import img
def texts():
    U=pickle.load(open('t1/uniq.pkl','rb')); R=[]
    for hs,u in U.items():
        w,h,bpp=u[:3]
        if bpp==4 and w==240 and h%16==0:
            a=img.Tex(u[3]).idx()
            if (a==0).mean()>.6: R.append((hs,u,a))
    return R
if __name__=='__main__':
    old=pickle.load(open('t1/glyphs.pkl','rb')); G=collections.Counter(); T=texts()
    for hs,u,a in T:
        for y in range(0,a.shape[0],16):
            for x in range(0,240,16): G[a[y:y+16,x:x+16].tobytes()]+=1
    L=[k for k in old[:450] if k in G]; s=set(L); L+=[k for k,c in G.most_common() if k not in s]
    print(len(T),len(L),sum(G.values())); pickle.dump(L,open('t1/glyphs.pkl','wb'))
