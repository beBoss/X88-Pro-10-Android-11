![X88 Pro 10 TV Box Android 11 firmware, D4 V1.1, SP6330, 4 GB / 128 GB](docs/banner.svg)

# X88 Pro 10 TV Box | Android 11 Firmware

Unofficial **Android 9 to Android 11** custom firmware for the **X88 Pro 10 Android TV box** (X88Pro10, X88 PRO10) with the **Rockchip RK3318** chipset. Based on the SP6330 Android 11 stock ROM **1.0.3** from 24 June 2021.

- **Less bloatware.** We removed selected factory tests, installers, casting apps, cloud apps and vendor updaters. Google Play and Google services remain.
- **A cleaner home screen.** The [Dusk launcher](#dusk-home-screen) puts your favorite apps and app controls within easy reach of the TV remote.

**Supported hardware** · X88 PRO-B-RK3318-D4 V1.1 · SP6330 Wi-Fi · 4 GB RAM · 128 GB DA4128 eMMC. Check the printed board revision. Other X88 variants can share the same case.

[**Download 0.2 preview**](https://github.com/beBoss/X88-Pro-10-Android-11/releases/tag/v0.2.0-preview) · [Installation & recovery](GUIDE.md) · [Test results](TESTING.md) · [Build from source](BUILD.md)

> [!WARNING]
> **Installing erases apps, accounts and settings.** The assembled images have passed simulated writes only. Real boot and recovery remain unverified. Use a spare matching box with an independent backup. Already running Android 11? Skip this installer.

<details>
<summary><strong>Check your motherboard · reference photo</strong></summary>

Look for the white lettering beside the wireless module. Confirm **V1.1**, **SP6330** and **DA4128** on your own hardware before flashing.

This AI-edited photo shows where to look. The final `.1` was reconstructed because of glare, and the serial sticker is covered.

<img src="docs/board-marking.png" width="600" alt="Full X88 Pro 10 motherboard with the revision marking above the printed date, to the right of the wireless module">

</details>

## Firmware downloads

| Route | What you need |
| --- | --- |
| **microSD** · recommended | [Download the microSD card image](https://github.com/beBoss/X88-Pro-10-Android-11/releases/download/v0.2.0-preview/X88-Android11-microSD-0.2.img.xz) · 773 MiB |
| **USB stick** · experimental | [USB flash drive image](https://github.com/beBoss/X88-Pro-10-Android-11/releases/download/v0.2.0-preview/X88-Android11-USB-0.2.img.xz) · 773 MiB and [starter microSD](https://github.com/beBoss/X88-Pro-10-Android-11/releases/download/v0.2.0-preview/X88-USB-Starter-microSD-0.2.img.xz) · 72 MiB. Direct USB boot is unverified. |

Allow **256 GB** on the main drive for the full backup. The starter card only needs 256 MB. [Verify your download](SHA256SUMS) before flashing.

## Dusk home screen

![Original Dusk home screen on the X88 Pro 10 with a mountain sunset, two app shortcuts and remote controls](docs/dusk-home.png)

*Original Dusk setup on the reference box. The download uses a different wallpaper and a Play Store shortcut. Kodi is installed separately.*

## Install from Mac or Windows

**[Mac instructions](GUIDE.md#mac)** · **[Windows instructions](GUIDE.md#windows)** · [Back up first](GUIDE.md#protect-settings-before-upgrading)

Use the computer to prepare the card. The installer runs on the TV box without a computer cable.

1. Verify the [SHA-256 checksum](SHA256SUMS). Extract the chosen `.img.xz` and flash the `.img` with [Etcher](https://etcher.balena.io/). This erases the selected drive.
2. With the box off, insert the media and connect a USB keyboard, HDMI and normal power. Leave PC USB disconnected.
3. Type **CHECK**. If it passes, read the [backup and recovery steps](GUIDE.md#write-and-test) before going further.

## Stuck on the X88 Pro 10 logo or LOAD?

On the reference box, Android 11 froze at the boot logo when the Rockchip display driver read old Android 9 system data as HDMI settings. This installer moves the box’s original **baseparameter** data during migration. Other boot loops or black screens can have different causes. [Display diagnosis and test results](TESTING.md#why-display-handling-is-separate)

## What changes

- **Dusk Community** adds a remote-friendly home screen, favorites and app controls.
- **Video** uses Rockchip hardware video decoder mode 2 and carries over the box’s own HDMI data. Select 50 Hz only on a compatible display.
- **Maintenance** includes ADB authentication, optional encrypted Ethernet access and a clock setup tool. No computer is preapproved.
- **Cleanup** removes selected factory tests, installers and updaters. No Kodi installation, accounts or personal plugins are included.

This unofficial firmware retains root access, permissive SELinux and a November 2020 security patch. Keep it on a trusted network and avoid sensitive accounts.

[Original firmware and Multitool credits](BUILD.md)
