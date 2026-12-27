"""버튼을 누르지 않고 달라지는 화면만 저장: watch.py <폴더> <초> [차이]"""
import sys,os,time; sys.path.insert(0,'tools'); import fc,numpy as np; from PIL import Image
out=sys.argv[1]; T=time.time()+float(sys.argv[2]); th=float(sys.argv[3]) if len(sys.argv)>3 else 2; os.makedirs(out,exist_ok=True); n=len(os.listdir(out)); L=None; p=os.path.abspath('cap/_a.png'); st=time.time()
while time.time()<T:
    if not fc.shot(p): continue
    a=np.array(Image.open(p).convert('RGB')).astype(int)
    if L is None or np.abs(a-L).mean()>th: Image.fromarray(a.astype(np.uint8)).save(f'{out}/{n:04d}.png'); n+=1; L=a; st=time.time()
    if time.time()-st>25: break
    time.sleep(.1)
print('화면',n)
