[app]
title = Image Color Viewer
package.name = imagecolorviewer
package.domain = org.example
source.dir = .

source.include_exts = py,png,jpg,jpeg,gif,bmp,webp,db,sqlite
source.include_patterns = sample_images/*

version = 0.1
requirements = python3,kivy,sqlite3,pillow
orientation = portrait
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.api = 33
android.minapi = 21
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
