import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
e=Emu(46610)
# usage: e.py "run 600; tap start; shot a.png"
for c in ' '.join(sys.argv[1:]).split(';'):
    c=c.split()
    if not c: continue
    if c[0]=='run': e.run(int(c[1]))
    elif c[0]=='tap': e.tap(c[1],4,int(c[2]) if len(c)>2 else 30)
    elif c[0]=='shot': print(e.shot('work/shots/'+c[1]))
    elif c[0]=='save': print(e(cmd='save',path=os.path.abspath('work/'+c[1])))
    elif c[0]=='load': print(e(cmd='load',path=os.path.abspath('work/'+c[1])))
