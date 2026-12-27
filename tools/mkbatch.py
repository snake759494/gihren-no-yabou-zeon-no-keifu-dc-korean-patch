import sys,struct,pickle,re,collections; sys.path.insert(0,'tools'); import mkd,sd0
R=pickle.load(open('t1/txt.pkl','rb')); nm={}
for r in R:
    for d,f,p in r[4]:
        if 3781<=f<3936 and p=='/0' and d=='1': nm[f-3781]=r[3]
last=''
for i in range(155): last=nm.setdefault(i,last); 
AR={}
for d in (1,2):
    F,b=mkd.files(d); AR[d]=({i:(k,s,z) for i,k,s,z,r in F},b)
def g(d,f):
    D,b=AR[d]; k,s,z=D[f]; return sd0.dec(b[k][s*2048:(s+z)*2048]+bytes(64))[0]
out=[]; cache={}
for n,r in enumerate(R):
    d,f,p=r[4][0]; d=int(d); who=''
    m=re.fullmatch(r'\.(\d+)\.1',p)
    if m and f>1500:
        if (d,f) not in cache:
            x=g(d,f); a=struct.unpack_from('<I',x,12)[0]; cache[d,f]=struct.unpack_from('<4H',x,a)
        h=cache[d,f]; q=h[1 if int(m[1])<2 else 2]; who=nm.get(q,'인물%d'%q) if q!=0xffff else ''
    out.append((n,d,f,p,who,r[1]//16,r[2]//16,r[3]))
pickle.dump(out,open('t1/items.pkl','wb'))
if __name__=='__main__':
    for i in out[700:2600:60]: print(i[1:5],i[7][:50].replace('\n',''))
    c=collections.Counter()
    for i in out: c[('도감' if 3781<=i[2]<4300 and i[1]==1 and i[3][0]=='/' else 'UI' if i[2] in range(3742,3781) and i[1]==1 else '계획' if i[2]<1500 else '대사')]+=len(i[7])
    print(c)
