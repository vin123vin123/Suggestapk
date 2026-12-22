# Automatically accept Google SDK license agreements (prevents silent download blocks)
android.accept_sdk_license = True

# Allow Buildozer to download and update missing SDK components like build-tools/aidl
android.skip_update = False

# Target a modern, valid API and NDK so Buildozer pulls valid Google repository URLs
android.api = 34
android.minapi = 21
android.ndk = 25b
