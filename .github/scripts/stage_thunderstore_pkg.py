import os
import shutil
import urllib.request
import zipfile
from pathlib import Path

ver = os.environ["UP_VER"]
zip_url = os.environ["UP_URL"]
pkg = Path("thunderstore_pkg")
if pkg.exists():
    shutil.rmtree(pkg)
(pkg / "plugins").mkdir(parents=True, exist_ok=True)

urllib.request.urlretrieve(zip_url, "vhvr.zip")
with zipfile.ZipFile("vhvr.zip") as z:
    for name in z.namelist():
        if name.startswith("BepInEx/plugins/") and not name.endswith("/"):
            rel = name[len("BepInEx/plugins/"):]
            dest = pkg / "plugins" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, open(dest, "wb") as out:
                shutil.copyfileobj(src, out)

shutil.copy2("VRTwoHandedCombatFix/prebuilt/VRTwoHandedCombatFix.dll", pkg / "plugins" / "VRTwoHandedCombatFix.dll")
shutil.copy2("VRTwoHandedCombatFix/icon.png", pkg / "icon.png")
shutil.copy2("VRTwoHandedCombatFix/CHANGELOG.md", pkg / "CHANGELOG.md")

readme = """# VHVR Fork (Fixes Crossbows & Two-Handed Weapons in VR)

Synced fork of [brandonmousseau/vhvr-mod](https://github.com/brandonmousseau/vhvr-mod), automatically kept up to date with upstream releases while fixing broken VR combat mechanics.

## Major Fixes Included
- **Crossbows Fixed in VR + Staged Reloads**: Fixes the two-handed crossbow grip lockup that prevented crossbows from aiming and firing in VR, adds staged ratchet reloads so releasing the string mid-draw keeps progress, locks foregrip orientation to your dominant hand behind, and stabilizes two-handed aim.
- **Two-Handed Weapons Fixed (Two-Handed Swords, Battleaxes, Polearms, Sledges)**: Fixes strict two-handed grip detection (`82 deg` entry angle & `0.55m` / `75%` shaft reach) so two-handed weapons engage reliably instead of failing to grab.
- **Fists & Dual-Wield Punching Fixed**: Fixes missed punches, hooks, and uppercuts by lowering the bare-hand speed gate (`1.35 m/s`), widening the punch cone (`70 deg`), and scaling dual-wield swing thresholds (`0.72x`).
- **Saints & Sinners Style Swinging (Less Heft) & Face-Guard Block**: Replaces weightless snapping with spring-damped physical weapon inertia (`HeftScale = 1.0`), `0.22m` tip angular arc momentum, `0.85x` 2H swing speed threshold, `0.10s` rolling peak momentum window, and ensures holding a two-handed weapon in front of your face always blocks incoming hits.
"""
(pkg / "README.md").write_text(readme, encoding="utf-8")

toml = f'''[config]
schemaVersion = "0.0.1"

[package]
namespace = "wwwubster"
name = "VHVR_Fork"
versionNumber = "{ver}"
description = "Synced VHVR (Valheim VR) fork fixing broken Crossbows and Two-Handed Weapons in VR (two-handed swords, crossbows, fists, and Saints & Sinners swinging with lighter heft)."
websiteUrl = "https://github.com/wwwubster/vhvr-mod"
containsNsfwContent = false

[package.dependencies]
denikson-BepInExPack_Valheim = "5.4.2360"

[build]
icon = "./icon.png"
readme = "./README.md"
outdir = "./build"

[[build.copy]]
source = "./plugins"
target = "./plugins"

[[build.copy]]
source = "./CHANGELOG.md"
target = "./CHANGELOG.md"

[publish]
repository = "https://thunderstore.io"
communities = ["valheim"]

[publish.categories]
valheim = ["mods", "client-side", "ai-generated"]
'''
(pkg / "thunderstore.toml").write_text(toml, encoding="utf-8")
print(f"Staged VHVR_Fork {ver}")
