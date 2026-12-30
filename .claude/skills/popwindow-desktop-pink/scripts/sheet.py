import sys,glob
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.jpg'));c=7;w,h=290,516
o=Image.new('RGB',(c*w,-(-len(f)//c)*h),'#555')
for i,p in enumerate(f):o.paste(Image.open(p).resize((w-6,h-6)),(i%c*w,i//c*h))
o.save(sys.argv[2])
