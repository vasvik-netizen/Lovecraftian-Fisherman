#!/bin/bash
# Lager .deb-pakker av det som ligger i build/linux og build/pi. Kjøres til slutt av build.sh.
set -e
cd "$(dirname "$0")/.."
ver="$(sed -n 's/^config\/version="\(.*\)"/\1/p' project.godot)+$(git rev-list --count HEAD)"   # tallet øker, så nye pakker erstatter gamle

lag() {   # lag <arkitektur> <mappe> <program> <filnavn>
	local r="build/deb-$1"
	rm -rf "$r"; mkdir -p "$r"/DEBIAN "$r"/usr/lib/marbakken "$r"/usr/games "$r"/usr/share/applications "$r"/usr/share/doc/marbakken
	cp "build/$2/$3" "build/$2/marbakken.pck" "$r/usr/lib/marbakken/"
	cp build/$2/LESMEG.txt "$r/usr/share/doc/marbakken/"
	{ echo "Skriftene i spillet er lisensiert slik:"; echo; cat assets/fonts/OFL.txt; } > "$r/usr/share/doc/marbakken/copyright"
	sed "s/marbakken\.arm64/$3/g; s|cd \"\$(dirname \"\$0\")\"|cd /usr/lib/marbakken|; s/ på Raspberry Pi//" tools/start_pi.sh > "$r/usr/games/marbakken"
	python3 - "$r" <<'P'
import os, sys
from PIL import Image
for s in (48, 64, 128, 256):
    d = f"{sys.argv[1]}/usr/share/icons/hicolor/{s}x{s}/apps"
    os.makedirs(d)
    Image.open("assets/icon.png").convert("RGBA").resize((s, s), Image.LANCZOS).save(d + "/marbakken.png")
P
	cat > "$r/usr/share/applications/marbakken.desktop" <<-D
		[Desktop Entry]
		Type=Application
		Name=Marbakken
		Comment=Fiske og mysterier langs en mørk kyst
		Exec=/usr/games/marbakken
		Icon=marbakken
		Terminal=false
		Categories=Game;AdventureGame;
	D
	chmod -R u=rwX,go=rX "$r"; chmod 755 "$r/usr/games/marbakken" "$r/usr/lib/marbakken/$3"
	cat > "$r/DEBIAN/control" <<-C
		Package: marbakken
		Version: $ver
		Architecture: $1
		Maintainer: Marbakken <noreply@marbakken.invalid>
		Installed-Size: $(du -sk "$r/usr" | cut -f1)
		Section: games
		Priority: optional
		Depends: libc6 (>= 2.28), libgl1, libegl1, libx11-6, libxcursor1, libxext6, libxi6, libxinerama1, libxkbcommon0, libxrandr2, libxrender1, libfontconfig1, libudev1, libasound2t64 | libasound2
		Recommends: libgl1-mesa-dri, libpulse0
		Suggests: mesa-vulkan-drivers
		Description: Fiske og mysterier langs en mørk kyst
		 Et fiskespill i 3D med øyer, havner, oppdrag og noe som lever i dypet.
		 Året er 1926, og du har fått brev fra søsteren din, som forsvant på havet.
	C
	dpkg-deb --root-owner-group -Zxz -z6 --build "$r" "build/$4" >/dev/null
	rm -rf "$r"
}
lag arm64 pi marbakken.arm64 marbakken-pi500.deb &
lag amd64 linux marbakken.x86_64 marbakken-linux.deb &
wait %1; wait %2
