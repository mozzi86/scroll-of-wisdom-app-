#!/bin/bash
# Builds ScrollOfWisdomReader.app (Apple Silicon and Intel) and installs it into ~/Applications.
set -euo pipefail
cd "$(dirname "$0")"
APP=build/ScrollOfWisdomReader.app
rm -rf build && mkdir -p "$APP/Contents/MacOS"
for arch in arm64 x86_64; do
  swiftc -O -target "$arch-apple-macos12.0" -o "build/reader-$arch" main.swift
done
lipo -create build/reader-arm64 build/reader-x86_64 -output "$APP/Contents/MacOS/ScrollOfWisdomReader"
cp Info.plist "$APP/Contents/Info.plist"
mkdir -p "$APP/Contents/Resources" && cp AppIcon.icns "$APP/Contents/Resources/"
codesign --force --sign - "$APP"
if [ "${1:-}" = "install" ]; then
  mkdir -p "$HOME/Applications"
  pkill -x ScrollOfWisdomReader 2>/dev/null || true
  rm -rf "$HOME/Applications/ScrollOfWisdomReader.app"
  cp -R "$APP" "$HOME/Applications/"
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$HOME/Applications/ScrollOfWisdomReader.app"
  /System/Library/CoreServices/pbs -update
fi
(cd build && rm -f ScrollOfWisdomReader-mac.zip && ditto -c -k --keepParent ScrollOfWisdomReader.app ScrollOfWisdomReader-mac.zip)
lipo -archs "$APP/Contents/MacOS/ScrollOfWisdomReader"; ls -lh build/ScrollOfWisdomReader-mac.zip
