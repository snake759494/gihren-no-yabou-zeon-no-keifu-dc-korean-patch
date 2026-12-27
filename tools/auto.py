"""자동 진행: python tools/auto.py <저장 폴더> <초>  - 전략 페이즈를 계속 넘기며 처음 보는 화면을 저장"""
import sys,os,time,json; sys.path.insert(0,'tools'); import fc,numpy as np; from PIL import Image
out=sys.argv[1]; T=time.time()+float(sys.argv[2]); os.makedirs(out,exist_ok=True); H=[]; n=len(os.listdir(out)); last=None; same=0; turns=0; end=0; idle=time.time()
def look():
    p=os.path.abspath('cap/_a.png'); 
    for _ in range(3):
        if fc.shot(p):
            try: return np.array(Image.open(p).convert('RGB')).astype(int)
            except OSError: pass
    return None
def menu(a):
    c=[a[92+34*i:104+34*i,29:33].reshape(-1,3).mean(0) for i in range(8)]; hl=[i for i,x in enumerate(c) if x[2]>x[0]+15]; lt=[i for i,x in enumerate(c) if 52<x[0]<80 and abs(x[0]-x[2])<8]
    return hl[0] if len(hl)==1 and len(lt)==7 else None
bar=lambda a,y:a[y,18:26,0].mean()>60 and a[y,18:26,1:].mean()<40
def tac(a):
    """전투 지도 메뉴(6칸): 고른 칸 번호"""
    if np.abs(a[120:272,24:28]-[102,115,107]).mean()>14 and np.abs(a[90:240,24:28]-[102,115,107]).mean()>14: return None
    c=[a[90+32*i:104+32*i,36:40].reshape(-1,3).mean(0) for i in range(6)]; h=[i for i,x in enumerate(c) if x[2]>x[0]+30]; return h[0] if len(h)==1 else None
while time.time()<T:
    a=look()
    if a is None: print('화면 없음'); break
    g=np.concatenate([a[::12,::12].mean(2).ravel()/6,a[320:470:2,::3].mean(2)[:, :].ravel()/30]).astype(np.float32)
    if not H or min(np.abs(g-h).mean() for h in H[-400:])>.45:
        H.append(g); Image.fromarray(a.astype(np.uint8)).save(f'{out}/{n:04d}.png'); n+=1
    if a[:12].max()<12 and a[468:].max()<12 and a[24:60].mean()>14: end=time.time()   # 엔딩 그림: 누르지 않고 지켜봄
    if end and np.abs(a[474,10:20]-[66,74,66]).mean()<12: end=0
    if end:
        if last is not None and np.abs(a-last).mean()>.3: idle=time.time()
        last=a; time.sleep(.3)
        if time.time()-idle<25: continue
        end=0; print('정지 화면',n)
    m=menu(a); same=same+1 if last is not None and np.abs(a-last).mean()<.3 else 0; last=a
    k=tac(a)
    if k is not None:
        if k==5: fc.press('a')
        else: fc.press('up' if k==0 else 'down')
        time.sleep(.2)
    elif m is not None:
        for _ in range(7-m): fc.press('down'); time.sleep(.12)
        if m==7:
            if os.environ.get('OWN') and turns%2==0:
                import subprocess; subprocess.run([sys.executable,'tools/own.py',os.environ['OWN']],capture_output=True); subprocess.run([sys.executable,'tools/kill.py','x'+os.environ['OWN']],capture_output=True)
            fc.press('a'); turns+=1; time.sleep(.6)
    elif bar(a,50) and not bar(a,84): fc.press('b' if same<3 else 'a')
    else: fc.press('a' if same%4<3 else 'st')
    if same>40: print('멈춤',turns); break
    time.sleep(.15)
print('턴',turns,'새 화면',n)
