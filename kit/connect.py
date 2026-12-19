"""Connect only to the owner's recorded TLS service on the home LAN."""
import ipaddress,subprocess,sys,re
def adb(*args):
    return subprocess.check_output(['adb',*args],text=True,timeout=12).strip()
def main():
    name=input('Exact device name recorded during LAN setup > ').strip()
    if not re.fullmatch(r'adb-[a-zA-Z0-9_.-]+',name):sys.exit('Invalid service name')
    entries=set()
    for line in adb('mdns','services').splitlines():
        parts=line.split()
        if len(parts)!=3 or parts[:2]!=[name,'_adb-tls-connect._tcp']:continue
        host,_,port=parts[2].rpartition(':')
        if not port.isdigit() or not 1024<=int(port)<=65535 or int(port)==5555:continue
        if any(ipaddress.ip_address(host) in ipaddress.ip_network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):
            entries.add(parts[2])
    if len(entries)!=1:sys.exit('No unique matching service. Wait a minute and check Ethernet.')
    endpoint=entries.pop()
    print(adb('connect',endpoint))
    try:
        values=adb('-s',endpoint,'shell','getprop persist.adb.wifi.guid; getprop ro.adb.secure; getprop service.adb.tls.port').splitlines()
        if values!=[name,'1',endpoint.split(':')[1]]:raise ValueError('Unexpected device or port')
    except Exception:
        adb('disconnect',endpoint)
        sys.exit('Could not verify the encrypted connection. Check USB approval.')
    print('Connected. Use adb -s',endpoint,'shell')
if __name__=='__main__':main()
