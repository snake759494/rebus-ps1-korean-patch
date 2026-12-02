import sys,numpy as np
from PIL import Image
def vram(path):
    b=open(path,'rb').read();i=b.find(b'GPURAM[0][0]')+12
    n=int.from_bytes(b[i:i+4],'little');return np.frombuffer(b[i+4:i+4+n],'<u2').reshape(512,1024)
if __name__=='__main__':
    v=vram(sys.argv[1])
    r=((v&31)<<3).astype(np.uint8);g=(((v>>5)&31)<<3).astype(np.uint8);bb=(((v>>10)&31)<<3).astype(np.uint8)
    Image.fromarray(np.dstack([r,g,bb])).save(sys.argv[2])
def ram(path):
    b=open(path,'rb').read();i=b.find(b'MainRAM.data8')+13
    return b[i+4:i+4+0x200000]
