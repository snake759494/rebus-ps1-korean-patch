"""save / apply raw sectors of chapter movies"""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Disc
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
CACHE=os.path.join(ROOT,'work','movies.cache')
def ranges(binp):
    d=Disc(binp)
    return [(l,(s+2047)//2048) for n,l,s,_,_ in d.walk() if re.match(r'/V/V[AB]\d\d(0A|1|1A)\.BIN',n)]
def save(binp):
    f=open(binp,'rb');o=open(CACHE,'wb')
    for l,n in ranges(binp):
        f.seek(l*2352);o.write(f.read(n*2352))
def apply(binp):
    if not os.path.exists(CACHE): return False
    f=open(binp,'r+b');c=open(CACHE,'rb')
    for l,n in ranges(binp):
        f.seek(l*2352);f.write(c.read(n*2352))
    return True
if __name__=='__main__': save(os.path.join(ROOT,'Rebus (Korean).bin'))
