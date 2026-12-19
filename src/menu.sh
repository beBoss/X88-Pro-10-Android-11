#!/bin/bash
# Offline Multitool init. Read-only checks until an explicit, typed choice.
export PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C
set -o pipefail
cd /
D=/dev/mmcblk2
C=/mnt
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /tmp
mount -t tmpfs tmpfs /run
exec </dev/tty1 >/dev/tty1 2>&1
echo 1 >/proc/sys/kernel/printk
hash(){ sha256sum | cut -d' ' -f1; }
part(){ dd if="$1" bs=1M skip="$2" count="$3" status=none; }
finish(){
 sync
 if mountpoint -q /tmp/store; then umount /tmp/store || { echo "Backup volume busy. Do not unplug."; while true; do sleep 600; done; }; fi
 umount /mnt || echo "Read-only boot volume busy."
 echo "$1"
 while true; do sleep 600; done
}
stop(){ finish "STOP $1. No further writes. See RECOVERY. Do not boot internal storage if a write failed."; }
ask(){ local r; echo "Type $1 and press Enter. Any other entry cancels."; IFS= read -r r && [[ $r == "$1" ]] || finish "Cancelled. Power off and remove media."; }
hw(){
 [[ $(cat /sys/block/mmcblk2/device/name) == DA4128 && $(cat /sys/block/mmcblk2/size) == 244277248 ]] || return 1
 [[ $(cat /sys/block/mmcblk2/queue/logical_block_size) == 512 && -b $D ]] || return 1
 [[ $(cat /sys/block/mmcblk2/device/cid) =~ ^[a-fA-F0-9]{32}$ ]] || return 1
 ! grep -q mmcblk2 /proc/mounts
}
sourcecheck(){
 [[ -b $S && -b $A && -b $P && $(cat /sys/class/block/${P##*/}/start) == 303104 && $(cat /sys/class/block/${P##*/}/size) == 8400896 ]] || return 1
 [[ $(cat /sys/class/block/${A##*/}/start) == 8704000 ]] || return 1
 [[ $(dd if="$A" bs=1 skip=72 count=8 status=none | od -An -tx1 | tr -d ' ') == 2ecf0c1f9ce84431 ]] || return 1
 [[ $(dd if="$S" bs=1 skip=440 count=4 status=none | od -An -tx1 | tr -d ' ') == c34c3430 ]] || return 1
 echo "Checking 4 GB Android payload. Please wait."
 [[ $(part "$P" 0 4102 | hash) == @PAYLOAD@ ]] || return 1
 [[ $(hash <"$C/gpt.bin") == @GPT@ && $(hash <"$C/tail.bin") == @TAIL@ ]] || return 1
}
inspect9(){
 local i spec
 for spec in @LAYOUT@; do
  IFS=: read -r i start length <<< "$spec"
  [[ $(cat /sys/class/block/mmcblk2p$i/start) == "$start" && $(cat /sys/class/block/mmcblk2p$i/size) == "$length" ]] || return 1
 done
 [[ ! -e /sys/class/block/mmcblk2p22 ]] || return 1
 [[ $(dd if="$D" bs=512 skip=68 count=56 status=none|hash) == 521e386474f13d1aa28fa290d3eba437d3e9c78a459f9399a5d4cd484f8085e6 ]] || return 1
 [[ $(dd if="$D" bs=512 skip=124 count=144 status=none|hash) == 74ec6e994c3664bbd9e532e1846d4b33d10a7092b70400a58d86815f4dbbcc41 ]] || return 1
 part "$D" 20 1 >/tmp/hdmi || return 1
 [[ $(stat -c %s /tmp/hdmi) == 1048576 ]] || return 1
 for i in 352 524640; do
  [[ $(od -An -tx1 -j "$i" -N10 /tmp/hdmi|tr -d ' ') == 48444d492d412c545600 ]] || return 1
 done
}
storage(){
 local disk=${S##*/} target=${A##*/} old
 [[ $(cat /sys/block/$disk/size) -gt 16000000 ]] || return 1
 old=$(cat /sys/class/block/$target/size)
 if [[ $old == 746944 ]]; then
  [[ $1 == new ]] || return 1
  echo "Expanding backup space on installer media only."
  parted -s "$S" resizepart 1 100% || return 1
  partx -u --nr 1 "$S" || true
  [[ $(cat /sys/class/block/$target/start) == 8704000 && $(cat /sys/class/block/$target/size) -gt 746944 ]] || return 1
  ntfsresize -f "$A" </dev/null || return 1
 fi
 mkdir -p /tmp/store || return 1
 ntfs-3g "$A" /tmp/store -o big_writes || return 1
 mountpoint -q /tmp/store || return 1
}
save(){
 mkdir -p /tmp/store/backups || return 1
 [[ ! -e $B && ! -e $B.partial && ! -e $B.sha && ! -e $B.cid ]] || return 1
 echo "Backing up the entire eMMC. This can take hours."
 cat /sys/block/mmcblk2/device/cid >"$B.cid" || return 1
 pv -s 125069950976 "$D" | pigz -1 -p 2 >"$B.partial" || return 1
 sync
 echo "Checking the backup against the original. Keep power connected."
 local a b
 a=$(pv -s 125069950976 "$D"|hash) || return 1
 b=$(pigz -dc "$B.partial" | pv -s 125069950976 | hash) || return 1
 [[ $a == "$b" && ${#a} == 64 ]] || return 1
 echo "$a" >"$B.sha" && mv "$B.partial" "$B" && sync
}
saved(){
 storage old || stop 41
 cmp -s /sys/block/mmcblk2/device/cid "$B.cid" || stop 42
 [[ -f $B && -f $B.sha ]] || stop 43
 local h
 h=$(pigz -dc "$B" | pv -s 125069950976 | hash) || stop 44
 [[ ${#h} == 64 && $h == "$(cat "$B.sha")" ]] || stop 45
 BACKUP_HASH=$h
}
restore(){
 saved
 echo "Restore the previous eMMC contents? All changes since backup will be lost."
 ask RESTORE
 hw || stop 46
 pigz -dc "$B" | pv -s 125069950976 | dd of="$D" bs=1M iflag=fullblock conv=fsync,notrunc status=none || stop 47
 blockdev --flushbufs "$D" || stop 48
 [[ $(hash <"$D") == "$BACKUP_HASH" ]] || stop 49
 finish "RESTORE VERIFIED. Disconnect power and remove media."
}
install(){
 echo "Writing Android. Do not interrupt."
 part "$P" 8 4094 | pv -s 4292870144 | dd of="$D" bs=1M seek=8 iflag=fullblock conv=fsync,notrunc status=none || return 1
 dd if=/tmp/hdmi of="$D" bs=1M seek=973 conv=fsync,notrunc status=none || return 1
 if [[ $mode == 50 ]]; then
  dd if="$C/opt50.bin" of="$D" bs=4096 seek=369182 conv=fsync,notrunc status=none || return 1
 fi
 blockdev --flushbufs "$D" || return 1
 [[ $(part "$D" 8 965|hash) == @FRONT@ && $(part "$D" 973 1|hash) == "$(hash </tmp/hdmi)" ]] || return 1
 if [[ $mode == 50 ]]; then expected=@VIDEO50@; else expected=@VIDEO60@; fi
 [[ $(part "$D" 974 3128|hash) == "$expected" ]] || return 1
 dd if="$C/tail.bin" of="$D" bs=512 seek=244277215 conv=fsync,notrunc status=none || return 1
 dd if="$C/gpt.bin" of="$D" bs=512 count=34 conv=fsync,notrunc status=none || return 1
 blockdev --flushbufs "$D" || return 1
 [[ $(dd if="$D" bs=512 count=34 status=none|hash) == @GPT@ && $(dd if="$D" bs=512 skip=244277215 count=33 status=none|hash) == @TAIL@ ]]
}
echo "X88 COMMUNITY • LAB PREVIEW • X88 PRO-B-RK3318-D4 V1.1 • 4/128 GB • SP6330"
echo "Use a USB keyboard. No automatic installation."
if [[ $1 == usb ]]; then
 S=/dev/sda; P=/dev/sda4; A=/dev/sda1
 echo "USB stick mode. Disconnect other storage."
 sleep 6
 [[ ! -e /dev/sdb && $(readlink -f /sys/block/sda) == */usb* ]] || stop 11
else
 S=/dev/mmcblk0; P=/dev/mmcblk0p4; A=/dev/mmcblk0p1
 [[ $(cat /sys/block/mmcblk0/device/type) == SD ]] || stop 12
fi
B=/tmp/store/backups/x88-before.gz
hw || stop 13
echo "CHECK = read-only test    BACKUP = save, then offer upgrade    RESUME = use verified backup    RECOVER = restore"
IFS= read -r choice || stop 14
case "$choice" in
 CHECK|BACKUP|RESUME|RECOVER) ;;
 *) finish "Cancelled. Power off and remove media.";;
esac
sourcecheck || stop 15
if [[ $choice == RECOVER ]]; then restore; fi
inspect9 || stop 16
echo "Android 9 layout, loader, payload and both display markers passed."
if [[ $choice == CHECK ]]; then finish "CHECK PASSED. No changes. Disconnect power and remove media."; fi
echo "Verify board revision, wireless chip and ownership. Export your data first."
echo "Backup grows the last partition on the installer drive. Keep a separate backup."
ask D4-V1.1
if [[ $choice == RESUME ]]; then
 saved
 echo "Checking that internal storage still matches the backup."
 [[ $(hash <"$D") == "$BACKUP_HASH" ]] || stop 28
else
 storage new || stop 21
 save || stop 22
fi
echo "Backup verified. Install Android 11? This ERASES apps, accounts and settings."
echo "Press Enter to stop and copy the backup to a computer first. Use RESUME on next boot."
echo "INSTALL for the stock framebuffer. INSTALL50 only for matching 1080p50 HDMI."
IFS= read -r reply || stop 23
case "$reply" in
 INSTALL) mode=60;;
 INSTALL50)
  [[ $(od -An -tu4 -N40 /tmp/hdmi|tr -s '[:space:]' ' ') == *"11 148500 1920 2448 2492 2640 1080 1084 1089 1125 "* ]] || stop 24
  [[ $(hash <"$C/opt50.bin") == @OPT50@ ]] || stop 25
  mode=50;;
 *) finish "No installation. Backup saved. Disconnect power and remove media.";;
esac
hw && inspect9 && sourcecheck || stop 26
sync
umount /tmp/store || stop 27
install || stop 31
finish "INSTALL VERIFIED. Disconnect power. Remove installer media. Boot normally."
