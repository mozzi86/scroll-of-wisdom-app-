#!/bin/bash
# Builds the iPhone app. Without arguments: compile only, unsigned (a check that everything builds).
#   ./build.sh device   signs with the personal team and installs on the connected, unlocked iPhone.
set -euo pipefail
cd "$(dirname "$0")"
# The published page has no document skeleton; the app needs a complete HTML file.
{ printf '<!doctype html>\n<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><style>body{margin:0}[hidden]{display:none!important}</style>\n'; cat ../index.html; printf '\n</html>\n'; } > App/index.html
cp App/index.html Share/index.html   # the share extension carries its own copy of the page
find . -name 'Icon?' -delete 2>/dev/null || true   # folder-icon files from cloud sync break the asset catalog
OUT="${TMPDIR:-/tmp}/scrollofwisdom-ios"
if [ "${1:-}" = "device" ]; then
  # Your Apple developer team ID (10 characters) goes into the untracked file team.local
  TEAM=$(cat team.local 2>/dev/null || true); [ -n "$TEAM" ] || { echo "Put your Apple team ID into ios/team.local"; exit 2; }
  DEVICE=$(xcrun devicectl list devices 2>/dev/null | awk '/iPhone/ && /available/ && !/unavailable/ {for(i=1;i<=NF;i++) if($i ~ /^[0-9A-F]{8}-[0-9A-F]{16}$/) print $i}' | head -1)
  [ -n "$DEVICE" ] || { echo "No iPhone is connected and unlocked."; exit 2; }
  # Building for this very device lets Xcode register it with the team and create the signing profile.
  xcodebuild -project ScrollOfWisdom.xcodeproj -scheme ScrollOfWisdom -configuration Release \
    -destination "id=$DEVICE" -derivedDataPath "$OUT" -allowProvisioningUpdates -allowProvisioningDeviceRegistration DEVELOPMENT_TEAM="$TEAM" build | tail -3
  APP="$OUT/Build/Products/Release-iphoneos/ScrollOfWisdom.app"
  xcrun devicectl device install app --device "$DEVICE" "$APP" | tail -2
else
  xcodebuild -project ScrollOfWisdom.xcodeproj -scheme ScrollOfWisdom -configuration Release \
    -destination 'generic/platform=iOS' -derivedDataPath "$OUT" CODE_SIGNING_ALLOWED=NO build | tail -3
fi
