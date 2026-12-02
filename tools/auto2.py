"""Auto-advance: tap A through scenes; in battle use debug 'force clear'; in deployment choose battle start.
usage: auto2.py N tag [shot_every]"""
import sys,os,hashlib;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image
from emu import Emu
e=Emu(46610)
n=int(sys.argv[1]);tag=sys.argv[2];k=int(sys.argv[3]) if len(sys.argv)>3 else 8
TMP='work/shots/_cur.png'
def grab():
    e.shot(TMP);return np.array(Image.open(TMP).convert('RGB')).astype(int)
TT=np.load('work/tpl_turn.npy');TE=np.load('work/tpl_ep.npy')
iou=lambda p,q:(p&q).sum()/max(1,(p|q).sum())
def turn(a):
    r=a[28:50,30:80];return iou(TT,(r[...,0]>150)&(r[...,1]<90)&(r[...,2]<80))>0.4
def ep(a):
    r=a[180:196,148:305];return iou(TE,(r[...,0]>180)&(r[...,1]>140)&(r[...,2]<90))>0.4
TH=np.load('work/tpl_hp.npy')
def hp(a):
    r=a[48:68,212:250];return iou(TH,(r[...,0]>180)&(r[...,1]>140)&(r[...,2]<100))>0.5
def ext(a):
    r=a[120:150];t=(r[...,0]>150)&(r[...,1]>100)&(r[...,1]<190)&(r[...,2]<120)&(r[...,0]-r[...,2]>60)
    c=np.nonzero(t.sum(0)>4)[0];return t.sum()>1200 and len(c) and c.max()-c.min()>170
def force():
    e(cmd='write',addr='80054474',hex='01')
    for mv in ('up,up','down,down','left,left','right,right','up,up,up,left'):
        seq('b,w20,b,w20,'+mv+',a,w40')
        if ext(grab()):
            seq('left,w10');return True
    seq('b,w20,b,w20');return False
def seq(s):
    for c in s.split(','):
        c=c.strip()
        if c.startswith('w'): e.run(int(c[1:]))
        else: e.tap(c,6,25)
prev=None;same=0;log=[];dep=0
for i in range(n):
    a=grab()
    if not (turn(a) or hp(a)):
        e.tap('a',4,40);a=grab()
    h=hashlib.md5(a.tobytes()).hexdigest()
    same=same+1 if h==prev else 0;prev=h
    if ep(a):
        e(cmd='save',path=os.path.abspath('work/ep_%s.state'%tag));log.append(('ep',i));break
    if turn(a):
        if os.environ.get('STOPB'): e(cmd='save',path=os.path.abspath('work/stopb.state'));log.append(('stopb',i));break
        if not force(): log.append(('fcfail',i));continue
        Image.fromarray(grab().astype(np.uint8)).save('work/shots/%s_%03d_fc.png'%(tag,i))
        seq('a,w150');log.append(('fc',i));dep=0
    elif hp(a) or same>=5:
        seq('b,w40')
        if hp(grab()): seq('b,w40')
        seq('right,w10,a,w200');dep+=1;same=0;log.append(('dep',i))
    if i%k==k-1: Image.fromarray(a.astype(np.uint8)).save('work/shots/%s_%03d.png'%(tag,i))
print(log)
