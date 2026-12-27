[app]
title = SMS Forwarder
package.name = smsforwarder
package.domain = org.amiriem

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

version = 1.0
requirements = python3,kivy,pyjnius,android

services = smsservice:service.py:foreground:sticky

android.permissions = RECEIVE_SMS,READ_SMS,SEND_SMS,READ_CONTACTS,READ_CALL_LOG,INTERNET,FOREGROUND_SERVICE
android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.build_tools = 34.0.0
android.sdk = 33
android.release_artifact = apk
android.debug_artifact = apk

orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
