"""원본 CHD의 트랙 배치를 그대로 지키며 트랙 3만 한글판으로 바꾼 CHD를 만든다.
chdman createcd로 GDI를 묶으면 트랙 여백이 원본과 달라져 모든 압축 단위가 밀리고, xdelta가 디스크 전체만큼 커진다.
사용: python tools/pack_chd.py 원본.chd 결과.chd"""
import sys,os,re,subprocess,struct,hashlib
C=os.path.join('tools','chdman.exe'); SRC,DST=sys.argv[1:3]; RAW=os.path.join('disc','ko.raw'); U=2448; S=2352
def run(*a): return subprocess.run([C,*a],check=True,capture_output=True,text=True,encoding='utf8',errors='replace').stdout
def overall(raw,meta):
    """CHD 전체 SHA-1 = SHA1(자료 SHA-1 + 정렬한 (태그 + 메타자료 SHA-1))"""
    return hashlib.sha1(raw+b''.join(sorted(b'CHGD'+hashlib.sha1(m.encode()+b'\0').digest() for m in meta))).digest()
def addmeta(path,meta):
    """chdman은 압축된 CHD에 메타자료를 못 붙이므로 파일 끝에 직접 쓴다"""
    with open(path,'r+b') as f:
        h=f.read(124); assert h[:8]==b'MComprHD' and h[48:56]==bytes(8); f.seek(0,2); p=f.tell(); f.seek(48); f.write(struct.pack('>Q',p)); f.seek(84); f.write(overall(h[64:84],meta)); f.seek(p)
        for i,m in enumerate(meta): d=m.encode()+b'\0'; p+=16+len(d); f.write(b'CHGD'+struct.pack('>IQ',1<<24|len(d),p if i<len(meta)-1 else 0)+d)
info=run('info','-v','-i',SRC); meta=re.findall(r'(TRACK:\d+ TYPE:\S+ SUBTYPE.*)',info); meta=[m.strip().rstrip('.') for m in meta]; assert len(meta)==3,info
h=open(SRC,'rb').read(124); assert overall(h[64:84],meta)==h[84:104],'트랙 정보 SHA-1 불일치'
run('extractraw','-f','-i',SRC,'-o',RAW)
fr=[int(re.search(r'FRAMES:(\d+)',m)[1]) for m in meta]; start=sum((f+3)//4*4 for f in fr[:2])*U
n=os.path.getsize('disc/ko3.bin')//S; B=4096; ch=0
with open(RAW,'r+b') as r,open('disc/orig3.bin','rb') as o,open('disc/ko3.bin','rb') as k:
    for i in range(0,n,B):
        c=min(B,n-i); a=o.read(c*S); b=k.read(c*S); r.seek(start+i*U); q=bytearray(r.read(c*U)); d=False
        for j in range(c):
            assert i+j>=fr[2] or q[j*U:j*U+S]==a[j*S:j*S+S],('원본 배치가 다름',i+j)
            if a[j*S:j*S+S]!=b[j*S:j*S+S]: q[j*U:j*U+S]=b[j*S:j*S+S]; d=True; ch+=1
        if d: r.seek(start+i*U); r.write(q)
print('바뀐 섹터',ch,flush=True)
run('createraw','-f','-i',RAW,'-o',DST,'-hs',str(U*8),'-us',str(U),'-c','cdlz,cdzl,cdfl','-np','4')
addmeta(DST,meta)
sys.path.insert(0,'tools'); import chd_merge; T=DST+'.tmp'; os.replace(DST,T); chd_merge.merge(SRC,T,DST,start//U,fr[2]); os.remove(T)
os.remove(RAW); print(run('info','-v','-i',DST))
