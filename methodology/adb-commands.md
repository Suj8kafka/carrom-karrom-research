# Android measurement commands

Use an ADB-authorized test device and an app build you are authorized to inspect. Set `DEVICE_SERIAL`, `PACKAGE_NAME`, `LAUNCH_ACTIVITY`, and `APK` in a POSIX shell or use equivalent variables in your shell. Use internal study IDs in shared records and keep device serials in the test session only. [Android Debug Bridge](https://developer.android.com/tools/adb)

## Device metadata

```sh
adb version
adb devices -l
adb -s "$DEVICE_SERIAL" shell getprop ro.product.model
adb -s "$DEVICE_SERIAL" shell getprop ro.build.version.release
adb -s "$DEVICE_SERIAL" shell getprop ro.build.version.sdk
adb -s "$DEVICE_SERIAL" shell getprop ro.product.cpu.abilist
adb -s "$DEVICE_SERIAL" shell wm size
```

Use the effective resolution and Android version for the tested configuration. Record the source when RAM or other specifications come from manufacturer documentation.

## Launch and memory

```sh
adb -s "$DEVICE_SERIAL" shell am force-stop "$PACKAGE_NAME"
sleep 3
adb -s "$DEVICE_SERIAL" shell am start -W -n "$LAUNCH_ACTIVITY"
adb -s "$DEVICE_SERIAL" shell dumpsys meminfo "$PACKAGE_NAME"
```

The published launch component was `com.bloggernepal.carrom/com.godot.game.GodotApp`. Record launch `TotalTime` in `startup_ms` and `WaitTime` in `wait_time_ms`. Run the memory command separately at each measurement point in the paired protocol and record total PSS in `total_pss_kib`. [App startup time](https://developer.android.com/topic/performance/vitals/launch-time) · [Android memory diagnostics](https://developer.android.com/topic/performance/memory/guide/app-code)

## APK metadata

```sh
apkanalyzer apk summary "$APK"
apkanalyzer apk file-size "$APK"
apkanalyzer apk download-size "$APK"
apkanalyzer manifest min-sdk "$APK"
apkanalyzer manifest target-sdk "$APK"
apkanalyzer files list "$APK"
```

Use the numeric output in bytes. For split installs, document which files were inspected and record the applicable delivery model. [APK Analyzer command reference](https://developer.android.com/tools/apkanalyzer)
