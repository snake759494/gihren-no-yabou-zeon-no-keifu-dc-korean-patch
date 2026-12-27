import struct,sys,collections
def leafs(b,p='',o=0):
    """MRG 트리 -> [(경로,오프셋,데이터)]"""
    if b[:4]==b'MRG\0':
        sz,n,t=struct.unpack_from('<III',b,4)
        if n<4096 and t+0<=len(b):
            O=list(struct.unpack_from(f'<{n}I',b,12))
            # 오프셋은 각 항목위치 기준 여부 확인용
            return [('MRG',o,sz,n,O)]
    return [(b[:4],o,len(b))]
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=open(f,'rb').read(); print(f,len(b),leafs(b)); print(b[:96].hex(' '))
