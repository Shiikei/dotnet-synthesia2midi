# decale.py (2026-12-23, v2.6) : applique au MIDI le decalage constant donne par contact.py (translation, durees intactes, Grand Piano)
#   python3 decale.py <entree.mid> <sortie.mid> <decalage en ms>
import sys,struct
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from noter import midi
def vlq(x):
    r=[x&127];x>>=7
    while x:r.insert(0,(x&127)|128);x>>=7
    return bytes(r)
def ecrit(L,S,o=0.):                           # L : (debut s, duree s, hauteur) ; o : decalage en s
    ev=[]
    for t,d,p in L:a=int(round(max(0.,t+o)*960));ev+=[(a,1,p),(max(a+1,int(round((t+o+d)*960))),0,p)]
    ev.sort(key=lambda e:(e[0],e[1]));k=b'\x00\xff\x51\x03\x07\xa1\x20\x00\xff\x03\x0bGrand Piano\x00\xc0\x00';z=0
    for t,y,p in ev:k+=vlq(t-z)+bytes([0x90,p,80 if y else 0]);z=t
    k+=b'\x00\xff\x2f\x00';open(S,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(k))+k)
if __name__=='__main__':L=midi(sys.argv[1]);ecrit(L,sys.argv[2],float(sys.argv[3])/1000);print(len(L),'notes, decalage',sys.argv[3],'ms')
