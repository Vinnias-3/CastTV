[app]
title = CastTV
package.name = casttv
package.domain = org.ghost

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 0.1

requirements = python3==3.11.9,hostpython3==3.11.9,kivy,zeroconf,pyjnius,android

orientation = landscape
fullscreen = 1

android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, BLUETOOTH_CONNECT

android.api = 33
android.minapi = 21
android.ndk_api = 21

android.archs = arm64-v8a, armeabi-v7a
