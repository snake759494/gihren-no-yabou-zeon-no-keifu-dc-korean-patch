"""전술 화면에서 턴을 넘기며 새 화면만 저장: btl.py <폴더> <초>  (에리어 메뉴→페이즈 종료→결정 반복, 멈춰 있을 때만)"""
import sys,os,time; sys.path.insert(0,'tools'); import fc,numpy as np; from PIL import Image
D=sys.argv[1]; T=time.time()+float(sys.argv[2]); os.makedirs(D,exist_ok=True); n=0; H=[]; last=None; st=0
while time.time()<T:
    p=os.path.abspath('cap/_c.png')
    if not fc.shot(p): continue
    a=np.array(Image.open(p).convert('RGB')).astype(int); g=a[::12,::12].mean(2)
    if not H or min(np.abs(g-h).mean() for h in H)>5: H.append(g); Image.fromarray(a.astype(np.uint8)).save(f'{D}/{n:03d}.png'); n+=1
    st=st+1 if last is not None and np.abs(a-last).mean()<.4 else 0; last=a
    if st>=1:
        st=0; fc.press('a'); time.sleep(1); fc.press('up'); time.sleep(.5); fc.press('a'); time.sleep(1); fc.press('a'); time.sleep(2.5)
print(n)
