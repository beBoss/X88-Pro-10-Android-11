"""Read-only firmware verification and patch generation."""
import hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok:raise ValueError(msg)
FW='7bf7b947ac09f994290134f55839e067e407fa54fcbe8d6e8f0ee3064fd36153'
CFG='798a35a9e1c173e440282a466b4cebccfa89a453242d0aabcdd68d400c35caeb'
STOCK=['b2af9bb1917659ebeba85d82936cc626fa818fd0487918709d7f499ca4d5b778','b749128cf593b7560e44bfa29d1f63200af566b84b9a81f7767fae89b6cbc00a','0956493dc46176decf25cab22c3607e0e6c08c66a9f0210f3dde981989016861']
FINAL=['331ef9f8b4de8d0dc4a776792169c63ae71ea163f602660f04fcfe72cedc63f5','a6e2011961bd95466b5c79bde87aa9e3f66fa454bee60f58f0f698723524321d','204a941c41a92a43859988a545c4972cdd367e7588cdb9df9699c273262367c0']
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4194304),b''):h.update(b)
    return h.hexdigest()
def patches(fw):
    check(digest(fw)==FW,'Wrong firmware. Do not flash.')
    blocks=[]
    with fw.open('rb') as f:
        for off in (563877336,565220824,1325232028):
            f.seek(off)
            blocks.append(f.read(4096))
    check(list(map(sha,blocks))==STOCK,'Unexpected stock blocks')
    a,b,c=blocks
    a=a[:3307]+b'1'+a[3308:]
    rest=b''.join(line for line in b[510:1722].splitlines(True) if not line.startswith(b'#'))
    part=(BASE/'delay.rc').read_bytes()+rest.rstrip().replace(b'    ',b'  ')+b'\n\n'
    b=b[:510]+part.ljust(1211,b' ')+b'\n'+b[1722:]
    v=b'vendor.omx.vpu.switch=2\n#------'
    c=c[:329]+v+c[329+len(v):]
    check(list(map(sha,[a,b,c]))==FINAL,'Patch self-check failed')
    return [a,b,c]
