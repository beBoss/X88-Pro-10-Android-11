import sys,struct,subprocess,hashlib,zlib,os,tempfile,gzip,re
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from payload import layout
M=1048576
def parse(f):
    f.seek(0);m=f.read(512)
    assert m[-2:]==b'\x55\xaa'
    parts=[struct.unpack_from('<II',m,454+16*i) for i in range(4)]
    f.seek(parts[1][0]*512);b=f.read(parts[1][1]*512)
    def get(entry):
        cluster,size=struct.unpack_from('<HI',entry,26)
        raw=b''
        while cluster<65528:
            assert cluster>=2 and len(raw)<=size
            off=57344+(cluster-2)*8192
            raw+=b[off:off+8192];cluster=struct.unpack_from('<H',b,8192+cluster*2)[0]
        assert len(raw)>=size
        return raw[:size]
    files={}
    for offset in range(40960,40960+16384,32):
        e=b[offset:offset+32]
        if not e[0]:break
        if e[11]==32:files[e[:11].decode()]=get(e)
    config=get(b[57344+1958*8192+96:][:32]).decode()
    assert m[440:444][::-1].hex()+'-03' in config
    assert files['X88     SH ']==P('menu.out').read_bytes()
    return files,parts,config
with open('X88-USB-Starter-microSD-0.2.img','rb') as f:
    stub,parts,cfg=parse(f)
    assert parts[0]==(0,0) and 'x88.sh usb;' in cfg
with open('X88-Android11-USB-0.2.img','rb') as usb:
    uf,up,uc=parse(usb)
    assert uf==stub and '/dev/sda2' in uc and 'x88.sh usb;' in uc
    usb.seek(148*M)
    h=hashlib.sha256()
    for i in range(4102):h.update(usb.read(M))
    assert h.hexdigest() in P('menu.out').read_text()
    print('USB payload and boot command passed')
with open('X88-Android11-microSD-0.2.img','rb') as f:
    files,parts,cfg=parse(f)
    assert files==stub and 'x88.sh sd;' in cfg
    assert parts==[(8704000,746944),(170560,131072),(32768,137792),(303104,8400896)]
    f.seek(parts[3][0]*512)
    sha=hashlib.sha256()
    for _ in range(4102):sha.update(f.read(M))
    assert sha.hexdigest() in P('menu.out').read_text()
    assert f.read(11)[3:]==b'NTFS    '
    print('All FAT16 file chains, boot configs, MBR, payload passed',flush=True)
def hdr(b):
    h=bytearray(b[:92]);crc=struct.unpack_from('<I',h,16)[0];h[16:20]=bytes(4)
    assert zlib.crc32(h)==crc
    return struct.unpack_from('<QQQQ16sQIII',h,24)
a=files['GPT     BIN'];b=files['TAIL    BIN'];table=a[1024:]
assert table==b[:-512] and hdr(a[512:])[8]==hdr(b[-512:])[8]==zlib.crc32(table)
assert hdr(a[512:])[:2]==(1,244277247) and hdr(b[-512:])[:2]==(244277247,1)
for i,(name,lba) in enumerate(layout):
    r=table[128*i:128*i+128]
    assert r[56:].decode('utf16').strip(chr(0))==name and struct.unpack_from('<Q',r,32)[0]==lba
print('Both GPT headers and all starts passed',flush=True)
with tempfile.TemporaryDirectory(dir='.') as temp:
    t=P(temp).resolve()
    for name,data in files.items():(t/(name[:8].strip()+'.'+name[8:].strip()).lower()).write_bytes(data)
    cal=hashlib.sha256(b'simulation only').digest()*(M//32)
    (t/'hdmi').write_bytes(cal)
    # Extract only the write routine. All targets are files under temp.
    src=P('menu.out').read_text()
    install=src[src.index('install(){'):src.index('echo "X88 COMMUNITY')].replace('/tmp/hdmi','"$C/hdmi"')
    assert '/dev/' not in install
    shell=r'''
set -eo pipefail
C="$1"; P="$PWD/payload"; D="$C/disk"; mode="$2"
hash(){ shasum -a 256 |cut -d' ' -f1; }
blockdev(){ true; }
pv(){ cat; }
part(){ /bin/dd if="$1" bs=1m skip="$2" count="$3" 2>/dev/null; }
dd(){
 local opts=()
 for o in "$@"; do case "$o" in
  status=none|iflag=fullblock) ;;
  conv=fsync,notrunc) opts+=(conv=notrunc);;
  bs=1M) opts+=(ibs=1m obs=1m);;
  *) opts+=("$o");;
 esac; done
 /bin/dd "${opts[@]}" 2>/dev/null
}
'''
    for mode in ['60','50']:
        with (t/'disk').open('wb') as disk:
            disk.truncate(125069950976);disk.seek(34816);disk.write(b'unchanged')
        if sys.platform!='darwin':shell=shell.split('blockdev(){')[0].split('hash(){')[0]+'blockdev(){ true; }\npv(){ cat; }\n'+src[src.index('hash(){'):src.index('finish(){')]
        subprocess.run(['/bin/bash','-c',shell+install+'\ninstall','test',str(t),mode],check=True)
        with (t/'disk').open('rb') as f:
            assert f.read(len(a))==a
            f.seek(-len(b),2); assert f.read()==b
            f.seek(34816);assert f.read(9)==b'unchanged'
            f.seek(973*M);assert f.read(M)==cal
            f.seek(369182*4096);assert ('1920x1080@'+mode).encode() in f.read(4096)
        print('Installation on sparse target, framebuffer '+mode+' passed',flush=True)
