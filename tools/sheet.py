import sys; from PIL import Image
out,c=sys.argv[1],int(sys.argv[2]); L=sys.argv[3:]; I=[Image.open(x).convert('RGB') for x in L]; w,h=480,360
O=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for i,x in enumerate(I): O.paste(x.resize((w-2,h-2),Image.LANCZOS),(i%c*w,i//c*h))
O.save(out)
