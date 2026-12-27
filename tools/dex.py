# 확인용: 도감·영상 전부 열기(RAM 플래그)
import sys,os; sys.path.insert(0,'tools'); import fc
print(fc.lua("local M=flycast.memory; local p=(M.read32("+('0x8c1bd3b4' if os.environ.get('DISC')=='2' else '0x8c1bd2b4')+")&0x7fffffff)+0x801ed000; p=(p&0x1fffffff)|0x8c000000; for i=0x102a6,0x103fc+110 do M.write8(p+i,1) end; return string.format('%x',p)"))
