import sys,glob
from PIL import Image
tag=sys.argv[1];f=sorted(glob.glob('work/shots/%s_*.png'%tag));c=4
o=Image.new('RGB',(175*c,120*((len(f)+c-1)//c)))
for i,n in enumerate(f): o.paste(Image.open(n).resize((175,120)),(175*(i%c),120*(i//c)))
o.save('work/shots/%s.png'%tag)
