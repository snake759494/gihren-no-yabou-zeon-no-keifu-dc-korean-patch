"""무비 리플레이 재생 확인: mvrun.py 번호 t1 t2 ...  (번호 0부터, 시작 뒤 초마다 촬영) -> cap/z.png"""
import sys,time,os; sys.path.insert(0,'tools'); import fc,subprocess; from PIL import Image
def P(k,w): fc.press(k); time.sleep(w)
n=int(sys.argv[1]); T=list(map(float,sys.argv[2:]))
fc.loadst(os.environ.get('ST','ko_menu.state')); time.sleep(1); P('down',.7); P('down',.7); P('a',3); P('down',.7); P('down',.7); subprocess.run([sys.executable,'tools/dex.py'],capture_output=True); P('a',3)
time.sleep(1.5)
for i in range(n): P('down',.6)
fc.shot(os.path.abspath('cap/v0.png'))
fc.press('a'); t0=time.time(); c=3; G=Image.new('RGB',(c*484,-(-len(T)//c)*364))
for i,t in enumerate(T):
    time.sleep(max(0,t0+t-time.time())); f=os.path.abspath('cap/v.png'); fc.shot(f); print(t,round(time.time()-t0,1)); G.paste(Image.open(f).convert('RGB').resize((480,360)),(i%c*484,i//c*364))
G.save(os.environ.get('OUT','cap/z.png'))
