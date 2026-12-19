# Installation and recovery · 0.2 hardware preview

[Back up first](#protect-settings-before-upgrading) · [Mac](#mac) · [Windows](#windows) · [Start the box](#write-and-test) · [Recovery](#recovery)

**This preview wipes the box.** The packaged installer and recovery have only been tested in simulation. Read the hardware and backup sections before preparing media.

## Check the hardware

This installer is for the original Android 9 layout on **X88 PRO-B-RK3318-D4 V1.1**, RK3318, SP6330, 4 GB RAM, DA4128 128 GB eMMC. The board revision and Wi-Fi chip must be checked physically. The case name is insufficient. A different board, memory, partition layout or loader can prevent startup. Do not edit out checks or use the installer for a working Android 11 installation.

Test on a spare unit. You need a known working independent recovery path, a USB keyboard, reliable power and HDMI. No PC cable is used during installation. Never connect normal power and a power-carrying host USB cable together. Keep Ethernet and Wi-Fi disconnected until you have checked the system. This 2021 third-party firmware contains root, a November 2020 security patch and permissive SELinux. Avoid sensitive accounts.

## Protect settings before upgrading

The new layout moves the system, display and data partitions. The original Android recovery runs its wipe routine after migration. Personal files and preferences are not automatically transferred. Export anything important through each app, copy it to a computer and open the files to verify them. Remove accounts using the Android UI before migration. Keep any passwords and proof of ownership available.

For optional file transfer, install Python 3 and [Android Platform Tools](https://developer.android.com/tools/releases/platform-tools). Connect one authorized USB device, run `python3 kit/setup_tv.py` and choose **save**. Windows users can substitute `py -3`. The tool saves a package list, selected preferences and optional shared folders outside this kit. Verify exports separately. It cannot migrate private app databases, DRM, passwords, Wi-Fi or plugin settings automatically. If you cannot afford to lose a setting and lack a tested export, stop.

**Make an independent full backup first.** Use a separate [RK3318 Multitool](https://forum.armbian.com/topic/26978-csc-armbian-for-rk3318rk3328-tv-box-boards/) card. Boot it from a powered-off box, choose Backup flash and select the DA4128 internal eMMC. Shut down after completion and copy the .gz from MULTITOOL/backups onto your computer. Check the two SHA-256 values match and test the gzip stream. Keep it separate. A backup of the eMMC user area excludes hardware boot areas and RPMB. Do not reuse the only backup card as installer media.

## Choose one route

| Route | Main installer and backup drive | Other media |
| --- | --- | --- |
| microSD, preferred | X88-Android11-microSD-0.2.img.xz | None |
| USB stick | X88-Android11-USB-0.2.img.xz | X88-USB-Starter-microSD-0.2.img.xz on a blank microSD |
| Direct USB, experimental | Same USB image | Only for a bootloader already able to boot USB storage |

Use a blank 256 GB main drive with 512-byte logical sectors for room to back up a full 128 GB eMMC. Smaller drives may run out of space. The starter needs at least 256 MB. A USB stick is different from a PC flashing cable. On stock boxes, USB storage detection and USB boot are uncertain. The [Multitool maintainer reported no direct RK3318 USB boot](https://forum.armbian.com/topic/26978-csc-armbian-for-rk3318rk3328-tv-box-boards/page/53/). Use the starter if the normal Android home screen appears. If CHECK cannot see the stick, switch to the microSD route. Do not erase the internal loader to force USB boot.

## Prepare the installer

Complete the [independent backup](#protect-settings-before-upgrading) first. Put the [microSD installer](https://github.com/beBoss/X88-Pro-10-Android-11/releases/download/v0.2.0-preview/X88-Android11-microSD-0.2.img.xz) in Downloads. Keep its original name and allow 5 GB free on the computer. The source code ZIP is optional and cannot be flashed.

The commands below check the compressed download. Compare all 64 characters against the matching filename in [SHA256SUMS](SHA256SUMS). Uppercase and lowercase are equivalent. **If they differ, stop and download again.**

### Mac

First [check the hardware](#check-the-hardware), [back up the box](#protect-settings-before-upgrading) and [download the installer](#prepare-the-installer).

1. Open **Terminal** with Command + Space. Paste this command and press Return.

   ```sh
   shasum -a 256 "$HOME/Downloads/X88-Android11-microSD-0.2.img.xz"
   ```

2. Compare the result with [SHA256SUMS](SHA256SUMS). If it differs, stop. If it matches, open the `.img.xz` in [Keka](https://www.keka.io/en/) to extract the `.img`. Leave the resulting image unopened.
3. Download [balenaEtcher](https://etcher.balena.io/) for **Apple Silicon** (M-series) or **Intel**. Check Apple menu → About This Mac if unsure. Continue to [Flash the card](#flash-the-card).

### Windows

First [check the hardware](#check-the-hardware), [back up the box](#protect-settings-before-upgrading) and [download the installer](#prepare-the-installer).

1. Open Downloads in File Explorer. Click the address bar, type `powershell` and press Enter. Run this [checksum command](https://learn.microsoft.com/powershell/module/microsoft.powershell.utility/get-filehash).

   ```powershell
   (Get-FileHash -Algorithm SHA256 -LiteralPath '.\X88-Android11-microSD-0.2.img.xz').Hash
   ```

2. Compare the result with [SHA256SUMS](SHA256SUMS). If it differs, stop. If it matches, install [7-Zip](https://www.7-zip.org/). Right-click the `.img.xz` → **7-Zip → Extract Here**. On Windows 11, choose **Show more options** if needed. Leave the resulting `.img` unopened.
3. Download [balenaEtcher for Windows](https://etcher.balena.io/) and continue below.

### Flash the card

1. Disconnect the backup card and other external drives. Insert the blank **256 GB microSD** into your computer’s card reader.
2. Open Etcher → **Flash from file** → choose the extracted `.img` → **Select target**. Check the card name and capacity. **Flashing erases the entire selected drive.** Stop if you cannot identify it.
3. Click **Flash!** and wait for validation to finish successfully. If macOS says the disk is unreadable, choose **Ignore**. If Windows offers to format it, choose **Cancel**. Never initialize or format the flashed card.
4. Eject the card safely. If Etcher already ejected it, remove it from the reader.

For the experimental [USB route](#choose-one-route), substitute each filename in the checksum command. Verify and flash the USB image to the stick and the starter image to its own microSD, one drive at a time.

## Write and test

1. Start with the box powered off and the verified installer ready. Keep the independent backup somewhere safe.
2. Disconnect the box from power, the PC and other storage. Insert the chosen media. Connect keyboard, HDMI and then normal power. For USB use the stick and keyboard in separate ports. Leave the reset button alone.
3. At the X88 Community menu enter **CHECK**. It checks the eMMC, the original 21-partition layout, two loader fragments, both HDMI markers and the installer data. This check does not modify internal storage. After CHECK PASSED, disconnect power. If no menu appears, stop. Never type blind.
4. A passing check does not prove boot compatibility. Only a tester with a spare matching unit and verified rollback should continue. Start again and enter **BACKUP**. Confirm the exact board when prompted. The last partition on the main installation medium expands. The script stores a compressed image of the internal user area and compares the decompressed hash against the entire original device. This can take hours. Keep power connected.
5. After the backup passes, press Enter to stop if you want to copy the additional backup to your computer. After shutdown, copy the entire backups folder including the .cid and .sha files. Keep those files private. Reinsert the original media and use **RESUME**. This requires the same eMMC and unchanged contents. Do not boot Android between BACKUP and RESUME.
6. **INSTALL** is destructive. It uses the target box's own Android 9 HDMI data and the stock 60 Hz Android framebuffer. **INSTALL50** is an alternative only for a display already known to accept 1080p50 and a matching stored timing. The script checks stored timing, not live HDMI capabilities. If uncertain, choose INSTALL and adjust after boot. No universal HDMI mode is guaranteed.
7. Wait for **INSTALL VERIFIED**. This confirms readback, not a successful Android boot. Disconnect power, remove all installer media and power on. Leave the automatic recovery erase and first boot uninterrupted. Select Dusk Community as Home if desired. Keep the installation drive as private recovery media.

## After first boot

The following computer tools are optional. Download **Source code (zip)** from the [same release](https://github.com/beBoss/X88-Pro-10-Android-11/releases/tag/v0.2.0-preview), extract it and open a terminal in the folder containing `kit`. Install Python 3 and put Android Platform Tools on your PATH. Run `adb version` to check. On Windows use `py -3 kit/setup_tv.py` and `py -3 kit/connect.py` for the Mac commands below.

Check video, audio, remote, network, time and two cold starts before trusting the box. For a 50 Hz TV, select 1080p50 under Android display settings first. Then run `python3 kit/setup_tv.py` over authorized USB and select **setup** for optional framebuffer alignment, clock correction and encrypted LAN. Use **check** to see current values. Decline the launcher reinstall if already present. The image already removes selected factory installers, test apps, casting preloads, vendor updaters and cloud apps. The optional cleanup handles additional apps including Chrome, Search and Netflix and turns off animations.

LAN management is off by default. Only approve your own computer after verifying the fingerprint. The optional timeout override allows every computer granted Always allow to stay trusted until revoked. Save the printed service name. After a reboot on Ethernet allow about one minute and use `python3 kit/connect.py`. Use **lan-off** over USB to turn it off. Never expose ADB to the internet. If a computer is lost, revoke debugging authorizations on the box.

Use **restore** in the setup tool to copy shared files into a new folder and review settings one by one. Reinstall apps from trusted sources. Do not copy Android 9 userdata over Android 11. Keep the old backup.

## Recovery

A STOP code means the installer could not complete. Codes 11–16 cover media, hardware or image checks. Codes 21–28 cover backup, timing or pre-write checks. These occur before Android installation. Codes 31 or 47–49 mean internal storage may be partially written. Do not try a normal boot in that case. If the drive is busy, wait. Never detach during writes.

To return to the earlier state, boot the same installer media and type **RECOVER**. The tool checks the original device identifier and backup integrity. Confirm with **RESTORE** only if you intend to overwrite everything added since that backup. Wait for **RESTORE VERIFIED**, remove power and media and restart. A physical restore has not yet been validated. If the installer cannot boot, use the independent Multitool card and its Restore flash option with the original, same-device backup. Seek board-specific service if neither boots.

To undo optional cleanup, use **undo-clean** before deleting temporary Android files. If you separately removed StressTest, run `adb -d shell cmd package install-existing --user 0 com.cghs.stresstest` first. Re-enable the optional Gallery receiver with `adb -d shell su 0 pm enable --user 0 com.android.gallery3d/.app.PackagesMonitor`. To return to the stock framebuffer run `adb -d shell su 0 setprop persist.vendor.framebuffer.main 1920x1080@60` and restart with a compatible display. Keep the existing Dusk package installed for signed updates. An in-place Dusk update preserves its preferences.

[Archived 0.1 long guide](docs/legacy-0.1.html) for the older PC-based workflow only.
