"""대사 이미지 -> 텍스트. t1/txt.pkl: [(hash,w,h,text,[위치])] 파일순"""
import sys,pickle; sys.path.insert(0,'tools'); import glyph
g=pickle.load(open('t1/gmap.pkl','rb')); R=[]
for hs,u,a in glyph.texts():
    ln=[''.join(g[a[y:y+16,x:x+16].tobytes()] for x in range(0,240,16)).rstrip('　') for y in range(0,a.shape[0],16)]
    R.append((hs,u[0],u[1],'\n'.join(ln),[(d,f,p) for d,f,p,o,c in u[4]]))
R.sort(key=lambda r:(int(r[4][0][0]),r[4][0][1],r[4][0][2])); pickle.dump(R,open('t1/txt.pkl','wb'))
import collections
print(len(R),'고유문장',len({r[3] for r in R}),'글자',sum(len(r[3]) for r in R)); print(collections.Counter((r[4][0][0],r[4][0][2]) for r in R).most_common(20))
if __name__=='__main__':
    for r in R:
        if '力' in r[3] or 'カ' in r[3]: print(repr(r[3])); 
