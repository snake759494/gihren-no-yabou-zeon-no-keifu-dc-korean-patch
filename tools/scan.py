import re,os,sys,collections
from multiprocessing import Pool
pat=re.compile(rb'(?:[\x81-\x83\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n]){3,}')
def f(p):
    b=open(p,'rb').read(); n=0; ex=[]
    for m in pat.finditer(b):
        t=m.group()
        try: s=t.decode('cp932')
        except: continue
        k=len(re.findall('[ぁ-んァ-ヶー、。]',s)); j=len(re.findall('[一-龠]',s))
        if k>=2 and k+j>=len(s)*0.6: n+=len(s); ex.append((m.start(),s))
    return p,len(b),n,ex[:3],b[:4]
if __name__=='__main__':
    d=sys.argv[1]
    with Pool(5) as P: R=P.map(f,[f'{d}/{x}' for x in sorted(os.listdir(d))],32)
    R=[r for r in R if r[2]>=12]; print(d,len(R),sum(r[2] for r in R))
    for r in sorted(R,key=lambda r:-r[2])[:45]: print(r[0],r[1],r[2],[(hex(a),s[:30]) for a,s in r[3]])
