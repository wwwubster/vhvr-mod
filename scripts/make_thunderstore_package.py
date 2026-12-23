"""Builds VHVR and its DLL manager, and packages them for Thunderstore.

Mod managers install a package's plugins folder into BepInEx/plugins/<package>, but cannot access the game folder.
The files that must be there are packaged with the DLL manager (VHVR.DllManager), which VHVR depends on and which copies
them on the first launch. It is only packaged if it differs from the one released on Thunderstore.

Files built by the Unity project (Unity/ValheimVR) are copied from an upstream VHVR release zip.

Usage: make_thunderstore_package.py --upstream-zip vhvr.zip [--common-dir D:\\SteamLibrary\\steamapps\\common\\]
       [--configuration Release] [--out VHVR.zip] [--version 0.12.0]
"""

import argparse
import getpass
import io
import json
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

MOD_SOURCE = REPO / "ValheimVRMod" / "ValheimVRMod.cs"
DLL_MANAGER_SOURCE = REPO / "VHVR.DllManager" / "DllManagerPlugin.cs"
DLL_MANAGER_NAME = "VHVR_DLL_Manager"
THUNDERSTORE_NAMESPACE = "wwwubster"
BEPINEX = "denikson-BepInExPack_Valheim-5.4.2360"

GAME_PROVIDED_ASSEMBLIES = {"UnityEngine.SpatialTracking.dll", "UnityEngine.XR.LegacyInputHelpers.dll"}

UPSTREAM_GAME_DATA_FILES = [
    "StreamingAssets/SteamVR/OpenVRSettings.asset",
    "Plugins/x86_64/XRSDKOpenVR.dll",
    "Plugins/x86_64/openvr_api.dll",
    "UnitySubsystems/XRSDKOpenVR/UnitySubsystemsManifest.json",
]
REPO_ASSEMBLIES = {"ValheimVRMod.dll", "VHVR.OpenXR.dll", "Unity.XR.OpenXR.dll", "Bhaptics.Tact.dll", "NDesk.Options.dll"}

ASSET_BUNDLES = ["AssetBundles", "steamvr_shaders", "xrmanager", "steamvr_player_prefabs", "vhvr_custom", "amplify_resources"]


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def plugin_version(source_file):
    source = source_file.read_text(encoding="utf-8")
    return re.search(r'\[BepInPlugin\("[^"]*", "[^"]*", "([^"]*)"\)\]', source).group(1)


def stage_upstream_files(upstream_zip, plugins, dll_manager_plugins):
    with tempfile.TemporaryDirectory() as extracted:
        with zipfile.ZipFile(upstream_zip) as z:
            z.extractall(extracted)
        upstream_data = Path(extracted) / "Valheim_Data"
        for dll in (upstream_data / "Managed").glob("*.dll"):
            if dll.name not in GAME_PROVIDED_ASSEMBLIES and dll.name not in REPO_ASSEMBLIES:
                copy(dll, plugins / dll.name)
        for relative in UPSTREAM_GAME_DATA_FILES:
            copy(upstream_data / relative, dll_manager_plugins / "Valheim_Data" / relative)


def stage_repo_files(configuration, plugins, dll_manager_plugins):
    build = REPO / "ValheimVRMod" / "bin" / configuration / "net46"
    for name in ["ValheimVRMod.dll", "Bhaptics.Tact.dll", "NDesk.Options.dll"]:
        copy(build / name, plugins / name)
    copy(REPO / "VHVR.OpenXR" / "bin" / configuration / "VHVR.OpenXR.dll", plugins / "VHVR.OpenXR.dll")
    copy(REPO / "VHVR.DllManager" / "bin" / configuration / "net46" / "VHVR.DllManager.dll",
         dll_manager_plugins / "VHVR.DllManager.dll")
    shutil.copytree(REPO / "bHaptics", plugins / "bHaptics")

    bundles = REPO / "Unity" / "ValheimVR" / "Assets" / "AssetBundles"
    for name in ASSET_BUNDLES:
        copy(bundles / name, plugins / name)
        copy(bundles / (name + ".manifest"), plugins / (name + ".manifest"))
    for binding in (REPO / "Unity" / "ValheimVR" / "Assets" / "StreamingAssets" / "SteamVR").glob("*.json"):
        copy(binding, dll_manager_plugins / "Valheim_Data" / "StreamingAssets" / "SteamVR" / binding.name)

    openxr = REPO / "Unity" / "OpenXR"
    copy(openxr / "Managed" / "Unity.XR.OpenXR.dll", plugins / "Unity.XR.OpenXR.dll")
    for relative in ["Plugins/x86_64/UnityOpenXR.dll", "Plugins/x86_64/openxr_loader.dll",
                     "UnitySubsystems/UnityOpenXR/UnitySubsystemsManifest.json"]:
        copy(openxr / relative, dll_manager_plugins / "Valheim_Data" / relative)


