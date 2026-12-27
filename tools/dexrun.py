"""도감 전 항목 촬영: dexrun.py c|m 개수  (메인 메뉴 상태 ko_menu.state에서 시작)"""
import sys,os,time; sys.path.insert(0,'tools'); import fc,subprocess
from PIL import Image
K,n=sys.argv[1],int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 0; D=f'cap/dex{K}'; os.makedirs(D,exist_ok=True)
def P(k,w): fc.press(k); time.sleep(w)
fc.loadst(os.environ.get('ST','ko_menu.state')); time.sleep(1); P('down',.7); P('down',.7); P('a',3)
if K=='c': P('down',.8)
subprocess.run([sys.executable,'tools/dex.py']); P('a',3)
def down(k):
    fc.lua(f'local n,t={k},0; ONFRAME=function() t=t+1; if t%14==0 then if n>0 then press(32,5); n=n-1 else ONFRAME=nil end end end')
    while fc.lua('return ONFRAME==nil')!='true': time.sleep(.2)
    time.sleep(.3)
SP=int(os.environ.get('STEP','1'))
down(st)
for i in range(st,n,SP):
    P('a',2.6); f=os.path.abspath(f'{D}/{i:03d}.png'); fc.shot(f); P('b',1.9); down(SP)
print('끝')
