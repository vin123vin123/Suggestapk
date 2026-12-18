[app]
title = Image Color Viewer
package.name = imagecolorviewer
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,jpeg,gif,bmp,webp,kv,db,sqlite

version = 0.1

requirements = python3,kivy,pillow,sqlite3

orientation = portrait
fullscreen = 0

android.permissions = READ_MEDIA_IMAGES, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
