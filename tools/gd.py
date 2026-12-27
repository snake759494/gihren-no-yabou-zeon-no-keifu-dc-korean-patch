"""GD-ROM 트랙3(2352 raw, LBA45000) ISO9660 읽기. 사용: gd.py list|extract <disc> [out]"""
import sys,struct,glob,os,mmap
BASE=45000
class Disc:
    def __init__(s,path,mode='rb'):
        s.f=open(path,mode); s.m=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ if mode=='rb' else mmap.ACCESS_WRITE)
    def sec(s,l):
        o=(l-BASE)*2352+16; return s.m[o:o+2048]
    def read(s,l,n):
        k=(n+2047)//2048; m=s.m; o=(l-BASE)*2352+16
        return b''.join(m[o+i*2352:o+i*2352+2048] for i in range(k))[:n]
    def walk(s):
        r=s.sec(BASE+16)[156:190]; out=[]
        def rec(l,n,p):
            d=s.read(l,n); i=0
            while i<len(d):
                L=d[i]
                if L==0: i=(i//2048+1)*2048; continue
                e=d[i:i+L]; lba=struct.unpack('<I',e[2:6])[0]; sz=struct.unpack('<I',e[10:14])[0]
                nm=e[33:33+e[32]]
                if nm not in(b'\0',b'\1'):
                    nm=nm.decode('ascii').split(';')[0]
                    if e[25]&2: rec(lba,sz,p+nm+'/')
                    else: out.append((p+nm,lba,sz))
                i+=L
        rec(struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0],'')
        return out
def track(d): return glob.glob(f'orig/d{d}/*Track 3*.bin')[0]
if __name__=='__main__':
    D=Disc(track(sys.argv[2])); W=D.walk()
    if sys.argv[1]=='list':
        for n,l,z in sorted(W,key=lambda x:x[1]): print(l,z,n)
    else:
        for n,l,z in W:
            if len(sys.argv)>4 and not any(n.upper().endswith(x) for x in sys.argv[4].split(',')): continue
            p=os.path.join(sys.argv[3],n); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(D.read(l,z))
