"""자막 동영상(mov/ko/*.sfd)을 disc/k?_3.bin에 기록(크기·위치 그대로, 바뀐 섹터만)"""
import sys,os,json; sys.path.insert(0,'tools'); import build
M=json.load(open('mov/map.json')); miss=[]
for d in map(int,sys.argv[1] if len(sys.argv)>1 else '12'):
    R={}
    for q,n,h,s in M:
        if q!=d: continue
        p=f'mov/ko/{h}.sfd'
        if os.path.exists(p): b=open(p,'rb').read(); assert len(b)==s,(n,len(b),s); R[n]=b
        else: miss.append(f'{d}:{n}')
    print(len(R)); build.write(d,R)
print('원본 그대로',miss)
