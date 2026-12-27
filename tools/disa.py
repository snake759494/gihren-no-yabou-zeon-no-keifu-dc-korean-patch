import sys,struct
from capstone import *
b=open('fs1/1ST_READ.BIN','rb').read(); B=0x8c010000
md=Cs(CS_ARCH_SH,CS_MODE_SH4|CS_MODE_LITTLE_ENDIAN|CS_MODE_SHFPU)
def one(a):
    o=a-B; w=struct.unpack_from('<H',b,o)[0]
    l=list(md.disasm(b[o:o+2],a)); t=(l[0].mnemonic+' '+l[0].op_str) if l else f'.word {w:04x}'
    n=w&0xff
    if w>>12==0xd: p=(a&~3)+4+n*4; v=struct.unpack_from('<I',b,p-B)[0]; t+=f'   ; ={v:08x}'+st(v)
    if w>>12==9: p=a+4+n*2; v=struct.unpack_from('<h',b,p-B)[0]; t+=f'   ; ={v:x}'
    if w>>8==0xc7: v=(a&~3)+4+n*4; t+=f'   ; ={v:08x}'
    return w,t
def st(v):
    if B<=v<B+len(b):
        s=b[v-B:v-B+24].split(b'\0')[0]
        try:
            s=s.decode('cp932')
            if len(s)>2 and s.isprintable(): return ' "'+s+'"'
        except: pass
    return ''
def dis(a,n=80):
    for i in range(n):
        w,t=one(a); print(f'{a:08x} {w:04x} {t}'); a+=2
_X=None
def build():
    global _X
    import numpy as np
    h=np.frombuffer(b[:len(b)&~1],np.uint16); i=np.nonzero((h>>12)==0xd)[0]; i=i[i<0xeb000]
    o=i*2; p=(o&~3)+4+(h[i]&0xff).astype(np.int64)*4; k=p+4<=len(b); o=o[k];p=p[k]
    w=np.frombuffer(b[:len(b)&~3],np.uint32)[p//4]; _X={}
    for a,v in zip(o.tolist(),w.tolist()): _X.setdefault(v,[]).append(a+B)
def xref(v):
    if _X is None: build()
    return _X.get(v,[])
def func(a):
    # 함수 시작 추정: rts 이후
    return a
if __name__=='__main__':
    if sys.argv[1]=='x': print([hex(x) for x in xref(int(sys.argv[2],16))])
    else: dis(int(sys.argv[1],16),int(sys.argv[2]) if len(sys.argv)>2 else 80)
