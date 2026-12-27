# Flycast 원격 조작 클라이언트:  fc.py start <img> | lua "<code>" | key ... | shot out.png | quit
import sys,os,time,ctypes,subprocess,glob,shutil,json
import ctypes.wintypes as W
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import emu
D=os.environ.get('FLYCAST_DIR') or (open('t1/fcdir',encoding='utf8').read().strip() if os.path.exists('t1/fcdir') else os.path.join(os.path.dirname(HERE),'flycast'))   # Lua 때문에 경로는 영문이어야 함
ST=os.path.join(D,'pid.json'); u=ctypes.windll.user32
emu.EMU=os.path.join(D,'flycast.exe')
def lua(code,to=5):
    for f in ('out.txt',):
        try: os.remove(os.path.join(D,f))
        except OSError: pass
    t=os.path.join(D,'cmd.tmp'); open(t,'w',encoding='utf8').write(code); os.replace(t,os.path.join(D,'cmd.lua'))
    e=time.time()+to
    while time.time()<e:
        try: 
            r=open(os.path.join(D,'out.txt'),encoding='utf8',errors='replace').read(); return r
        except OSError: time.sleep(0.01)
    return 'TIMEOUT'
def start(img):
    if not os.path.exists('t1/keepvmu'):
        for f in glob.glob(os.path.join(D,'data','*vmu_save*')): os.remove(f)
    p,h=emu.start(img)
    ex=u.GetWindowLongW(h,-20); u.SetWindowLongW(h,-20,ex|0x80000|0x20|0x08000000)
    u.SetLayeredWindowAttributes(h,0,1,2); u.SetWindowPos(h,1,0,0,0,0,0x13)
    json.dump([p.pid,h,os.path.splitext(os.path.basename(img))[0]],open(ST,'w')); return h
def hwnd(): return json.load(open(ST))[1]
def shot(path):
    SD=os.path.join(os.environ['USERPROFILE'],'Pictures','Screenshots'); g=lambda:set(glob.glob(os.path.join(SD,'Flycast-*.png')))
    b=g(); emu.key(hwnd(),'f12',0.06); e=time.time()+4
    while time.time()<e:
        n=sorted(g()-b)
        if n:
            time.sleep(0.15); shutil.move(n[-1],path); return path
        time.sleep(0.03)
    return None
def frames(n): 
    f=int(float(lua('return frame'))); 
    while int(float(lua('return frame')))<f+n: time.sleep(0.02)
BT=dict(c=1,b=2,a=4,st=8,up=16,down=32,left=64,right=128,y=512,x=1024)
def press(k,n=5): lua(f'press({BT[k]},{n})')
def sfile():
    try: return os.path.join(D,'data',json.load(open(ST))[2]+'.state')
    except (OSError,IndexError): return os.path.join(D,'data','orig1.state')
def save(name):
    f=sfile()
    if os.path.exists(f): os.remove(f)
    emu.key(hwnd(),'f1',0.05); e=time.time()+4
    while time.time()<e and not os.path.exists(f): time.sleep(0.05)
    f=sfile(); z=-1
    while z!=os.path.getsize(f) or z<1000000 and time.time()<e: z=os.path.getsize(f); time.sleep(0.4)
    os.makedirs(os.path.join(D,'st'),exist_ok=True); shutil.copy(f,os.path.join(D,'st',name)); print('saved',f)
def loadst(name):
    shutil.copy(os.path.join(D,'st',name),sfile()); emu.key(hwnd(),'f2',0.05); time.sleep(0.4)
def quit():
    import time
    try: subprocess.run(['taskkill','/F','/PID',str(json.load(open(ST))[0])],capture_output=True); os.remove(ST)
    except OSError: pass
def run(args):
    for a in args:
        c=a.split(' ',1); k=c[0]; r=c[1] if len(c)>1 else ''
        if k=='start': print(start(os.path.abspath(r)))
        elif k=='lua': print(lua(r))
        elif k=='shot': print(shot(os.path.abspath(r)))
        elif k=='wait': time.sleep(float(r))
        elif k=='f': frames(int(r))
        elif k=='ff': emu.key(hwnd(),'tab')
        elif k=='save': save(r)
        elif k=='load': loadst(r)
        elif k=='quit': quit()
        else: press(k,int(r) if r else 5)
if __name__=='__main__': run(sys.argv[1:])
