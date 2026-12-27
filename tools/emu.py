# redream 백그라운드 구동/조작: 창에 PostMessage로 키 입력, PrintWindow로 캡처
import ctypes, ctypes.wintypes as W, subprocess, time, sys, os
from PIL import Image
u=ctypes.windll.user32; g=ctypes.windll.gdi32
import os.path as _P; EMU=_P.join(_P.dirname(_P.dirname(_P.abspath(__file__))),'flycast','flycast.exe')
def find_window(pid):
    res=[]
    @ctypes.WINFUNCTYPE(W.BOOL,W.HWND,W.LPARAM)
    def cb(h,l):
        p=W.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(p))
        if p.value==pid and u.IsWindowVisible(h): res.append(h)
        return True
    u.EnumWindows(cb,0); return res[0] if res else None
def start(image):
    p=subprocess.Popen([EMU,image],cwd=os.path.dirname(EMU),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x208)
    for _ in range(100):
        time.sleep(0.2); h=find_window(p.pid)
        if h: break
    return p,h
VK={'f1':0x70,'f2':0x71,'tab':9,'f12':0x7B,'up':0x26,'down':0x28,'left':0x25,'right':0x27,'enter':0x0D,'space':0x20,'esc':0x1B}
def key(h,k,hold=0.12):
    vk=VK.get(k) or ord(k.upper())
    sc=u.MapVirtualKeyW(vk,0)
    ext=(1<<24) if vk in(0x25,0x26,0x27,0x28) else 0
    u.PostMessageW(h,0x100,vk,1|(sc<<16)|ext); time.sleep(hold)
    u.PostMessageW(h,0x101,vk,1|(sc<<16)|ext|(3<<30)); time.sleep(0.08)
def shot(h,path):
    r=W.RECT(); u.GetClientRect(h,ctypes.byref(r)); w,hh=r.right,r.bottom
    hdc=u.GetDC(h); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,hh); g.SelectObject(mdc,bmp)
    u.PrintWindow(h,mdc,2)
    class BIH(ctypes.Structure): _fields_=[('a',W.DWORD),('w',W.LONG),('h',W.LONG),('p',W.WORD),('b',W.WORD),('c',W.DWORD),('s',W.DWORD),('x',W.LONG),('y',W.LONG),('u',W.DWORD),('i',W.DWORD)]
    bi=BIH(40,w,-hh,1,32,0,0,0,0,0,0); buf=ctypes.create_string_buffer(w*hh*4)
    g.GetDIBits(mdc,bmp,0,hh,buf,ctypes.byref(bi),0)
    Image.frombuffer('RGBA',(w,hh),buf,'raw','BGRA',0,1).convert('RGB').save(path)
    g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(h,hdc)
