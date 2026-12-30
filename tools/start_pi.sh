#!/bin/sh
# Starter Marbakken på Raspberry Pi. Prøver OpenGL ES først, så Vulkan.
cd "$(dirname "$0")" || exit 1
start=$(date +%s)
./marbakken.arm64 "$@" && exit 0
if [ $(($(date +%s) - start)) -lt 15 ]; then
	echo "OpenGL ES startet ikke. Prøver Vulkan."
	exec ./marbakken.arm64 --rendering-method mobile --rendering-driver vulkan "$@"
fi
