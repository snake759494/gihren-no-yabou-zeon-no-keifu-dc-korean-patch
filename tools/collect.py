"""모든 TX 수집 -> t1/tex{d}.pkl : (파일,경로,위치,압축,w,h,bpp,해시)"""
import sys,os,hashlib,pickle,struct,collections; sys.path.insert(0,'tools'); import img
def walk(b,o,end,path,out):
    k=b[o:o+4]
    if k==b'MRG\0':
        try: E=img.mrg(b,o)
        except Exception: return
        for i,(s,e) in enumerate(E):
            if s<end: walk(b,s,min(e,end),path+f'.{i}',out)
    elif k==b'PTN\0':
        try: p=img.Ptn(b,o)
        except Exception as x: out.append((path,'BADPTN',str(x)[:40])); return
        for i,(a,h) in enumerate(p.tex):
            if h>64 or h%4: out.append((path,'ODD',h)); continue
            for j,x in enumerate(struct.unpack_from(f'<{h//4}I',p.b,a)): tx(p.b,a+x,path+f'/{i}'+(f'_{j}' if j else ''),o,out)
    elif k==b'TX\0\0' or k in(b'CMP0',b'RLN0',b'SD0\0'): tx(b,o,path,0,out)
    elif b[o:end].count(b'TX\0\0') or b[o:end].count(b'CMP0') or b[o:end].count(b'PTN\0'): out.append((path,'HIDDEN',k.hex()))
    else: out.append((path,'RAW',k,end-o))
def tx(b,o,path,base,out):
    c=b[o:o+4]
    try: d=img.uncmp(b[o:]) if c!=b'TX\0\0' else b[o:o+struct.unpack_from('<I',b,o+4)[0]]
    except Exception as x: out.append((path,'BADTX',str(x)[:40])); return
    if d[:4]==b'TX\0\0':
        t=img.Tex(d); out.append((path,'TX',base+o,c[:3].decode('latin1'),t.w,t.h,t.bpp,hashlib.md5(d).hexdigest()[:12]))
    elif d[:3]!=b'PL\0': out.append((path,'OTHER',c,d[:4]))
def load(d):
    """번호 -> 해제된 바이트 (MKD0+MKD1, 실행파일 내장분은 9999)"""
    import mkd,sd0
    F,b=mkd.files(int(d)); R={}
    for i,k,s,z,r in F:
        if b[k][s*2048:s*2048+4]==b'SD0\0': R[i]=sd0.dec(b[k][s*2048:(s+z)*2048]+bytes(64))[0]
    e=open(f'fs{d}/1ST_READ.BIN','rb').read(); o=e.index(b'SD0\0',0xf0000); R[9999]=sd0.dec(e[o:o+0x20000])[0]
    return R
if __name__=='__main__':
    import time; t0=time.time()
    d=sys.argv[1]; D=load(d); print('load',len(D),round(time.time()-t0,1),flush=True); R=[]
    for i,b in D.items():
        o=[]; t=time.time(); walk(b,0,len(b),'',o); R+=[(i,)+x for x in o]
        if time.time()-t>1: print('느림',i,round(time.time()-t,1),flush=True)
    pickle.dump(R,open(f't1/tex{d}.pkl','wb')); print(d,round(time.time()-t0,1),collections.Counter(x[2] for x in R))
    T=[x for x in R if x[2]=='TX']; U={x[8]:x for x in T}; print('TX',len(T),'고유',len(U)); print(collections.Counter((x[5],x[6],x[7]) for x in U.values()).most_common(30))
    print([x for x in R if x[2]in('BADPTN','ODD','BADTX','HIDDEN','OTHER')][:8]); print(collections.Counter((x[1],x[3][:4]) for x in R if x[2]=='RAW').most_common(12))
