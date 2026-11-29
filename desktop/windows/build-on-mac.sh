#!/bin/bash
# Cross-builds ScrollOfWisdomReader.exe on the Mac with the .NET SDK in ~/Library/dotnet8.
# Builds in a temporary folder so no build clutter lands in the synced project folder.
set -euo pipefail
cd "$(dirname "$0")"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_ROOT="$HOME/Library/dotnet8"
T=$(mktemp -d); cp ScrollOfWisdomReader.cs ScrollOfWisdomReader.csproj logo.ico "$T/"
"$DOTNET_ROOT/dotnet" build "$T/ScrollOfWisdomReader.csproj" -c Release -o "$T/out" -v quiet -clp:NoSummary
cp "$T/out/ScrollOfWisdomReader.exe" . && rm -rf "$T"
file ScrollOfWisdomReader.exe; ls -lh ScrollOfWisdomReader.exe
