import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
e=Emu(46610)
B=0x80064278;ST=76;hp=int(sys.argv[1]) if len(sys.argv)>1 else 1
d=e.read(B,ST*48);n=0
for k in range(48):
    r=d[k*ST:(k+1)*ST];cls,fl=struct.unpack_from('<HH',r,4);cur=struct.unpack_from('<H',r,10)[0]
    if r[0:4]==b'\xff\xff\xff\xff' and fl&0x4000 and 0<cls and cur>0:
        e(cmd='write',addr='%x'%(B+k*ST+10),hex=struct.pack('<H',hp).hex());n+=1
print('enemies set',n)
