![X88 Community · Android 11 for the X88 Pro 10, D4 V1.1, SP6330, 4 GB / 128 GB](docs/banner.svg)

# X88 Pro 10 · Android 11

A community upgrade for **Android 9** boxes with the **X88 PRO-B-RK3318-D4 V1.1** board, **SP6330** wireless and **DA4128** storage. Check the board itself. Several different boxes share the same case.

[**Download 0.2 preview**](https://github.com/beBoss/X88-Pro-10-Android-11/releases/tag/v0.2.0-preview) · [Installation & recovery](GUIDE.md) · [Test results](TESTING.md) · [Build from source](BUILD.md)

> [!WARNING]
> **Installing erases apps, accounts and settings.** The assembled images have passed simulated writes only. Real boot and recovery remain unverified. Use a spare matching box with an independent backup. Already running Android 11? Skip this installer.

## Choose your media

| Route | What you need |
| --- | --- |
| **microSD** · recommended | The microSD image and one blank card |
| **USB stick** · experimental | The USB image on a stick and the starter image on a separate small microSD. Direct USB boot depends on the bootloader. |

Allow **256 GB** on the main drive for the full backup. The starter card only needs 256 MB. [Verify your download](SHA256SUMS) before flashing.

## Start with a read-only check

1. Extract the chosen `.img.xz` and flash the `.img` with [Etcher](https://etcher.balena.io/). This erases the selected drive.
2. With the box off, insert the media and connect a USB keyboard, HDMI and normal power. Leave PC USB disconnected.
3. Type **CHECK**. If it passes, read the [backup and recovery steps](GUIDE.md#write-and-test) before going further.

## What changes

- **Dusk Community** adds a remote-friendly home screen, favorites and app controls.
- **Video** uses Rockchip decoder mode 2 and carries over the box’s own HDMI data. Select 50 Hz only on a compatible display.
- **Maintenance** includes ADB authentication, optional encrypted Ethernet access and a clock setup tool. No computer is preapproved.
- **Cleanup** removes selected factory tests, installers and updaters. No Kodi installation, accounts or personal plugins are included.

This unofficial firmware retains root access, permissive SELinux and a November 2020 security patch. Keep it on a trusted network and avoid sensitive accounts.

[Report an issue](https://github.com/beBoss/X88-Pro-10-Android-11/issues/new/choose) · [Original firmware and Multitool credits](BUILD.md)
