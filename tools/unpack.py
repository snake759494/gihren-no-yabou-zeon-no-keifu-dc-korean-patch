import sys,os,collections,struct; sys.path.insert(0,'tools'); import mkd,sd0
d=sys.argv[1]; b=open(f'fs{d}/AZZZZZZZ0.MKD','rb').read(); n,T=mkd.parse(b); c=collections.Counter(); os.makedirs(f'un{d}',exist_ok=True); bad=0; S=[]
for i in range(n):
    s=T[i][0]*2048
    if b[s:s+4]!=b'SD0\0': continue
    try: o,e=sd0.dec(b[s:s+(T[i+1][0]-T[i][0])*2048])
    except Exception as x: bad+=1; print(i,x) if bad<5 else 0; continue
    open(f'un{d}/{i:04d}.bin','wb').write(o); c[o[:4]]+=1
    m=struct.unpack_from('<I',b,s+4)[0]; S.append((i,m,e,T[i][1],len(o)))
print(d,'ok',sum(c.values()),'bad',bad,c.most_common(12),S[:4]); 
b=open(f'fs{d}/AZZZZZZZ1.MKD','rb').read(); print('mkd1 SD0 count',b.count(b'SD0\0'))