def stage_package_metadata(package, name, version, description, dependencies, readme):
    manifest = {
        "name": name,
        "version_number": version,
        "website_url": "https://github.com/wwwubster/vhvr-mod",
        "description": description,
        "dependencies": dependencies,
    }
    (package / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    copy(REPO / "packaging" / "icon.png", package / "icon.png")
    copy(readme, package / "README.md")


def build(configuration, common_dir):
    command = ["dotnet", "build", str(REPO / "ValheimVRMod" / "ValheimVRMod.csproj"), "-c", configuration,
               "-p:SkipReleasePackaging=true", "--no-incremental", "-nologo", "-v", "q",
               # Debug info embeds source paths, which contain the user's home folder.
               "-p:PathMap=" + str(REPO) + "=."]
    if common_dir:
        command.append("-p:CommonDir=" + common_dir)
    subprocess.run(command, check=True)


def personal_info():
    info = {str(Path.home()), getpass.getuser()}
    for key in ["user.name", "user.email"]:
        value = subprocess.run(["git", "config", key], cwd=REPO, capture_output=True, text=True).stdout.strip()
        if value:
            info.add(value)
    return info


def check_personal_info(package):
    needles = {}
    for value in personal_info():
        for variant in {value, value.replace("\\", "/")}:
            needles[variant.lower().encode("utf-8")] = value
            needles[variant.lower().encode("utf-16-le")] = value
    leaks = []
    for path in sorted(package.rglob("*")):
        if path.is_file():
            data = path.read_bytes().lower()
            found = sorted({value for needle, value in needles.items() if needle in data})
            if found:
                leaks.append(str(path.relative_to(package)) + ": " + ", ".join(found))
    if leaks:
        raise SystemExit("Personal info found, package not written:\n" + "\n".join(leaks))


def released_dll_manager():
    """Returns the version of the DLL manager on Thunderstore and its plugin files, or None if it is not yet released."""
    def download(url):
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "vhvr-packager"}), timeout=60) as response:
            return response.read()

    try:
        latest = json.loads(download("https://thunderstore.io/api/experimental/package/" + THUNDERSTORE_NAMESPACE + "/" +
                                     DLL_MANAGER_NAME + "/"))["latest"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    with zipfile.ZipFile(io.BytesIO(download(latest["download_url"]))) as z:
        files = {name: z.read(name) for name in z.namelist() if name.startswith("plugins/") and not name.endswith("/")}
    return latest["version_number"], files


def dll_manager_changed(package, version):
    released = released_dll_manager()
    if released is None:
        return True
    released_version, released_files = released
    files = {path.relative_to(package).as_posix(): path.read_bytes() for path in (package / "plugins").rglob("*") if path.is_file()}
    if files == released_files:
        return False
    changed = sorted(name for name in files.keys() | released_files.keys() if files.get(name) != released_files.get(name))
    print("DLL manager files changed since " + released_version + ": " + ", ".join(changed))
    if version_tuple(version) <= version_tuple(released_version):
        raise SystemExit("Raise the version in " + str(DLL_MANAGER_SOURCE.relative_to(REPO)) + " above " + released_version + ".")
    return True


def version_tuple(version):
    return tuple(int(part) for part in version.split("."))


def write_package(package, out):
    check_personal_info(package)
    out.unlink(missing_ok=True)
    shutil.make_archive(str(out.with_suffix("")), "zip", package)
    print("Wrote " + str(out))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upstream-zip", required=True, type=Path, help="An upstream VHVR release vhvr.zip.")
    parser.add_argument("--common-dir", help="The Steam common folder that contains Valheim.")
    parser.add_argument("--configuration", default="Release", help="The build configuration to package.")
    parser.add_argument("--out", default=REPO / "VHVR.zip", type=Path, help="The package zip to write.")
    parser.add_argument("--version", default=plugin_version(MOD_SOURCE), help="The package version.")
    args = parser.parse_args()

    build(args.configuration, args.common_dir)
    with tempfile.TemporaryDirectory() as staging:
        package = Path(staging) / "vhvr"
        dll_manager = Path(staging) / "dll-manager"
        plugins = package / "plugins"
        stage_upstream_files(args.upstream_zip, plugins, dll_manager / "plugins")
        stage_repo_files(args.configuration, plugins, dll_manager / "plugins")

        dll_manager_version = plugin_version(DLL_MANAGER_SOURCE)
        stage_package_metadata(dll_manager, DLL_MANAGER_NAME, dll_manager_version,
                               "Copies the VR plugin files that VHVR Fork needs into the game's data folder.",
                               [BEPINEX], REPO / "packaging" / "dll-manager" / "README.md")
        stage_package_metadata(package, "VHVR_Fork", args.version,
                               "Fork of VHVR (Valheim VR) based on 0.12.0: improved two-handed grip & face block, toggle grip, staff charging, trigger throw/secondary, crossbow grab fix, pickaxe/ship/map fixes, and full Thunderstore install.",
                               [BEPINEX, "-".join([THUNDERSTORE_NAMESPACE, DLL_MANAGER_NAME, dll_manager_version])],
                               REPO / "README.md")

        if dll_manager_changed(dll_manager, dll_manager_version):
            write_package(dll_manager, args.out.with_name(DLL_MANAGER_NAME + "-" + dll_manager_version + ".zip"))
        else:
            print("DLL manager " + dll_manager_version + " is already released and unchanged, so it was not packaged.")
        write_package(package, args.out)


if __name__ == "__main__":
    main()
