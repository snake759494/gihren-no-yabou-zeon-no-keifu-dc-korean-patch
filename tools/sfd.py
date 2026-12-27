# SFD(MPEG-PS 비슷한 묶음)에서 영상만 바꿔 끼우기. 묶음 배치·음성은 그대로 둠
import struct,re
def packs(b):
    """(시작, 끝, 스트림, 자료 시작, PTS 위치, PTS, DTS)"""
    i=0
    while i<len(b)-4:
        if b[i:i+3]!=b'\0\0\1': i+=1; continue
        c=b[i+3]
        if c==0xba: i+=12; continue
        if c==0xb9: i+=4; continue
        l=struct.unpack_from('>H',b,i+4)[0]; q=i+6; pt=dt=pp=None
        if c in(0xe0,0xc0):
            while b[q]==0xff: q+=1
            if b[q]>>6==1: q+=2
            P=lambda o:((b[o]>>1&7)<<30)|(b[o+1]<<22)|((b[o+2]>>1)<<15)|(b[o+3]<<7)|(b[o+4]>>1)
            if b[q]>>4==2: pp=q; pt=P(q); q+=5
            elif b[q]>>4==3: pp=q; pt=P(q); dt=P(q+5); q+=10
            else: q+=1
        yield i,i+6+l,c,q,pp,pt,dt; i+=6+l
def es(b): return b''.join(b[p[3]:p[1]] for p in packs(b) if p[2]==0xe0)
def pics(e):
    """부호화 순서의 그림: (시작 위치(앞머리 포함), 종류, 시간 번호)"""
    r=[]; st=None
    for m in re.finditer(b'\0\0\1[\0\xb3\xb8]',e):
        c=e[m.start()+3]
        if c: st=m.start() if st is None else st
        else: p=m.start(); r.append((p if st is None else st,(e[p+5]>>3)&7,(e[p+4]<<2)|(e[p+5]>>6))); st=None
    return r
def disp(P):
    """표시 순서 번호"""
    out=[];base=0;n=0
    last=None; k=0; res=[None]*len(P)
    for i,(o,t,tr) in enumerate(P):
        if t!=3:
            if last is not None: res[last]=k; k+=1
            last=i
        else: res[i]=k; k+=1
    res[last]=k; return res
if __name__=='__main__':
    b=open('orig/NEXT576.SFD','rb').read(); L=list(packs(b)); V=[p for p in L if p[2]==0xe0]; e=es(b); P=pics(e); D=disp(P); print(len(P),len(e))
    pos=0;k=0;rows=[]
    for p in V:
        n=p[1]-p[3]
        if p[5] is not None:
            f=[i for i,x in enumerate(P) if pos<=x[0]<pos+n][:1]; rows.append((pos,p[5],p[6],f,D[f[0]] if f else None))
        pos+=n
    print(len(rows),rows[:12]); print(rows[-3:])
    x=[(r[1]-rows[0][1])/3003-(r[4]-rows[0][4]) for r in rows if r[4] is not None]; print(min(x),max(x))
    print(b[:16].hex(),V[0],[ (hex(p[2]),p[0]) for p in L[:6]])
