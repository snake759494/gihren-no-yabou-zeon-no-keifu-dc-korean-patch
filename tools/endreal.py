"""엔딩 번호(1~32)를 고정해 그림·길이까지 실제와 같게 재생: endreal.py 번호 초 [간격]"""
import sys,os,time; sys.path.insert(0,'tools'); import fc,numpy as np; from PIL import Image
D=int(os.environ.get('DISC','2')); PT=[0,0x8c1bd2b4,0x8c1bd3b4][D]; P2=os.environ.get('PART2','1'); n=int(sys.argv[1]); T=float(sys.argv[2]); dt=float(sys.argv[3]) if len(sys.argv)>3 else 1.5; fc.lua('ONFRAME=nil; return 1'); fc.loadst(['','end1.state','end2.state'][D]); time.sleep(.6)
print(fc.lua(f'local p={PT}; ONFRAME=function() local b=0x8c000000+((flycast.memory.read32(p)+0x1ed000)&0xffffff); if flycast.memory.read8(b+0x10008)~=0 then flycast.memory.write8(b+0x10008,{n}); flycast.memory.write8(b+2,{P2}) end end; return 1')); L=[]; t=time.time(); p=os.path.abspath('cap/_a.png'); last=None
while time.time()-t<T:
    if not fc.shot(p): continue
    a=np.array(Image.open(p).convert('RGB')); d=a.astype(int)
    if np.abs(d[474,5:12]-[34,38,34]).mean()<12:
        if len(L)>5: break
        fc.press('a'); time.sleep(.3); continue
    if (last is None or np.abs(d-last).mean()>1.5): L.append(Image.fromarray(a)); last=d
    time.sleep(dt)
fc.lua('ONFRAME=nil; return 1'); os.makedirs(f'cap/er{n}',exist_ok=True); [z.save(f'cap/er{n}/{i:03d}.png') for i,z in enumerate(L)]
G=Image.new('RGB',(6*324,-(-len(L)//6)*244)); [G.paste(z.resize((320,240),Image.LANCZOS),(i%6*324,i//6*244)) for i,z in enumerate(L)]; G.save('cap/z.png'); print(len(L),time.time()-t)
