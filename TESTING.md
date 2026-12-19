# Test record · 0.2 preview

**No physical boot from these newly assembled images has been tested.** The original separate USB upgrade and repair steps succeeded on one reference board. No verified second box or television result exists.

| Check | Status |
| --- | --- |
| Stock image and expanded recovery source match pinned hashes | Passed |
| Clean system and product filesystem checks with e2fsck | Passed |
| Embedded Dusk Community APK readback | Passed |
| Three boot configurations, FAT16 chains, media offsets and full Android payload hashes | Passed on files |
| Generated primary and secondary GPT CRCs and partition starts | Passed on files |
| Installer write function with 60 Hz and 50 Hz selections | Passed on sparse files with simulated utilities |
| Loader marker preserved and display bytes relocated | Passed in simulation |
| Android 9 preflight against the original backup, changed layout and broken HDMI marker | Matched original and rejected both altered cases |
| Real boot, keyboard input, backup volume expansion, full backup and restore | Pending |
| Android recovery wipe, first boot, Dusk selection, sound, remote, HDMI hotplug, LAN, second reboot on the new image | Pending |
| Direct USB and microSD starter with USB stick | Pending |

## Why display handling is separate

On the reference unit Android 11's display partition contained a byte-for-byte match of a 1 MiB section of the previous Android 9 system partition. The hardware composer crashed in hwc_get_baseparameter_config. Restoring that unit's original display partition allowed Android to boot. This is one documented failure mode. It cannot explain every X88 boot failure.

In a separate test a 50 FPS live source on an HDMI monitor initially presented about 33 FPS. Both Android and HDMI reporting 1080p50 produced about 50 FPS. That result does not guarantee 50 Hz support on another TV. INSTALL50 checks the previous timing bytes and still requires the owner to know that the connected display accepts the mode. INSTALL preserves the box's previous HDMI data with the stock Android framebuffer. Neither option reads live EDID.

## Before a public release

Use a spare exact-match board with an independent verified recovery image. Start with CHECK on both media paths. Confirm backup expansion and cancellation before attempting installation. Check that the restored full image matches the original. Test a 60 Hz display, a 50 Hz TV and a different HDMI connection. Confirm no LAN service until opt-in and that a new computer cannot connect without authorization. Do not publish used card dumps, service names, serial numbers or credentials.
