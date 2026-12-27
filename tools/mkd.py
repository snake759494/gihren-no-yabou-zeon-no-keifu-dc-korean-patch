"""MKD0+MKD1 통합 색인. 0x24부터 (u16 시작섹터,u16 마지막섹터 크기).
항목 0..n = MKD0 파일, n+1 = MKD0 끝, n+2..m = MKD1(m=머리말값+1) 파일, m+1 = MKD1 끝"""
import struct
def table(b):
    n=struct.unpack_from('<H',b,2)[0]; m=struct.unpack_from('<H',b,14)[0]+1
    return n,m,[struct.unpack_from('<HH',b,0x24+i*4) for i in range(m+2)]
def files(d):
    b=[open(f'fs{d}/AZZZZZZZ{k}.MKD','rb').read() for k in (0,1)]; n,m,T=table(b[0])
    return [(i,int(i>n),T[i][0],T[i+1][0]-T[i][0],T[i][1]) for i in range(m+1) if i!=n+1],b
if __name__=='__main__':
    import collections
    for d in (1,2):
        R,b=files(d); n,m,T=table(b[0]); print(d,n,m,T[n+1],T[m+1],[len(x)//2048 for x in b]); c=collections.Counter(); bad=0
        for i,k,s,z,r in R:
            h=b[k][s*2048:s*2048+12]; c[(k,h[:4])]+=1
            if h[:4]==b'SD0\0':
                cs=struct.unpack_from('<I',h,4)[0]; bad+=-(-cs//2048)!=z or (cs%2048 or 2048)!=r
        print(c,'불일치',bad, b[0][:0x24].hex(' '))
