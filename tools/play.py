"""python tools/play.py "st w2 s a w1 s ..."  : 버튼/대기/캡처(s)를 이어 하고 모음 그림 cap/g.png 생성"""
import sys,os,glob,time; sys.path.insert(0,'tools'); import fc; from PIL import Image
S=[]; os.makedirs('cap/g',exist_ok=True); [os.remove(f) for f in glob.glob('cap/g/*')]
for t in ' '.join(sys.argv[1:]).split():
    r=1
    if '*' in t: t,r=t.split('*'); r=int(r)
    for _ in range(r):
        if t[0]=='w' and t[1:].replace('.','').isdigit(): time.sleep(float(t[1:]))
        elif t=='s': p=f'cap/g/{len(S):02d}.png'; fc.shot(os.path.abspath(p)); S.append(p)
        elif t=='ff': fc.run(['ff'])
        elif t[:5]=='save:': fc.save(t[5:])
        elif t[:5]=='load:': fc.loadst(t[5:]); time.sleep(.5)
        else: fc.press(t); time.sleep(.35)
if S:
    c=2 if len(S)<=4 else 3 if len(S)<=9 else 4; w=640 if c<4 else 480; h=w*3//4; G=Image.new('RGB',(c*(w+4),-(-len(S)//c)*(h+4)))
    for i,f in enumerate(S): 
        if os.path.exists(f): G.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(i%c*(w+4),i//c*(h+4)))
    G.save('cap/g.png')
