[app]

# App identity
title           = South India FM Radio
package.name    = southindiafm
package.domain  = com.southindiafm
version         = 1.0

# Source
source.dir      = .
source.include_exts = py,png,jpg,kv,atlas,json

# Main entry
entrypoint      = main.py

# Requirements — Kivy + networking
requirements    = python3,kivy==2.3.0,requests,certifi,urllib3,chardet,charset-normalizer

# Android SDK / NDK
android.minapi      = 21
android.sdk         = 34
android.ndk         = 25b
android.ndk_api     = 21
android.archs       = arm64-v8a, armeabi-v7a

# Permissions
android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, WAKE_LOCK, \
                      FOREGROUND_SERVICE, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

# Services (for background audio)
android.foreground_service = true
android.allow_backup        = false

# App appearance
orientation     = portrait
fullscreen      = 0

# Icons (optional — replace with your own 512x512 PNG)
# icon.filename  = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

[buildozer]
log_level   = 2
warn_on_root = 1
