import sys,os,struct,shutil;sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
from cdecc import fix_sector_mode2form1
src='Rebus (Korean).bin';dst='work/debug.bin'
shutil.copyfile(src,dst)
d=Disc(src);f={n:(l,s) for n,l,s,_,_ in d.walk()}
fl,fs=f['/FILEPOS.DAT'];fp=bytearray(d.readfile(fl,fs))
fp[4*8:4*8+8]=fp[9*8:9*8+8]
h=open(dst,'r+b')
for i in range(0,len(fp),2048):
    h.seek((fl+i//2048)*2352);sec=bytearray(h.read(2352));c=fp[i:i+2048];sec[24:24+len(c)]=c;fix_sector_mode2form1(sec);h.seek((fl+i//2048)*2352);h.write(sec)
print('ok')
