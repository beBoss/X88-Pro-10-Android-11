# Build from source

Build in an empty, disposable directory on a trusted machine. No device or physical drive should be attached for the build. Use Python 3.10+, Bash, e2fsprogs (debugfs and e2fsck), XZ Utils and enough free space for the expanded images and temporary sparse device tests. The builder refuses different input hashes. It does not download firmware, write removable media or read the owner's backups.

| Source | SHA-256 |
| --- | --- |
| [Stock X88 D4 SP6330 image](https://chinagadgetsreviews.com/download-android-11-stock-firmware-for-x88-pro-10-tv-box.html), June 24 2021, 1.0.3, 2163960280 bytes | 7bf7b947ac09f994290134f55839e067e407fa54fcbe8d6e8f0ee3064fd36153 |
| [RK3318 Multitool by Paolo Sabatino](https://forum.armbian.com/topic/26978-csc-armbian-for-rk3318rk3328-tv-box-boards/), compressed .xz | eebc3546ceb5c2ab0a98990c1f8e3578c4ff3d7e4067eb4f1376d8861230f3fd |
| Expanded Multitool | dc0b4b5922276cb3d55981a394a483f9320ab5a2ca025a62f3fde08aa4aeab06 |

These are reference hashes, not vendor authentication. The firmware is a separately supplied third-party binary. Confirm redistribution permission and applicable license or source obligations for all bundled components before releasing images. Keep keys, logs, used cards, firmware and device data out of Git.

## Dusk Community

The kit includes the neutral Dusk Community APK. To build it yourself, use a development copy, a JDK, Android SDK Platform 35 and Build Tools 35, OpenSSL and zip. Put the tools on PATH and set ANDROID_JAR to the full path to android.jar. Run `bash kit/launcher/build.sh`. Keep the generated signing material in the builder's private home directory and protect it for future app updates. Rebuilding with a different identity cannot update an existing installation in place.

## Images

Run from the root of the source kit. Supply the two input paths for your own computer. The final step is optional. The sparse simulation needs a filesystem supporting files of at least 125069950976 bytes.

    mkdir build
    cd build
    python3 ../src/payload.py /path/to/stock.img
    python3 ../src/pack.py /path/to/multitool-rk3318.xz
    python3 ../src/test_images.py
    xz -k -T4 -2 X88-*.img
    shasum -a 256 X88-*.img.xz > SHA256SUMS

Check the output for filesystem errors before using it. On Linux use sha256sum if shasum is unavailable. Filesystem timestamps and APK signing can change output hashes. Never run the test on an untrusted or edited menu. It executes the locally generated write function with ordinary files in a temporary directory.

## What the builder changes

The packer uses the vendor boot, recovery, bootloader-stage partitions and Android super image. It keeps the target's early loader sectors in place. The generated GPT uses new identifiers and the supported capacity. The boot menu checks the original layout, both matching loader fragments and display markers. It copies the owner's 1 MiB baseparameter from LBA 40960 to 1992704. The card contains no template from a user's display.

The system build enables key authentication and adds an eight-second startup delay for the opt-in LAN setting. It chooses Rockchip video mode 2, removes selected preload APKs and adds the Dusk Community app. Vendor files and Google services remain. No automatic LAN pairing or host key is provisioned. Directory metadata and some vendor scripts or compiled artifacts can remain after removal. This is not an audit of every third-party binary.

The recovery environment uses the Multitool boot components with a custom init menu. A fourth partition holds the Android payload. The last physical partition is the expandable NTFS backup area. Its number is 1. The starter microSD uses a distinct disk ID and expects a matching USB payload. Installer media become private as soon as backup starts.
