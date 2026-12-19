"""USB setup for X88 Community. No computer keys are installed by this program."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
from prepare import BASE, check, digest
BUILD='Rockchip/rk3328_box/rk3328_box:11/RP1A.201105.002/eng.foxluo.20210624.105237:userdebug/release-keys'
PORTABLE={'system':{'time_12_24':('12','24'),'sound_effects_enabled':('0','1'),'haptic_feedback_enabled':('0','1'),'font_scale':('0.85','1.0','1.15','1.3')},
          'global':{'auto_time_zone':('0','1'),'auto_time':('0','1')}}
DIRS=('Download','Documents','DCIM','Pictures','Movies','Music','Podcasts','Ringtones','Alarms','Notifications')
def adb(*args):
    return subprocess.check_output(['adb','-d',*map(str,args)],text=True,encoding='utf8',errors='replace').strip()
def sh(cmd):return adb('shell','-T',cmd)
def prop(k):return sh('getprop '+k)
def yes(msg):return input(msg+' [y/N] ').strip().lower()=='y'
def private():
    p=Path(input('Private transfer folder on this computer (outside this kit) > ').strip().strip('"')).expanduser().resolve()
    check(p!=BASE and BASE not in p.parents,'Keep private files outside this kit')
    return p
def manifest(folder):
    out={}
    for p in folder.rglob('*'):
        check(not p.is_symlink(),'Unexpected link')
        if p.is_file():out[p.relative_to(folder).as_posix()]=digest(p)
    return out
def capture():
    dest=private()
    dest.mkdir(mode=0o700)
    files=dest/'media'
    files.mkdir()
    settings={}
    for ns,items in PORTABLE.items():
        for k,allowed in items.items():
            v=sh('settings get '+ns+' '+k)
            if v in allowed: settings[k]=v
    (dest/'apps.txt').write_text(sh('pm list packages -3'),encoding='utf8')
    if yes('Copy standard shared media and download folders? May be large'):
        for name in DIRS:
            if sh('if [ -d /sdcard/'+name+' ]; then echo found; fi')=='found':
                print('Copying',name)
                adb('pull','/sdcard/'+name,files/name)
    (dest/'transfer.json').write_text(json.dumps({'files':manifest(files),'settings':settings},indent=2))
    print('Transfer saved. Check the files and app exports before flashing. A separate Multitool backup is required.')
def restore():
    dest=private()
    data=json.loads((dest/'transfer.json').read_text())
    files=dest/'media'
    check(files.is_dir() and not files.is_symlink() and manifest(files)==data['files'],'Transfer files changed')
    if data['files'] and yes('Restore shared files into a NEW folder without replacing existing files?'):
        target='/sdcard/X88-Restored-'+str(int(time.time()))
        sh('mkdir '+target)
        adb('push',files,target+'/')
        print('Browse',target+'/media','in your file manager. Move selected files into place manually.')
    for ns,items in PORTABLE.items():
        for k,allowed in items.items():
            v=data['settings'].get(k)
            if v in allowed and sh('settings get '+ns+' '+k)!=v and yes('Restore '+k+' = '+v+'?'):
                sh('settings put '+ns+' '+k+' '+v)
    print('Use apps.txt to reinstall apps from trusted sources. Import your own app exports separately.')
def clean(mode):
    script='/data/local/tmp/x88-community-'+os.urandom(8).hex()+'.sh'
    adb('push',BASE/'clean.sh',script)
    check(sh('sha256sum '+script).split()[0]==digest(BASE/'clean.sh'),'Transfer failed')
    print(sh('sh '+script+' '+mode))
def video():
    print('Select 1080p 50 Hz in Android Display first. Keep a known working recovery path.')
    mode=sh('su 0 cat /sys/kernel/debug/dri/0/summary')
    check('Display mode: 1920x1080p50' in mode,'HDMI output is not 1080p50. Skipping framebuffer change.')
    old=prop('persist.vendor.framebuffer.main')
    print('Current framebuffer',old)
    if old=='1920x1080@50':return
    check(old=='1920x1080@60','Unexpected resolution')
    if yes('Change 1080p60 framebuffer to 1080p50 at next reboot?'):
        sh('su 0 setprop persist.vendor.framebuffer.main 1920x1080@50')
        check(prop('persist.vendor.framebuffer.main')=='1920x1080@50','Setting did not stick')
def lan():
    print('Encrypted debugging allows deep device control. Use only on a trusted LAN. Never forward the port.')
    if not yes('Enable automatic encrypted debugging on this box?'):return
    check(prop('ro.adb.secure')=='1' and prop('sys.usb.config')=='adb','USB debugging and authentication required')
    check(sh('settings get global adb_enabled')=='1','Enable USB debugging first')
    check('service duskdelay /system/bin/sleep 8' in sh('cat /system/etc/init/hw/init.usb.rc'),'Missing delayed startup rule')
    check('5555' not in (prop('service.adb.tcp.port'),prop('persist.adb.tcp.port')),'Disable legacy TCP debugging first')
    print('Every Always allow approval will remain trusted until revoked. Review existing approvals first.')
    if yes('Prevent key expiry when the startup clock resets?'):
        sh('su 0 settings put global adb_allowed_connection_time 0')
        check(sh('settings get global adb_allowed_connection_time')=='0','Timeout change failed')
    sh('su 0 setprop persist.sys.dusk_tls 1')
    time.sleep(3)
    check(prop('persist.sys.dusk_tls')=='1','LAN preference not saved')
    print('Record this device name privately:',prop('persist.adb.wifi.guid'))
    print('TLS port',prop('service.adb.tls.port') or 'pending reboot')
def main():
    check(shutil.which('adb'),'Install the Android SDK Platform Tools first')
    model=prop('ro.product.model')
    print('USB target',model,prop('ro.build.version.release'))
    task=input('Choose save, restore, setup, check, undo-clean or lan-off > ').strip()
    if task=='save':
        check(yes('Save selected data from this USB device?'),'Cancelled')
        return capture()
    check(prop('ro.build.fingerprint')==BUILD and model=='X88pro10.r1.00.6330.xy.d4','Unsupported firmware')
    check(prop('ro.adb.secure')=='1','Install the verified card fixes first')
    if task=='restore':return restore()
    if task=='undo-clean':return clean('restore')
    if task=='lan-off':
        sh('su 0 setprop persist.sys.dusk_tls 0')
        sh('su 0 setprop persist.adb.tls_server.enable 0')
        if yes('Restore Android default approval timeout?'):sh('su 0 settings delete global adb_allowed_connection_time')
        return
    if task=='check':
        for k in ('ro.adb.secure','vendor.omx.vpu.switch','persist.vendor.framebuffer.main','persist.sys.dusk_tls','service.adb.tls.port','init.svc.duskdelay'):
            print(k,prop(k))
        print(sh('date; dumpsys display | grep -A1 mSupportedModes=; su 0 cat /sys/kernel/debug/dri/0/summary | grep "Display mode"'))
        return
    check(task=='setup','No changes')
    check(prop('vendor.omx.vpu.switch')=='2','Video patch missing')
    if yes('Set up 50 Hz for sports and television?'):video()
    if yes('Review optional cleanup?'):
        clean('preview')
        if yes('Disable listed apps for user 0 and turn off animations?'):clean('apply')
    if yes('Also remove the persistent StressTest for user 0, retaining data?'):
        if 'package:com.cghs.stresstest' in sh('pm list packages --user 0').splitlines():
            print(sh('pm uninstall -k --user 0 com.cghs.stresstest'))
    if yes('Disable the stock Gallery package monitor that can crash during installs?'):
        print(sh('su 0 pm disable --user 0 com.android.gallery3d/.app.PackagesMonitor'))
    if yes('Use automatic time with Google NTP over IPv4?'):
        print('Record old values',sh('settings get global ntp_server; settings get global auto_time'))
        sh('settings put global ntp_server 216.239.35.0; settings put global auto_time 1')
    if yes('Install or update Dusk Community, keeping its existing data?'):
        result=adb('install','-r',BASE/'Dusk.apk')
        check('Success' in result,result)
        if yes('Set Dusk Community as Home?'):
            print(sh('cmd package set-home-activity --user 0 local.dusk.community/.Home'))
    lan()
    if yes('Restart the box now?'):adb('reboot')
if __name__=='__main__':
    try:main()
    except (Exception,KeyboardInterrupt) as e:sys.exit('Stopped. Check the last step before continuing. '+str(e))
