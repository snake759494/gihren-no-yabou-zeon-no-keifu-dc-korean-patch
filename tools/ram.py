# Flycast 프로세스에서 본체 RAM 16MB 읽기
import sys,ctypes,json; sys.path.insert(0,'tools'); import fc,numpy as np
import ctypes.wintypes as W
k=ctypes.WinDLL('kernel32',use_last_error=True)
class MBI(ctypes.Structure): _fields_=[('b',ctypes.c_void_p),('ab',ctypes.c_void_p),('ap',W.DWORD),('pi',W.WORD),('rs',ctypes.c_size_t),('st',W.DWORD),('pr',W.DWORD),('ty',W.DWORD)]
k.VirtualQueryEx.argtypes=[W.HANDLE,ctypes.c_void_p,ctypes.POINTER(MBI),ctypes.c_size_t]; k.ReadProcessMemory.argtypes=[W.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]; k.OpenProcess.restype=W.HANDLE
H=k.OpenProcess(0x410,False,json.load(open(fc.ST))[0]); SIG=[open(f'fs{q}/1ST_READ.BIN','rb').read()[:64] for q in(1,2)]
def rd(a,n):
    b=ctypes.create_string_buffer(n); g=ctypes.c_size_t(); return b.raw if k.ReadProcessMemory(H,a,b,n,ctypes.byref(g)) else None
def base():
    a=0; m=MBI()
    while k.VirtualQueryEx(H,a,ctypes.byref(m),ctypes.sizeof(m)):
        if m.st==0x1000 and m.rs>=0x1000000 and rd((m.b or 0)+0x10000,64) in SIG: return m.b or 0
        a=(m.b or 0)+m.rs
B=base()
def dump(): return np.frombuffer(rd(B,0x1000000),np.uint8)
