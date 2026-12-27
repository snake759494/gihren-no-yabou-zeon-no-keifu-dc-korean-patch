"""엔딩 문장 32종을 한 저장 상태에서 표만 바꿔 차례로 촬영: endrun.py 시작 끝"""
import sys,os,time,struct; sys.path.insert(0,'tools'); import fc,numpy as np; from PIL import Image
x=open('fs2/1ST_READ.BIN','rb').read(); T=0x8c10d16a; H=0x8c10d238; B=0x8c010000; os.makedirs('cap/en',exist_ok=True); p=os.path.abspath('cap/_a.png')
for k in range(int(sys.argv[1]),int(sys.argv[2])):
    fc.loadst('end2.state'); time.sleep(.6); c=[]
    for i in range(32):
        if i in(8,9): c+=[(T+4*i+j,x[T-B+4*k+j]) for j in range(4)]+[(H+6*i+j,x[H-B+6*k+j]) for j in range(6)]
    r=fc.lua(';'.join(f'flycast.memory.write8({a},{v})' for a,v in c)+'; return 1'); L=[]; t=time.time(); on=0
    while time.time()-t<70:
        if not fc.shot(p): continue
        a=np.array(Image.open(p).convert('RGB')); d=a.astype(int)
        e=d[:12].max()<200 and d[24:60].mean()>9 and abs(d[474,10:20]-[66,74,66]).mean()>14 and d[474].max()<250
        if np.abs(d[474,5:12]-[34,38,34]).mean()<12: fc.press('a'); time.sleep(.3); e=False
        elif not on and d.mean()>8: on=1
        if on:
            L.append(Image.fromarray(a).resize((384,288),Image.LANCZOS))
            if d.max()<60 and len(L)>12: break
        time.sleep(.75)
    G=Image.new('RGB',(5*388,-(-len(L)//5)*292)); [G.paste(z,(i%5*388,i//5*292)) for i,z in enumerate(L)]; G.save(f'cap/en/{k:02d}.png'); print(k,r,len(L),round(time.time()-t),flush=True)
