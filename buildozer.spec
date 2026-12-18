[app]
title = Image Color Viewer
package.name = imagecolorviewer
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,jpeg,gif,bmp,webp,kv,db,sqlite

version = 0.1

# Pillow is required because main.py imports PIL
requirements = python3,kivy==2.3.0,pillow

orientation = portrait
fullscreen = 0

# Declares permissions so Android shows the app in Settings > Apps
android.permissions = READ_MEDIA_IMAGES, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

# API 33/34 required for READ_MEDIA_IMAGES and modern GitHub runners
android.api = 34
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
