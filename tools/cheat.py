import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
e=Emu(46610)
BASE=0x800643fe;ST=0xe4
def dump(n=40):
    out=[]
    for k in range(-2,n):
        a=BASE+k*ST;d=e.read(a-8,16)
        out.append((k,hex(a),d.hex()))
    return out
if __name__=='__main__':
    for x in dump(): print(*x)
