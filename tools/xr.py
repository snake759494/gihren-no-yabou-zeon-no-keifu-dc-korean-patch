import sys; A=sys.argv[1:]; sys.argv=['x','x','0']; sys.path.insert(0,'tools'); import disa,struct
def calls(t):
    R=[('ld',hex(x)) for x in disa.xref(t)]
    b=disa.b
    for o in range(0,0xeb000,2):
        w=b[o]|b[o+1]<<8
        if w>>12 in(0xa,0xb):
            d=w&0xfff; d-=0x1000 if d&0x800 else 0
            if disa.B+o+4+d*2==t: R.append(('bsr' if w>>12==0xb else 'bra',hex(disa.B+o)))
    return R
if __name__=='__main__':
    for a in A: print(a,calls(int(a,16)))
