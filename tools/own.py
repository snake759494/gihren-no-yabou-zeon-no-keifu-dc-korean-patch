"""확인용 치트: own.py <세력번호> [남길 지역번호,..] - 모든 지역과 거점의 주인을 바꿈. own.py dump = 현재 주인"""
import sys; sys.path.insert(0,'tools'); import ram,fc
b=ram.dump().tobytes(); K=bytes.fromhex('c9e6d7e5dcc0000000000000'); S=[]; i=b.find(K)
while i>=0:
    if b[i+114:i+120]==bytes.fromhex('e8c4e8cfacdd') and b[i+20] in range(4,10): S.append(i)
    i=b.find(K,i+1)
def areas(s): return [(b[s+j*114+22],b[s+j*114+23],b[s+j*114+20]) for j in range(78)]
if __name__=='__main__':
    print([hex(s) for s in S])
    for s in S: print(''.join('%x'%(o&15) for o,_,_ in areas(s)))
    if sys.argv[1]!='dump':
        o=int(sys.argv[1]); keep=set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else set(); L=[]
        s=S[-1]
        for j in range(78):
            if j in keep: continue
            p=0x8c000000+s+j*114; L+=[p+22,p+23]+[p+25+11*k+2 for k in range(b[s+j*114+20])]
        for q in range(0,len(L),150): fc.lua(';'.join(f'flycast.memory.write8({a},{o&255})' for a in L[q:q+150])+"; return 1")
