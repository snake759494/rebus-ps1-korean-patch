import os,sys,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from iso import Disc
from cdecc import fix_sector_mode2form1
SEC=2352
class Writer:
    def __init__(s,src,dst):
        shutil.copyfile(src,dst);s.f=open(dst,'r+b');s.d=Disc(src)
        s.files={n:(l,sz) for n,l,sz,_,_ in s.d.walk()}
    def put(s,name,data):
        lba,sz=s.files[name]
        assert len(data)==sz,(name,len(data),sz)
        orig=s.d.readfile(lba,sz)
        for i in range(0,sz,2048):
            if data[i:i+2048]==orig[i:i+2048]: continue
            k=lba+i//2048;s.f.seek(k*SEC);sec=bytearray(s.f.read(SEC))
            chunk=data[i:i+2048];sec[24:24+len(chunk)]=chunk
            fix_sector_mode2form1(sec);s.f.seek(k*SEC);s.f.write(sec)
    def close(s): s.f.close()
