"""Offline packer. Accept only the known RKFW file, never a device dump."""
from pathlib import Path
import os,sys,struct,shutil,subprocess as sp,hashlib
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parent/'kit'))
from prepare import patches,sha,check,BASE
M=1048576
layout=[('uboot',16384),('trust',24576),('misc',32768),('dtbo',40960),('vbmeta',49152),('boot',51200),('security',182272),('recovery',190464),('backup',387072),('cache',1173504),('metadata',1959936),('baseparameter',1992704),('logo',1994752),('super',2027520),('userdata',8400896)]
raw=[(16384,4585908,4194304),(24576,389556,4194304),(32768,8782260,49152),(40960,46059956,607),(49152,46062004,4096),(51200,8833460,37224448),(190464,46068148,44685312)]
def expand(f,out):
    f.seek(90755508)
    magic,maj,minor,h,c,bs,total,n,crc=struct.unpack('<I4H4I',f.read(28))
    check((magic,maj,h,c,bs,total)==(0xed26ff3a,1,28,12,4096,796672),'sparse header')
    for _ in range(n):
        kind,_,count,size=struct.unpack('<HHII',f.read(12))
        length=count*4096
        if kind==0xcac1 and size==length+12:
            while length:
                b=f.read(min(4*M,length))
                check(b,'premature end')
                out.write(b)
                length-=len(b)
        elif kind==0xcac2 and size==16:
            val=f.read(4)
            if val==bytes(4):out.seek(length,1)
            else:
                for _ in range(count):out.write(val*1024)
        elif kind==0xcac3 and size==12:out.seek(length,1)
        else:raise ValueError('sparse chunk')
    check(f.tell()==90755508+2073203700 and out.tell()==4102*M,'wrong image length')
    out.truncate()
def modify(name,offset,length,remove):
    image=Path(name+'.ext')
    with open('payload','rb') as f,image.open('xb') as out:
        f.seek(offset)
        for i in range(0,length,4*M):out.write(f.read(min(4*M,length-i)))
    # Clear the excluded APK data while still allocated, before adding Dusk.
    # Only this exact stock image is supported. No shared-block filesystems.
    with image.open('r+b') as rawfile:
        for path in remove:
            nums=sp.check_output(['debugfs','-R','blocks '+path,image],stderr=sp.DEVNULL).split()
            check(nums and all(0<int(n)<length//4096 for n in nums),'APK allocation')
            for n in nums:
                rawfile.seek(int(n)*4096)
                rawfile.write(bytes(4096))
    cmds=['rm '+p for p in remove]
    if name=='system':
        shutil.copyfile(BASE/'Dusk.apk','Dusk.apk')
        Path('selabel').write_bytes(b'u:object_r:system_file:s0\0')
        cmds+=['mkdir /system/app/DuskCommunity','write Dusk.apk /system/app/DuskCommunity/DuskCommunity.apk']
        for path,mode in [('/system/app/DuskCommunity','040755'),('/system/app/DuskCommunity/DuskCommunity.apk','0100644')]:
            cmds+=['sif '+path+' mode '+mode,'sif '+path+' uid 0','sif '+path+' gid 0','ea_set -f selabel '+path+' security.selinux']
    Path(name+'.cmd').write_text('\n'.join(cmds)+'\n')
    sp.run(['debugfs','-w','-f',name+'.cmd',image],check=True)
    sp.run(['e2fsck','-fn',image],check=True)
    def dbg(cmd):return sp.check_output(['debugfs','-R',cmd,image],stderr=sp.DEVNULL)
    for path in remove:check(not dbg('stat '+path).strip(),'still present '+path)
    if name=='system':
        check(dbg('cat /system/app/DuskCommunity/DuskCommunity.apk')==(BASE/'Dusk.apk').read_bytes(),'launcher')
        check(b'ro.adb.secure =1' in dbg('cat /system/build.prop'),'ADB')
        check(b'service duskdelay' in dbg('cat /system/etc/init/hw/init.usb.rc'),'LAN')
    with open('payload','r+b') as out,image.open('rb') as inp:
        out.seek(offset)
        shutil.copyfileobj(inp,out,4*M)
def build(fw):
    blocks=patches(fw)
    with fw.open('rb') as f,open('payload','xb') as out:
        for sector,pos,n in raw:
            f.seek(pos);out.seek(sector*512);out.write(f.read(n))
        out.seek(2027520*512)
        expand(f,out)
        for idx,b in zip([115742,116070,304373],blocks):
            out.seek(2027520*512+idx*4096);out.write(b)
    remove=['/system/app/'+p+'/'+p+'.apk' for p in ['Abupdate','RKDeviceTest','RKUpdateService','SkyKirinTest','SkyRocketFly','SkyReinstall','SkyReinstallKODI']]
    remove+=['/system/priv-app/'+p+'/'+p+'.apk' for p in ['StressTest','MediaCenter']]
    remove+=['/system/preinstall/'+p+'.apk' for p in ['AirPin_MINIX_v4.6.9','FilmOnLiveTV_v2.4.3','Netflix.4.16.1','airscreen_1.8.13','appstoreDAMS-1.2.31','stubApp']]
    modify('system',(2027520+2048)*512,2311000*512,remove)
    modify('product',(2027520+2707456)*512,1374936*512,['/priv-app/SkyIncloud/SkyIncloud.apk'])
    with open('payload','rb') as f:
        f.seek(2027520*512+115742*4096)
        check(f.read(4096)==blocks[0],'build properties changed')
    print('Firmware staged. No user partition included.')
if __name__=='__main__':build(Path(sys.argv[1]))
