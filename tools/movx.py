"""두 디스크의 SFD를 mov/에 뽑고(중복은 한 번) 음성 wav도 만듦"""
import sys,os,hashlib,json,subprocess,numpy as np; sys.path.insert(0,'tools'); import sfd
from concurrent.futures import ProcessPoolExecutor
def one(a):
    d,l,s,n=a; f=open(f'disc/o{d}_3.bin','rb'); f.seek((l-45000)*2352); c=(s+2047)//2048; b=np.frombuffer(f.read(c*2352),np.uint8).reshape(-1,2352)[:,16:2064].tobytes()[:s]; h=hashlib.md5(b).hexdigest()[:10]; p=f'mov/{h}.sfd'
    if not os.path.exists(p): open(p,'wb').write(b)
    if not os.path.exists(f'mov/{h}.wav'):
        L=list(sfd.packs(b)); open(f'mov/{h}.adx','wb').write(b''.join(b[x[3]:x[1]] for x in L if x[2]==0xc0)); open(f'mov/{h}.m1v','wb').write(b''.join(b[x[3]:x[1]] for x in L if x[2]==0xe0))
        subprocess.run([os.path.abspath('tools/ffmpeg.exe'),'-v','error','-y','-i',f'mov/{h}.adx',f'mov/{h}.wav'])
    return d,n,h,s
if __name__=='__main__':
    J=[]
    for d in(1,2):
        for r in open(f'list{d}.txt',encoding='utf8'):
            l,s,n=r.split(' ',2)
            if n.strip().endswith('.SFD'): J.append((d,int(l),int(s),n.strip()))
    with ProcessPoolExecutor(4) as p: R=list(p.map(one,J))
    json.dump(R,open('mov/map.json','w')); u={}
    for d,n,h,s in R: u.setdefault(h,[]).append(f'{d}:{n}')
    for h,v in u.items(): print(h,v,os.path.getsize(f'mov/{h}.wav')//1000 if os.path.exists(f'mov/{h}.wav') else 'X')
