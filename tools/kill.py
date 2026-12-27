"""확인용 치트: kill.py <세력> - 그 세력의 부대를 모두 없앰(own.py와 함께)"""
import sys; sys.path.insert(0,'tools'); import ram,fc,own
b=ram.dump().tobytes(); s=own.S[-1]-0x951e; R=[(i,b[s+i*36:s+i*36+36]) for i in range(560)]
E=next(r for i,r in R if r[2:5]==b'\xff\xff\xff'); f=sys.argv[1]; L=[]
import collections; print(collections.Counter(r[0] for i,r in R if r[2:5]!=b'\xff\xff\xff'),E.hex())
if f!='n':
    for i,r in R:
        if (r[0]!=int(f[1:] or 0) if f[0]=='x' else r[0]==int(f)) and r[2:5]!=b'\xff\xff\xff': L+=[(0x8c000000+s+i*36+k,E[k]) for k in range(2,36) if r[k]!=E[k]]
    for q in range(0,len(L),150): fc.lua(';'.join(f'flycast.memory.write8({a},{v})' for a,v in L[q:q+150])+"; return 1")
    print(len(L))
