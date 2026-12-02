import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
e=Emu(46610)
r=b''.join(e.read(0x80000000+i,0x10000) for i in range(0,0x200000,0x10000))
open('work/ram.bin','wb').write(r)
