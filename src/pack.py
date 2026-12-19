"""Build FAT16 boot menus and GPT from public layout constants. No device dumps."""
import hashlib,struct,zlib,uuid,sys,subprocess,shutil,lzma
from pathlib import Path
from payload import layout,M,src,sha,check
N=244277248
OLD=[16384,24576,32768,40960,43008,75776,141312,149504,157696,190464,192512,258048,389120,421888,946176,5140480,5173248,5566464,5697536,5698560,5702656,N-33]
def guid(n):return uuid.uuid5(uuid.NAMESPACE_URL,'x88community/0.2/'+n).bytes_le
def gpt():
    table=bytearray(16384)
    for i,(label,lba) in enumerate(layout):
        last=layout[i+1][1]-1 if i<14 else N-65
        struct.pack_into('<16s16sQQQ72s',table,i*128,guid('type-'+label),guid(label),lba,last,0,label.encode('utf-16le'))
    def head(a,b,c):
        buf=bytearray(512)
        struct.pack_into('<8sIIII4Q16sQIII',buf,0,b'EFI PART',65536,92,0,0,a,b,34,N-34,guid('disk'),c,128,128,zlib.crc32(table))
        struct.pack_into('<I',buf,16,zlib.crc32(buf[:92]))
        return buf
    m=bytearray(512)
    struct.pack_into('<8BII',m,446,0,0,2,0,238,255,255,255,1,N-1)
    m[-2:]=b'\x55\xaa'
    return m+head(1,N-1,2)+table,table+head(N-1,1,N-33)
def region(offset,size,patch=None):
    h=hashlib.sha256()
    with open('payload','rb') as f:
        f.seek(offset*M)
        for i in range(offset,offset+size):
            data=f.read(M)
            check(len(data)==M,'short read')
            if patch and i==1442:
                p=369182*4096-i*M
                data=data[:p]+patch+data[p+4096:]
            h.update(data)
    return h.hexdigest()
def records():
    front,back=gpt()
    with open('payload','rb') as f:
        f.seek(369182*4096);a=f.read(4096)
    b=a.replace(b'persist.vendor.framebuffer.main=1920x1080@60',b'persist.vendor.framebuffer.main=1920x1080@50')
    check(b!=a and len(b)==4096,'framebuffer')
    menu=(src/'menu.sh').read_text()
    for n,h in dict(GPT=sha(front),TAIL=sha(back),PAYLOAD=region(0,4102),FRONT=region(8,965),VIDEO60=region(974,3128),VIDEO50=region(974,3128,b),OPT50=sha(b),LAYOUT=' '.join(f'{i+1}:{l}:{r-l}' for i,(l,r) in enumerate(zip(OLD,OLD[1:])))).items():
        menu=menu.replace('@'+n+'@',h)
    check('@' not in menu,'unresolved token')
    Path('menu.out').write_text(menu)
    return [('X88     SH ',menu.encode()),('GPT     BIN',front),('TAIL    BIN',back),('OPT50   BIN',b)]
def fat(d,items,starter,direct):
    check(d[54:62].rstrip()==b'FAT16' and d[13]==16,'wrong FAT')
    if starter:d[39:43]=bytes.fromhex('3783adcc')
    def cluster(i):return 57344+8192*(i-2)
    off=cluster(1963)
    orig=d[off:off+170]
    check(sha(orig)=='798a35a9e1c173e440282a466b4cebccfa89a453242d0aabcdd68d400c35caeb','bad config')
    if starter:orig=orig.replace(b'CCAD-8336',b'CCAD-8337').replace(b'30344cc3-03',b'30344cc4-03')
    mode='usb' if starter or direct else 'sd'
    cmd='init=/bin/bash -- -c "/bin/mount -t vfat -o ro /dev/mmcblk0p2 /mnt && /bin/cp /mnt/x88.sh /dev/x88.sh && exec /bin/bash /dev/x88.sh '+mode+'; while true; do /bin/sleep 600; done"'
    if direct:cmd=cmd.replace('/dev/mmcblk0p2','/dev/sda2')
    cfg=orig.rstrip()+b' '+cmd.encode()+b'\n'
    d[off:off+len(cfg)]=cfg
    struct.pack_into('<I',d,cluster(1960)+3*32+28,len(cfg))
    nxt=1964
    for i,(name,data) in enumerate(items):
        ent=40960+(8+i)*32
        check(d[ent]==0 and len(name)==11,'root directory')
        num=(len(data)+8191)//8192
        struct.pack_into('<11sB',d,ent,name.encode(),32)
        struct.pack_into('<HHHI',d,ent+22,0,0x5821,nxt,len(data))
        for k in range(nxt,nxt+num):
            for p in [8192,24576]:
                check(d[p+2*k:p+2*k+2]==b'\0\0','occupied cluster')
                struct.pack_into('<H',d,p+2*k,65535 if k==nxt+num-1 else k+1)
        d[cluster(nxt):cluster(nxt)+len(data)]=data
        nxt+=num
    return d
def pack(source):
    data=Path(source).read_bytes()
    if data.startswith(b'\xfd7zXZ'):data=lzma.decompress(data)
    check(sha(data)=='dc0b4b5922276cb3d55981a394a483f9320ab5a2ca025a62f3fde08aa4aeab06','wrong Multitool')
    items=records()
    for starter,direct,name in [(True,False,'USB-Starter-microSD'),(False,False,'Android11-microSD'),(False,True,'Android11-USB')]:
        first=bytearray(data[:301632*512])
        first[170560*512:]=fat(first[170560*512:],items,starter,direct)
        if starter:
            first[440:444]=bytes.fromhex('c44c3430')
            first[446:462]=bytes(16)
        else:
            struct.pack_into('<I',first,446+8,8704000)
            struct.pack_into('<8BII',first,494,0,254,255,255,218,254,255,255,303104,8400896)
        target=Path('X88-'+name+'-0.2.img')
        with target.open('wb') as out:
            out.write(first)
            if not starter:
                out.seek(303104*512)
                with open('payload','rb') as f:shutil.copyfileobj(f,out,4*M)
                check(out.tell()==8704000*512,'unexpected end')
                nt=bytearray(data[301632*512:])
                for p in [0,len(nt)-512]:
                    if nt[p+3:p+11]==b'NTFS    ':struct.pack_into('<I',nt,p+28,8704000)
                out.write(nt)
        print(target,target.stat().st_size)
if __name__=='__main__':pack(sys.argv[1])
