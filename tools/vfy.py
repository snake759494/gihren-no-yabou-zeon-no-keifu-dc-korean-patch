"""배포판 검사: 원본과 다른 섹터의 EDC/ECC 재계산 일치, 파일별 변경 목록"""
import sys,struct,numpy as np; sys.path.insert(0,'tools'); import necc
d=int(sys.argv[1]); o=np.memmap(f'disc/o{d}_3.bin',np.uint8,'r').reshape(-1,2352); k=np.memmap(f'disc/k{d}_3.bin',np.uint8,'r').reshape(-1,2352); assert o.shape==k.shape
L={}
def walk(l,s,p):
    b=b''.join(bytes(o[l-45000+i,16:2064]) for i in range(s//2048))
    for q in range(0,len(b),2048):
        i=q
        while i<q+2048 and b[i]:
            z=b[i]; a,n=struct.unpack_from('<I',b,i+2)[0],struct.unpack_from('<I',b,i+10)[0]; nm=b[i+33:i+33+b[i+32]].decode('latin1')
            if nm not in('\0','\1'): walk(a,n,p+nm+'/') if b[i+25]&2 else L.update({a:(p+nm,n)})
            i+=z
pv=bytes(o[16,16:2064]); walk(struct.unpack_from('<I',pv,158)[0],struct.unpack_from('<I',pv,166)[0],'')
bad=0; D=[]
for s in range(0,len(o),16384):
    x,y=np.array(o[s:s+16384]),np.array(k[s:s+16384]); m=np.nonzero((x!=y).any(1))[0]
    if len(m): z=y[m].copy(); f=np.asarray(necc.fix(z.copy())).reshape(-1,2352); bad+=int((f!=y[m]).any(1).sum()); D.append(m+s)
D=np.concatenate(D); S=sorted(L); C={}
for i in D:
    j=np.searchsorted(S,i+45000,'right')-1; a=S[j]; n=(L[a][1]+2047)//2048; nm=L[a][0] if i+45000<a+n else f'밖({i+45000})'; C[nm]=C.get(nm,0)+1
print(d,'다른 섹터',len(D),'EDC 오류',bad,'파일',len(C)); print(' '.join(f'{a}:{b}' for a,b in C.items()))
