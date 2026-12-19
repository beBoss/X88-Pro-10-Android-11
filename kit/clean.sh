#!/system/bin/sh
# Run on the box after initial setup. Keep the stock launcher as a fallback.
set -eu
test "$(getprop ro.build.fingerprint)" = 'Rockchip/rk3328_box/rk3328_box:11/RP1A.201105.002/eng.foxluo.20210624.105237:userdebug/release-keys' || exit 2
mode=${1:-preview}
case "$mode" in preview|apply|restore) ;; *) exit 2;; esac
packages='com.example.staticistall2 com.example.staticistallkodi com.hugsun.incloud
com.adups.market com.abupdate.fota_demo_iot android.rockchip.update.service
com.rockchip.devicetest com.cghs.stresstest com.francis.wifitest
com.rockchips.mediacenter com.waxrain.airplaydmr2 com.ionitech.airscreen
com.charon.rocketfly com.valor.mfc.droid.tvapp.generic com.barrydrillercom.android
com.netflix.mediaclient com.google.android.googlequicksearchbox
com.google.android.projection.gearhead com.google.android.apps.wellbeing
com.google.android.feedback com.google.android.syncadapters.contacts com.android.chrome'
state=/data/local/tmp/x88-clean-state
if [ "$mode" = apply ]; then
    [ ! -e "$state" ] || { echo "Previous run exists. Restore it first."; exit 3; }
    umask 077
    mkdir "$state"
    pm list packages -e --user 0 >"$state/initial"
    for k in window_animation_scale transition_animation_scale animator_duration_scale; do
        settings get global "$k" >"$state/$k"
    done
fi
if [ "$mode" = restore ]; then test -s "$state/initial"; fi
for p in $packages; do
    case "$mode" in
      preview) echo "$p";;
      apply) if grep -Fxq "package:$p" "$state/initial"; then pm disable-user --user 0 "$p"; fi;;
      restore) if grep -Fxq "package:$p" "$state/initial"; then pm enable --user 0 "$p"; fi;;
    esac
done
for k in window_animation_scale transition_animation_scale animator_duration_scale; do
    case "$mode" in
        apply) settings put global "$k" 0;;
        restore) v=$(cat "$state/$k"); if [ "$v" = null ]; then settings delete global "$k"; else settings put global "$k" "$v"; fi;;
    esac
done
if [ "$mode" = restore ]; then mv "$state" "$state.restored.$(date +%s)"; fi
