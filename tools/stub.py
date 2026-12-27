"""확인용: G??.SFD/CG.SFD 를 LOGO.SFD 로 돌림. python tools/stub.py on|off"""
import sys,struct,re,numpy as np; sys.path.insert(0,'tools'); import necc
def sec(f,l): f.seek((l-45000)*2352); return bytearray(f.read(2352))
for d in(1,2):
    o=open(f'disc/o{d}_3.bin','rb'); k=open(f'disc/k{d}_3.bin','r+b'); p=sec(o,45016)[16:2064]; l,s=struct.unpack_from('<I',p,158)[0],struct.unpack_from('<I',p,166)[0]; n=0
    LG=None; D=[sec(o,l+i) for i in range(s//2048)]
    def recs(b):
        i=16
        while i<2064 and b[i]: yield i,b[i],bytes(b[i+33:i+33+b[i+32]]).decode('latin1'); i+=b[i]
    for b in D:
        for i,z,m in recs(b):
            if m.startswith('LOGO.SFD'): LG=bytes(b[i+2:i+18])
    for j,b in enumerate(D):
        c=0
        for i,z,m in recs(b):
            if re.match(r'(G\d\d|CG)\.SFD',m) and sys.argv[1]=='on': b[i+2:i+18]=LG; c+=1
        k.seek((l+j-45000)*2352); k.write(necc.fix(np.frombuffer(bytes(b),np.uint8).reshape(1,-1).copy()).tobytes()); n+=c
    print(d,sys.argv[1],n)
