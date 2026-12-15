[app]
title = Local Image Viewer
package.name = localimageviewer
package.domain = org.localtools
source.dir = .
source.include_exts = py,png,jpg,jpeg,gif,bmp,webp,kv,atlas
version = 1.0.0

requirements = python3,kivy==2.3.0
orientation = all
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.api = 34
android.minapi = 21
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
