import sys,re,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import ko
T=os.path.join(H,'..','trans')
def load(fn):
    D={};k=None
    for l in open(fn,encoding='utf8').read().split('\n'):
        m=re.match(r'@(\d+)(?:\|(.*))?$',l)
        if m: k=int(m[1]); D[k]=[m[2] or '',[]]
        elif k is not None: D[k][1].append(l)
    return {k:(h,'\n'.join(b).strip('\n')) for k,(h,b) in D.items()}
if __name__=='__main__':
    n=sys.argv[1]; S=load(f'{T}/b{n}.txt'); K=load(f'{T}/k{n}.txt'); bad=0
    miss=[k for k in S if k not in K or not K[k][1].strip()]
    for k,(h,t) in K.items():
        if k not in S: print('없는 번호',k); bad+=1; continue
        w,l=map(int,S[k][0].split('|')[-1].split('x')); L=ko.wrap(t,w*16)
        e=[]
        if len(L)>l: e.append(f'넘침 {len(L)}/{l}줄(폭 {sum(ko.width(x) for x in L)}/{w*16*l}px)')
        j=re.findall('[ぁ-ヿ一-鿿、。！？　]',t)
        if j: e.append('일본어 '+''.join(j[:6]))
        if e: bad+=1; print(f'@{k}',*e)
    print(f'원문 {len(S)} 번역 {len(K)} 문제 {bad} 빠짐 {len(miss)}',miss[:20])
