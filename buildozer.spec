[app]
title = وزن‌یاب عروض
package.name = aruz
package.domain = ir.aruz
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,ttf,otf
version = 1.0.0
requirements = python3,kivy==2.3.1,requests,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0

# The app fetches random couplets and their metre metadata from Ganjoor.
android.permissions = INTERNET
android.api = 35
android.minapi = 24
android.ndk = 28c

p4a.branch = develop

android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
