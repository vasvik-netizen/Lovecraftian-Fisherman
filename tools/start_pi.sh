#!/bin/sh
# Starter Marbakken på Raspberry Pi. Prøver OpenGL ES først, så Vulkan.
cd "$(dirname "$0")" || exit 1
start=$(date +%s)
# Uten PATH finner ikke Godot noe program å vise feilmeldinger med, så et mislykket forsøk går rett videre til neste.
PATH=/ingen ./marbakken.arm64 "$@" && exit 0
kode=$?
[ $(($(/bin/date +%s) - start)) -lt 30 ] || exit $kode   # spillet kom i gang, så dette er ikke en startfeil
echo "OpenGL ES startet ikke. Prøver Vulkan."
exec ./marbakken.arm64 --rendering-method mobile --rendering-driver vulkan "$@"
